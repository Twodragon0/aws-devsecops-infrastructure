import * as cdk from 'aws-cdk-lib';
import { Template } from 'aws-cdk-lib/assertions';
import { Source } from 'aws-cdk-lib/aws-s3-deployment';
import { FrontendStack } from '../lib/frontend-stack';

const cdkConfig = require('../cdk.json');
const API_URL = 'https://api.example.com/graphql';

describe('FrontendStack', () => {
  let template: Template;

  beforeAll(() => {
    // 화면을 빌드하지 않아도 합성할 수 있게 배포할 파일만 바꾼다.
    const site = Source.asset(__dirname);
    const asset = jest.spyOn(Source, 'asset').mockReturnValue(site);
    const app = new cdk.App({ context: cdkConfig.context });
    template = Template.fromStack(new FrontendStack(app, 'TestStack', { apiUrl: API_URL }));
    asset.mockRestore();
  });

  const contentSecurityPolicy = (): string => {
    const [fn] = Object.values(template.findResources('AWS::CloudFront::Function'));
    const parts: (string | { Ref: string })[] = fn.Properties.FunctionCode['Fn::Join'][1];
    const code = parts.map((part) => (typeof part === 'string' ? part : `<${part.Ref}>`)).join('');
    const policy = /headers\['content-security-policy'\] = \{ value: "([^"]*)"\}/.exec(code);
    expect(policy).not.toBeNull();
    return policy![1];
  };

  test('모든 버킷이 공개 접근을 막는다', () => {
    const buckets = Object.values(template.findResources('AWS::S3::Bucket'));
    expect(buckets.length).toBeGreaterThan(0);
    for (const bucket of buckets) {
      expect(bucket.Properties.PublicAccessBlockConfiguration).toEqual({
        BlockPublicAcls: true,
        BlockPublicPolicy: true,
        IgnorePublicAcls: true,
        RestrictPublicBuckets: true,
      });
    }
  });

  test('보안 헤더 함수를 응답에 연결한다', () => {
    const [fnId] = Object.keys(template.findResources('AWS::CloudFront::Function'));
    const [distribution] = Object.values(template.findResources('AWS::CloudFront::Distribution'));
    expect(distribution.Properties.DistributionConfig.DefaultCacheBehavior.FunctionAssociations).toEqual([
      { EventType: 'viewer-response', FunctionARN: { 'Fn::GetAtt': [fnId, 'FunctionARN'] } },
    ]);
  });

  // 알려진 결함: API 주소 뒤에 세미콜론이 없어 img-src가 default-src의 값으로 붙는다.
  // 스택을 고치면 img-src를 별도 지시어로 기대하도록 바꾼다.
  test('알려진 결함: img-src가 default-src에 붙어 있다', () => {
    expect(contentSecurityPolicy().split(';').map((directive) => directive.trim())).toEqual([
      `default-src 'self' https://cognito-identity.<AWS::Region>.amazonaws.com ${API_URL} img-src 'self' data:`,
      "font-src 'self' data:",
      "script-src 'self'",
      "style-src 'self' 'unsafe-inline'",
      "object-src 'none'",
    ]);
  });
});
