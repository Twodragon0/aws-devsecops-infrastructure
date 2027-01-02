mock_provider "aws" {}

run "monitor_topic_is_encrypted" {
  command = plan

  variables { aws_monitor_report_bucket = "acme-monitor-reports" }

  assert {
    condition     = aws_sns_topic.aws_monitor_topic.kms_master_key_id == "alias/aws/sns"
    error_message = "The monitor SNS topic must be encrypted."
  }
}
