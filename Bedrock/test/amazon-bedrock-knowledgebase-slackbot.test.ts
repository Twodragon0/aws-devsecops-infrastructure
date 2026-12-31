import * as cdk from 'aws-cdk-lib';
import { Match, Template } from 'aws-cdk-lib/assertions';
import { readFileSync } from 'fs';
import { join } from 'path';
import { AmazonBedrockKnowledgebaseSlackbotStack } from '../lib/amazon-bedrock-knowledgebase-slackbot-stack';

const cdkConfig = JSON.parse(readFileSync(join(__dirname, '../cdk.json'), 'utf8'));
let template: Template;

beforeAll(() => {
  // 배포와 같은 기능 플래그를 쓰되, 번들링(pip, Docker) 없이 템플릿만 합성한다.
  const app = new cdk.App({ context: { ...cdkConfig.context, 'aws:cdk:bundling-stacks': [] } });
  // cdk-nag 예외 경로에 스택 이름이 고정되어 있어 bin/과 같은 이름을 쓴다.
  template = Template.fromStack(
    new AmazonBedrockKnowledgebaseSlackbotStack(app, 'AmazonBedrockKnowledgebaseSlackbotStack'));
}, 60_000);

test('knowledge base bucket blocks public access, uses KMS and is versioned', () => {
  template.hasResourceProperties('AWS::S3::Bucket', {
    PublicAccessBlockConfiguration: {
      BlockPublicAcls: true, BlockPublicPolicy: true, IgnorePublicAcls: true, RestrictPublicBuckets: true,
    },
    BucketEncryption: {
      ServerSideEncryptionConfiguration: [
        { ServerSideEncryptionByDefault: { SSEAlgorithm: 'aws:kms', KMSMasterKeyID: Match.anyValue() } },
      ],
    },
    VersioningConfiguration: { Status: 'Enabled' },
  });
});

test('every bucket has a policy that denies plain HTTP', () => {
  const buckets = Object.keys(template.findResources('AWS::S3::Bucket'));
  const denied = Object.values(template.findResources('AWS::S3::BucketPolicy'))
    .filter((p) => p.Properties.PolicyDocument.Statement.some((s: any) =>
      s.Effect === 'Deny' && s.Condition?.Bool?.['aws:SecureTransport'] === 'false'))
    .map((p) => p.Properties.Bucket.Ref);
  expect(denied.sort()).toEqual(buckets.sort());
});

test('KMS key rotates and is retained', () => {
  template.hasResource('AWS::KMS::Key', {
    Properties: { EnableKeyRotation: true }, DeletionPolicy: 'Retain', UpdateReplacePolicy: 'Retain',
  });
});

test('event table uses the customer managed key and expires items', () => {
  template.hasResourceProperties('AWS::DynamoDB::Table', {
    SSESpecification: { SSEEnabled: true, SSEType: 'KMS', KMSMasterKeyId: Match.anyValue() },
    TimeToLiveSpecification: { AttributeName: 'expiry_time', Enabled: true },
  });
});

test('Slack function encrypts its environment and receives only the secret names', () => {
  template.hasResourceProperties('AWS::Lambda::Function', {
    Environment: { Variables: Match.objectLike({
      SLACK_BOT_TOKEN_SECRET_NAME: '/slack/bot-token', SLACK_SIGNING_SECRET_NAME: '/slack/signing-secret',
    }) },
    KmsKeyArn: Match.anyValue(),
  });
});

test('guardrail filters prompt attacks and blocks card numbers', () => {
  template.hasResourceProperties('AWS::Bedrock::Guardrail', {
    ContentPolicyConfig: { FiltersConfig: Match.arrayWith([Match.objectLike({ Type: 'PROMPT_ATTACK', InputStrength: 'HIGH' })]) },
    SensitiveInformationPolicyConfig: {
      PiiEntitiesConfig: Match.arrayWith([{ Type: 'CREDIT_DEBIT_CARD_NUMBER', Action: 'BLOCK' }]),
    },
  });
});

test('trail validates log files and the API writes access logs', () => {
  template.hasResourceProperties('AWS::CloudTrail::Trail', { EnableLogFileValidation: true, IsLogging: true });
  template.hasResourceProperties('AWS::ApiGateway::Stage', { AccessLogSetting: Match.objectLike({ DestinationArn: Match.anyValue() }) });
});

test('no IAM policy resource allows every action', () => {
  for (const p of Object.values(template.findResources('AWS::IAM::Policy'))) {
    for (const s of p.Properties.PolicyDocument.Statement) expect([s.Action].flat()).not.toContain('*');
  }
});

test('every bucket sets encryption and blocks public access', () => {
  for (const b of Object.values(template.findResources('AWS::S3::Bucket'))) {
    expect(b.Properties?.BucketEncryption).toBeDefined();
    expect(b.Properties?.PublicAccessBlockConfiguration).toEqual({
      BlockPublicAcls: true, BlockPublicPolicy: true, IgnorePublicAcls: true, RestrictPublicBuckets: true,
    });
  }
});

test('the API does not log request and response bodies', () => {
  const settings = Object.values(template.findResources('AWS::ApiGateway::Stage'))
    .flatMap((s) => s.Properties.MethodSettings ?? []);
  expect(settings.length).toBeGreaterThan(0);
  for (const m of settings) expect(m.DataTraceEnabled).toBe(false);
});

test('the duration alarm threshold is below the function timeout', () => {
  const [slackbot] = Object.values(template.findResources('AWS::Lambda::Function', {
    Properties: { Environment: { Variables: { SLACK_SLASH_COMMAND: Match.anyValue() } } },
  }));
  const [alarm] = Object.values(template.findResources('AWS::CloudWatch::Alarm', {
    Properties: { AlarmName: 'bedrock-slackbot-lambda-duration' },
  }));
  expect(alarm.Properties.Threshold).toBeLessThan(slackbot.Properties.Timeout * 1000);
});

test('the template creates no Slack secret and copies none into Parameter Store', () => {
  template.resourceCountIs('AWS::SecretsManager::Secret', 0);
  template.resourceCountIs('AWS::SSM::Parameter', 0);
  expect(JSON.stringify(template.toJSON())).not.toContain('{{resolve:');
});

test('only the Slack function role reads secrets, limited to the two Slack secrets', () => {
  const [slackbot] = Object.values(template.findResources('AWS::Lambda::Function', {
    Properties: { Environment: { Variables: { SLACK_SLASH_COMMAND: Match.anyValue() } } },
  }));
  const role = slackbot.Properties.Role['Fn::GetAtt'][0];
  const reads = Object.values(template.findResources('AWS::IAM::Policy')).flatMap((p) =>
    p.Properties.PolicyDocument.Statement
      .filter((s: any) => [s.Action].flat().some((a: string) => a.startsWith('secretsmanager:')))
      .map((s: any) => ({ roles: p.Properties.Roles, actions: [s.Action].flat().sort(), resources: [s.Resource].flat() })));
  expect(reads.length).toBeGreaterThan(0);
  for (const r of reads) {
    expect(r.roles).toEqual([{ Ref: role }]);
    expect(r.actions).toEqual(['secretsmanager:DescribeSecret', 'secretsmanager:GetSecretValue']);
  }
  expect(reads.flatMap((r) => r.resources).map((x) => JSON.stringify(x).match(/:secret:([^"]+)/)?.[1]).sort())
    .toEqual(['/slack/bot-token-??????', '/slack/signing-secret-??????']);
});

test('the alarm topic requires TLS and still lets CloudWatch alarms publish', () => {
  template.hasResourceProperties('AWS::SNS::TopicPolicy', {
    PolicyDocument: { Statement: Match.arrayWith([
      Match.objectLike({ Effect: 'Deny', Action: 'sns:Publish', Condition: { Bool: { 'aws:SecureTransport': 'false' } } }),
      Match.objectLike({
        Effect: 'Allow', Action: 'sns:Publish', Principal: { Service: 'cloudwatch.amazonaws.com' },
        Condition: { StringEquals: { 'aws:SourceAccount': { Ref: 'AWS::AccountId' } } },
      }),
    ]) },
  });
});
