import * as cdk from 'aws-cdk-lib';
import { Match, Template } from 'aws-cdk-lib/assertions';
import { BackendStack } from '../lib/backend-stack';

// 배포할 때와 같은 기능 플래그로 합성한다.
const cdkConfig = require('../cdk.json');

type Statement = { Effect: string; Action: string | string[]; Resource: unknown };

const asArray = <T>(value: T | T[]): T[] => (Array.isArray(value) ? value : [value]);

describe('BackendStack', () => {
  let template: Template;

  beforeAll(() => {
    const app = new cdk.App({ context: cdkConfig.context });
    template = Template.fromStack(new BackendStack(app, 'TestStack'));
  });

  const onlyId = (type: string, props?: object): string => {
    const ids = Object.keys(template.findResources(type, props && { Properties: props }));
    expect(ids).toHaveLength(1);
    return ids[0];
  };

  const functionId = (prefix: string): string => {
    const ids = Object.keys(template.findResources('AWS::Lambda::Function')).filter((id) => id.startsWith(prefix));
    expect(ids).toHaveLength(1);
    return ids[0];
  };

  // 역할에 연결된 정책과 인라인 정책을 모두 모은다. 관리형 정책은 로그 기록용 하나만 허용한다.
  const statementsOf = (fnId: string): Statement[] => {
    const roleId = template.toJSON().Resources[fnId].Properties.Role['Fn::GetAtt'][0];
    const role = template.toJSON().Resources[roleId].Properties;
    expect(role.ManagedPolicyArns).toEqual([
      { 'Fn::Join': ['', ['arn:', { Ref: 'AWS::Partition' }, ':iam::aws:policy/service-role/AWSLambdaBasicExecutionRole']] },
    ]);
    const attached = Object.values(template.findResources('AWS::IAM::Policy'))
      .filter((policy) => policy.Properties.Roles.some((r: { Ref: string }) => r.Ref === roleId))
      .map((policy) => policy.Properties);
    const statements = [...attached, ...(role.Policies ?? [])].flatMap((policy) => policy.PolicyDocument.Statement);
    expect(statements.every((statement) => statement.Effect === 'Allow')).toBe(true);
    return statements;
  };

  test('가격 테이블은 Lambda와 화면이 쓰는 pricing_id를 키로 쓴다', () => {
    template.hasResourceProperties('AWS::DynamoDB::Table', {
      KeySchema: [{ AttributeName: 'pricing_id', KeyType: 'HASH' }],
      BillingMode: 'PAY_PER_REQUEST',
    });
  });

  test('역할에 따로 붙는 고객 관리형 정책이 없다', () => {
    template.resourceCountIs('AWS::IAM::ManagedPolicy', 0);
  });

  test('두 Lambda는 코드가 읽는 환경 변수로 테이블과 버킷을 받는다', () => {
    const table = { Ref: onlyId('AWS::DynamoDB::Table') };
    const bucket = { Ref: onlyId('AWS::S3::Bucket') };
    const resources = template.toJSON().Resources;

    const pricing = resources[functionId('PricingScraper')].Properties;
    expect(pricing.Handler).toBe('index.lambda_handler');
    expect(pricing.Environment.Variables).toEqual({ pricing_table: table, netcalc_bucket: bucket });

    const pops = resources[functionId('DistinctPopScraper')].Properties;
    expect(pops.Handler).toBe('index.lambda_handler');
    expect(pops.Environment.Variables).toEqual({ netcalc_bucket: bucket });
  });

  test('가격 수집 Lambda를 24시간마다 실행한다', () => {
    const scraper = functionId('PricingScraper');
    template.hasResourceProperties('AWS::Events::Rule', {
      ScheduleExpression: 'rate(1 day)',
      State: 'ENABLED',
      Targets: [Match.objectLike({ Arn: { 'Fn::GetAtt': [scraper, 'Arn'] } })],
    });
    template.hasResourceProperties('AWS::Lambda::Permission', {
      Action: 'lambda:InvokeFunction',
      Principal: 'events.amazonaws.com',
      FunctionName: { 'Fn::GetAtt': [scraper, 'Arn'] },
    });
  });

  test('가격 수집 Lambda에서 모든 리소스에 허용하는 작업은 가격 조회뿐이다', () => {
    const wildcard = statementsOf(functionId('PricingScraper')).filter((s) => asArray(s.Resource).includes('*'));
    expect(wildcard.flatMap((s) => asArray(s.Action)).sort()).toEqual([
      'pricing:DescribeServices',
      'pricing:GetAttributeValues',
      'pricing:GetProducts',
    ]);
  });

  test('접속 지점 Lambda는 버킷을 읽기만 한다', () => {
    const actions = statementsOf(functionId('DistinctPopScraper')).flatMap((s) => asArray(s.Action));
    expect(actions).toContain('s3:GetObject*');
    expect(actions.filter((action) => !/^s3:(Get|List)/.test(action))).toEqual([]);
  });

  test('AppSync는 IAM 인증만 받고 두 조회를 각 데이터 원본에 연결한다', () => {
    const [api] = Object.values(template.findResources('AWS::AppSync::GraphQLApi'));
    expect(api.Properties.AuthenticationType).toBe('AWS_IAM');
    expect(api.Properties.AdditionalAuthenticationProviders).toBeUndefined();
    template.resourceCountIs('AWS::AppSync::ApiKey', 0);

    template.resourceCountIs('AWS::AppSync::Resolver', 2);
    const sourceOf = (field: string) => {
      const resolver = template.toJSON().Resources[onlyId('AWS::AppSync::Resolver', { TypeName: 'Query', FieldName: field })];
      const sources = Object.values(template.findResources('AWS::AppSync::DataSource'))
        .filter((source) => source.Properties.Name === resolver.Properties.DataSourceName);
      expect(sources).toHaveLength(1);
      return sources[0].Properties;
    };
    expect(sourceOf('distinctPops')).toMatchObject({
      Type: 'AWS_LAMBDA',
      LambdaConfig: { LambdaFunctionArn: { 'Fn::GetAtt': [functionId('DistinctPopScraper'), 'Arn'] } },
    });
    expect(sourceOf('bulkPrices')).toMatchObject({
      Type: 'AMAZON_DYNAMODB',
      DynamoDBConfig: { TableName: { Ref: onlyId('AWS::DynamoDB::Table') } },
    });
  });

  test('로그인하지 않은 사용자는 두 조회만 호출할 수 있다', () => {
    const pool = { Ref: onlyId('AWS::Cognito::IdentityPool', { AllowUnauthenticatedIdentities: true }) };
    const [attachment] = Object.values(template.findResources('AWS::Cognito::IdentityPoolRoleAttachment'));
    expect(attachment.Properties.IdentityPoolId).toEqual(pool);
    expect(Object.keys(attachment.Properties.Roles)).toEqual(['unauthenticated']);

    const roleId = attachment.Properties.Roles.unauthenticated['Fn::GetAtt'][0];
    const role = template.toJSON().Resources[roleId].Properties;
    expect(role.AssumeRolePolicyDocument.Statement).toEqual([
      {
        Action: 'sts:AssumeRoleWithWebIdentity',
        Effect: 'Allow',
        Principal: { Federated: 'cognito-identity.amazonaws.com' },
        Condition: {
          StringEquals: { 'cognito-identity.amazonaws.com:aud': pool },
          'ForAnyValue:StringLike': { 'cognito-identity.amazonaws.com:amr': 'unauthenticated' },
        },
      },
    ]);

    expect(role.ManagedPolicyArns).toBeUndefined();
    const attached = Object.values(template.findResources('AWS::IAM::Policy'))
      .filter((policy) => policy.Properties.Roles.some((r: { Ref: string }) => r.Ref === roleId));
    expect(attached).toEqual([]);

    const apiArn = { 'Fn::GetAtt': [onlyId('AWS::AppSync::GraphQLApi'), 'Arn'] };
    const statements = role.Policies.flatMap((p: { PolicyDocument: { Statement: Statement[] } }) => p.PolicyDocument.Statement);
    expect(statements).toEqual([
      {
        Effect: 'Allow',
        Action: 'appsync:GraphQL',
        Resource: ['bulkPrices', 'distinctPops'].map((field) => ({
          'Fn::Join': ['', [apiArn, `/types/Query/fields/${field}`]],
        })),
      },
    ]);
  });
});
