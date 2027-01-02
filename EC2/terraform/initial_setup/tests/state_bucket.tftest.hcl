mock_provider "aws" {}

run "state_bucket_is_not_emptied_on_destroy" {
  command = plan

  assert {
    condition     = aws_s3_bucket.terraform_state_bucket.force_destroy == false
    error_message = "The Terraform state bucket must not use force_destroy."
  }
}
