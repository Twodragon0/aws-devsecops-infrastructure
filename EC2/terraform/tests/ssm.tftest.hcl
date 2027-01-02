mock_provider "aws" {}

run "instance_reaches_ssm_through_the_endpoints" {
  command = plan

  # #257에서 필수가 되는 변수다.
  variables { aws_monitor_report_bucket = "acme-monitor-reports" }

  assert {
    condition     = aws_vpc.myproject_prod_vpc.enable_dns_support && aws_vpc.myproject_prod_vpc.enable_dns_hostnames
    error_message = "Private DNS for the endpoints needs DNS support and hostnames in the VPC."
  }

  assert {
    condition     = length(module.vpc_endpoints.private_dns_enabled) == 3 && alltrue(module.vpc_endpoints.private_dns_enabled)
    error_message = "All three SSM endpoints must use private DNS."
  }

  assert {
    condition     = length(aws_security_group.myproject_prod_vpc_endpoint_sg.egress) == 0
    error_message = "The endpoint security group must not allow outbound traffic."
  }

  assert {
    condition = [
      for rule in aws_security_group.myproject_prod_ec2_sg.egress : [rule.from_port, rule.to_port]
    ] == [[443, 443]]
    error_message = "The instance must only use HTTPS."
  }

  assert {
    condition = alltrue([
      for rule in aws_security_group.myproject_prod_ec2_sg.egress : length(coalesce(rule.cidr_blocks, [])) == 0
    ])
    error_message = "The instance must only reach the endpoint security group, not an address range."
  }
}
