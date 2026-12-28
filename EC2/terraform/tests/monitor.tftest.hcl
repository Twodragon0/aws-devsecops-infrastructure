mock_provider "aws" {}

run "rejects_placeholder" {
  command = plan
  variables { aws_monitor_report_bucket = "your-s3-bucket" }
  expect_failures = [var.aws_monitor_report_bucket]
}

run "rejects_invalid_name" {
  command = plan
  variables { aws_monitor_report_bucket = "My_Bucket" }
  expect_failures = [var.aws_monitor_report_bucket]
}

run "accepts_real_bucket" {
  command = plan
  variables { aws_monitor_report_bucket = "acme-monitor-reports" }
}

run "rejects_double_dot" {
  command = plan
  variables { aws_monitor_report_bucket = "a..b" }
  expect_failures = [var.aws_monitor_report_bucket]
}

run "rejects_ip_address_form" {
  command = plan
  variables { aws_monitor_report_bucket = "192.168.1.1" }
  expect_failures = [var.aws_monitor_report_bucket]
}
