variable "aws_monitor_report_bucket" {
  description = "Existing S3 bucket where the AWS monitor Lambda uploads aws_resources_status.xlsx"
  type        = string

  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$", var.aws_monitor_report_bucket)) && var.aws_monitor_report_bucket != "your-s3-bucket"
    error_message = "Set aws_monitor_report_bucket to a real S3 bucket name (3-63 lowercase letters, digits, dots or hyphens), not the placeholder your-s3-bucket."
  }
}
