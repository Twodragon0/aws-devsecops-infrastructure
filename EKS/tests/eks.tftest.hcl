mock_provider "aws" {
  mock_data "aws_iam_policy_document" {
    defaults = { json = "{}" }
  }
  mock_data "aws_partition" {
    defaults = { partition = "aws", dns_suffix = "amazonaws.com" }
  }
  mock_data "aws_iam_session_context" {
    defaults = { issuer_arn = "arn:aws:iam::123456789012:role/test" }
  }
  mock_data "aws_caller_identity" {
    defaults = { account_id = "123456789012", arn = "arn:aws:iam::123456789012:role/test" }
  }
}
mock_provider "kubernetes" {}
mock_provider "tls" {}
mock_provider "time" {}

run "cluster_plan" {
  command = plan

  assert {
    condition     = module.eks.cluster_version == "1.36"
    error_message = "The cluster must use the supported default version."
  }

  # 모듈 21은 선언하지 않은 기본 애드온을 설치하지 않는다.
  assert {
    condition     = toset(keys(module.eks.cluster_addons)) == toset(["coredns", "kube-proxy", "vpc-cni"])
    error_message = "CoreDNS, kube-proxy and VPC CNI must be managed as add-ons."
  }

  assert {
    condition     = output.eks_cluster_id == var.cluster_name
    error_message = "The cluster output must not be null."
  }

  # 프라이빗 DNS를 켠 같은 서비스의 엔드포인트가 둘이면 AWS가 생성을 거부한다.
  assert {
    condition     = length(output.vpc_endpoints) == 3
    error_message = "Each service must have exactly one interface endpoint."
  }
}
