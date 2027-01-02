// aws-exports.js는 deploy.sh가 만들고 커밋하지 않는다. 테스트와 CI 빌드에서만 이 파일로 대신한다.
const awsconfig = {
  aws_project_region: 'us-east-1',
  aws_cognito_identity_pool_id: 'us-east-1:00000000-0000-0000-0000-000000000000',
  aws_cognito_region: 'us-east-1',
  aws_appsync_graphqlEndpoint: 'https://example.invalid/graphql',
  aws_appsync_region: 'us-east-1',
  aws_appsync_authenticationType: 'AWS_IAM',
};

export default awsconfig;
