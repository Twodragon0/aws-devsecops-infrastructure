mock_provider "aws" {
  mock_resource "aws_lambda_layer_version" {
    defaults = { arn = "arn:aws:lambda:ap-northeast-2:111122223333:layer:aws_monitor_dependencies:1" }
  }
  mock_resource "aws_iam_role" {
    defaults = { arn = "arn:aws:iam::111122223333:role/aws_monitor_lambda_role" }
  }
  mock_resource "aws_lambda_function" {
    defaults = { arn = "arn:aws:lambda:ap-northeast-2:111122223333:function:aws_monitor_lambda" }
  }
  mock_resource "aws_cloudwatch_event_rule" {
    defaults = { arn = "arn:aws:events:ap-northeast-2:111122223333:rule/aws_monitor_schedule" }
  }
}

variables {
  ec2_sg_id          = "sg-1"
  vpc_endpoint_sg_id = "sg-2"
  sns_topic_arn      = "arn:aws:sns:ap-northeast-2:111122223333:aws-monitor-topic"
  s3_bucket          = "acme-monitor-reports"
}

run "runtime_policy_is_scoped" {
  command = apply

  assert {
    condition     = jsondecode(aws_iam_role_policy.lambda_monitor_runtime.policy).Statement[0].Resource == "arn:aws:s3:::acme-monitor-reports/aws_resources_status.xlsx"
    error_message = "S3 statement must target only the report object"
  }
  assert {
    condition     = jsondecode(aws_iam_role_policy.lambda_monitor_runtime.policy).Statement[0].Action == "s3:PutObject"
    error_message = "S3 statement must allow only PutObject"
  }
  assert {
    condition     = jsondecode(aws_iam_role_policy.lambda_monitor_runtime.policy).Statement[1].Resource == var.sns_topic_arn
    error_message = "SNS statement must target only the monitor topic"
  }
  assert {
    condition     = toset(jsondecode(aws_iam_role_policy.lambda_monitor_runtime.policy).Statement[2].Action) == toset(["rds:DescribeDBInstances", "cloudfront:ListDistributions"])
    error_message = "Describe statement must list exactly the two read APIs"
  }
  assert {
    condition     = length(jsondecode(aws_iam_role_policy.lambda_monitor_runtime.policy).Statement) == 3
    error_message = "Runtime policy must have exactly three statements"
  }
  assert {
    condition     = alltrue([for st in jsondecode(aws_iam_role_policy.lambda_monitor_runtime.policy).Statement : st.Effect == "Allow"])
    error_message = "Every runtime statement must be Allow"
  }
  assert {
    condition     = jsondecode(aws_iam_role_policy.lambda_monitor_runtime.policy).Statement[1].Action == "sns:Publish"
    error_message = "SNS statement must allow only Publish"
  }
  assert {
    condition     = aws_iam_role_policy_attachment.lambda_cloudwatch_policy_attachment.policy_arn == "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
    error_message = "Logging must use AWSLambdaBasicExecutionRole, not CloudWatchFullAccess (which grants sns:*)"
  }
  assert {
    condition = toset([
      aws_iam_role_policy_attachment.lambda_ec2_policy_attachment.policy_arn,
      aws_iam_role_policy_attachment.lambda_ssm_policy_attachment.policy_arn,
      aws_iam_role_policy_attachment.lambda_cloudwatch_policy_attachment.policy_arn,
      ]) == toset([
      "arn:aws:iam::aws:policy/AmazonEC2ReadOnlyAccess",
      "arn:aws:iam::aws:policy/AmazonSSMReadOnlyAccess",
      "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole",
    ])
    error_message = "Unexpected managed policy attachments on the monitor role"
  }
}
