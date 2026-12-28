variable "aws_monitor_report_bucket" {
  description = "Existing S3 bucket where the AWS monitor Lambda uploads aws_resources_status.xlsx (set TF_VAR_aws_monitor_report_bucket or -var)"
  type        = string

  validation {
    condition = alltrue([
      can(regex("^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$", var.aws_monitor_report_bucket)),
      !strcontains(var.aws_monitor_report_bucket, ".."),
      !can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+\\.[0-9]+$", var.aws_monitor_report_bucket)),
      !startswith(var.aws_monitor_report_bucket, "xn--"),
      !endswith(var.aws_monitor_report_bucket, "-s3alias"),
      var.aws_monitor_report_bucket != "your-s3-bucket",
    ])
    error_message = "Set aws_monitor_report_bucket to a real S3 bucket name (3-63 lowercase letters, digits, dots or hyphens; no '..', IP address form, xn-- prefix or -s3alias suffix), not the placeholder your-s3-bucket."
  }
}
