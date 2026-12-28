"""Offline tests for modules/lambda/aws_monitor.py.

Run with the Lambda layer's dependencies on PYTHONPATH, for example:
    python -m unittest discover -s EC2/terraform/tests
"""

import datetime
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modules" / "lambda"))

# aws_monitor creates boto3 clients and reads env vars at import time. Stub
# boto3.client so the import never reads AWS profiles, credentials or region.
with mock.patch("boto3.client", return_value=mock.sentinel.unused_client):
    import aws_monitor  # noqa: E402


class FakeEC2:
    def describe_instances(self):
        return {"Reservations": [{"Instances": [{
            "InstanceId": "i-123",
            "InstanceType": "t3.micro",
            "State": {"Name": "running"},
            "LaunchTime": datetime.datetime(2026, 12, 1, 9, 0, 0),
            "PrivateIpAddress": "10.0.0.5",
            "SecurityGroups": [{"GroupId": "sg-other"}],
            "Tags": [
                {"Key": "Name", "Value": "web"},
                {"Key": "Usage", "Value": "prod-name"},
                {"Key": "HostName", "Value": "web-1"},
            ],
        }]}]}

    def describe_network_interfaces(self):
        return {"NetworkInterfaces": [{
            "Association": {"PublicIp": "203.0.113.10", "PublicDnsName": "ec2.example"},
            "Groups": [{"GroupId": "sg-1"}],
        }]}


class FakeELB:
    def describe_load_balancers(self):
        return {"LoadBalancers": [{
            "LoadBalancerName": "alb-1",
            "Scheme": "internet-facing",
            "AvailabilityZones": [{"LoadBalancerAddresses": [{"IpAddress": "198.51.100.1"}]}],
        }]}


class FakeRDS:
    def describe_db_instances(self):
        return {"DBInstances": []}


class FakeCloudFront:
    def list_distributions(self):
        return {"DistributionList": {"Items": [{"Id": "E1", "DomainName": "d1.cloudfront.net"}]}}


class FakeS3:
    def __init__(self):
        self.calls = []

    def put_object(self, **kwargs):
        self.calls.append(kwargs)


class FakeSNS:
    def __init__(self):
        self.messages = []

    def publish(self, **kwargs):
        self.messages.append(kwargs["Message"])


class LambdaHandlerTest(unittest.TestCase):
    def setUp(self):
        self.s3 = FakeS3()
        self.sns = FakeSNS()
        self.saved = {name: getattr(aws_monitor, name) for name in (
            "ec2_client", "elbv2_client", "rds_client", "cloudfront_client",
            "s3_client", "sns_client", "SNS_TOPIC_ARN", "S3_BUCKET", "EC2_SG_ID")}
        aws_monitor.ec2_client = FakeEC2()
        aws_monitor.elbv2_client = FakeELB()
        aws_monitor.rds_client = FakeRDS()
        aws_monitor.cloudfront_client = FakeCloudFront()
        aws_monitor.s3_client = self.s3
        aws_monitor.sns_client = self.sns
        aws_monitor.SNS_TOPIC_ARN = "arn:aws:sns:ap-northeast-2:000000000000:test"
        aws_monitor.S3_BUCKET = "test-bucket"
        aws_monitor.EC2_SG_ID = "sg-required"

    def tearDown(self):
        for name, value in self.saved.items():
            setattr(aws_monitor, name, value)

    def test_uploads_valid_xlsx(self):
        result = aws_monitor.lambda_handler({}, None)

        self.assertEqual(result["statusCode"], 200, result)
        self.assertFalse(any(m.startswith("오류 발생") for m in self.sns.messages), self.sns.messages)
        self.assertEqual(len(self.s3.calls), 1)
        call = self.s3.calls[0]
        self.assertEqual(call["Bucket"], "test-bucket")
        self.assertEqual(call["Key"], "aws_resources_status.xlsx")
        self.assertIsInstance(call["Body"], bytes)

        sheet = openpyxl.load_workbook(io.BytesIO(call["Body"])).active
        rows = list(sheet.iter_rows(values_only=True))
        cells = {value for row in rows[1:] for value in row}
        self.assertIn("Name", rows[0])
        self.assertTrue({"alb-1", "198.51.100.1", "203.0.113.10", "d1.cloudfront.net", "i-123"} <= cells)
        self.assertEqual(len(rows) - 1, 4)


if __name__ == "__main__":
    unittest.main()
