"""가격 수집 Lambda와 접속 지점 Lambda의 테스트.

boto3를 가짜 모듈로 바꾸므로 AWS 자격 증명이나 추가 패키지가 필요 없다.
상품 설명 문구는 AWS 공개 가격표(us-east-1)에 있는 것을 쓴다. NAT 게이트웨이 문구만 Lambda의 조회 조건에서 가져왔다.
실행: python3 -m unittest discover -s test/lambda -v
"""
import importlib.util
import io
import json
import os
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

FUNCTIONS = Path(__file__).resolve().parents[2] / "lib" / "functions"
REGION = "US East (N. Virginia)"


class FakeAws:
    """Lambda가 쓰는 pricing, dynamodb, s3 호출만 흉내 낸다."""

    def __init__(self, products=(), page_size=100):
        self.products = list(products)
        self.page_size = page_size
        self.requests = []
        self.puts = []
        self.objects = {}

    def get_products(self, ServiceCode, Filters, MaxResults, NextToken="0"):
        self.requests.append((ServiceCode, NextToken))
        wanted = {f["Field"]: f["Value"] for f in Filters}
        found = []
        for service, product in self.products:
            fields = {**product["product"]["attributes"], "productFamily": product["product"].get("productFamily")}
            if service == ServiceCode and all(fields.get(k) == v for k, v in wanted.items()):
                found.append(json.dumps(product))
        start = int(NextToken)
        end = start + self.page_size
        response = {"PriceList": found[start:end]}
        if end < len(found):
            response["NextToken"] = str(end)
        return response

    def put_item(self, TableName, Item):
        self.puts.append((TableName, Item["pricing_id"]["S"], Item["pricePerUnit"]["N"]))

    def Bucket(self, name):
        return types.SimpleNamespace(
            put_object=lambda Key, Body: self.objects.__setitem__((name, Key), Body)
        )

    def get_object(self, Bucket, Key):
        return {"Body": io.BytesIO(self.objects[(Bucket, Key)])}

    @property
    def prices(self):
        return {price_id: price for _, price_id, price in self.puts}


def product(service, dimensions, family=None, **attributes):
    """dimensions는 (설명, 가격) 목록이다. 가격이 문자열이면 USD로 본다."""
    price_dimensions = {
        f"d{i}": {"description": text, "pricePerUnit": {"USD": price} if isinstance(price, str) else price}
        for i, (text, price) in enumerate(dimensions)
    }
    return service, {
        "product": {"productFamily": family, "attributes": attributes},
        "terms": {"OnDemand": {"term": {"priceDimensions": price_dimensions}}},
    }


def grouped(service, description, price, family=None, **attributes):
    return product(service, [("", price)], family, groupDescription=description, location=REGION, **attributes)


class LambdaTestCase(unittest.TestCase):
    def load(self, function, aws):
        boto3 = types.ModuleType("boto3")
        boto3.client = boto3.resource = lambda *args, **kwargs: aws
        env = {"pricing_table": "prices", "netcalc_bucket": "bucket"}
        for patcher in (mock.patch.dict(sys.modules, {"boto3": boto3}), mock.patch.dict(os.environ, env)):
            patcher.start()
            self.addCleanup(patcher.stop)
        spec = importlib.util.spec_from_file_location(function, FUNCTIONS / function / "index.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def scrape(self, *products, page_size=100):
        aws = FakeAws(products, page_size)
        result = self.load("PricingScraper", aws).lambda_handler({}, None)
        self.assertEqual(result["statusCode"], 200)
        return aws


class PricingScraperTest(LambdaTestCase):
    def assert_price(self, item, price_id):
        self.assertEqual(self.scrape(item).prices, {f"{price_id}--{REGION}": "0.05"})

    def test_price_ids_match_the_ids_the_frontend_requests(self):
        tgw = {"group": "AWSTransitGateway"}
        vpn = {"group": "AWSClientVPN"}
        cases = [
            ("att_vpc", grouped("AmazonVPC", "Hourly charge for Transit Gateway VPC Attachments", "0.05", **tgw)),
            ("att_vpn", grouped("AmazonVPC", "Hourly charge for Transit Gateway Site-to-Site VPN attachments", "0.05", **tgw)),
            ("att_dx", grouped("AmazonVPC", "Hourly charge for Transit Gateway AWS Direct Connect Gateway attachments", "0.05", **tgw)),
            ("pergb_vpc", grouped("AmazonVPC", "Charge for per GB data processed by AWS Transit Gateways for VPC attachments", "0.05", **tgw)),
            ("pergb_vpn", grouped("AmazonVPC", "Charge for per GB data processed by AWS Transit Gateways  for Site-to-Site VPN attachments", "0.05", **tgw)),
            ("pergb_dx", grouped("AmazonVPC", "Charge for per GB data processed by AWS Transit Gateways for AWS Direct Connect Gateway attachments", "0.05", **tgw)),
            ("att_cvpn", grouped("AmazonVPC", "Hourly charge for Client VPN connections", "0.05", operation="ClientVPNConnections", **vpn)),
            ("att_endp_cvpn", grouped("AmazonVPC", "Hourly charge for Client VPN Endpoints", "0.05", operation="ClientVPNEndpoints", **vpn)),
            ("att_natg", grouped("AmazonEC2", "Hourly charge for NAT Gateways", "0.05", "NAT Gateway")),
            ("pergb_natg", grouped("AmazonEC2", "Charge for per GB data processed by NatGateways", "0.05", "NAT Gateway")),
            ("att_nlb", grouped("AWSELB", "LoadBalancer hourly usage by Network Load Balancer", "0.05", "Load Balancer-Network")),
            ("att_alb", grouped("AWSELB", "LoadBalancer hourly usage by Application Load Balancer", "0.05", "Load Balancer-Application")),
            ("att_glb", grouped("AWSELB", "LoadBalancer hourly usage by Gateway Load Balancer", "0.05", "Load Balancer-Gateway")),
            ("plcu_nlb", grouped("AWSELB", "Used Network Load Balancer capacity units-hr", "0.05", "Load Balancer-Network")),
            ("plcu_alb", grouped("AWSELB", "Used Application Load Balancer capacity units-hr", "0.05", "Load Balancer-Application")),
            ("plcu_glb", grouped("AWSELB", "Used Gateway Load Balancer capacity units-hr", "0.05", "Load Balancer-Gateway")),
            ("att_vpce", grouped("AmazonVPC", "Hourly charge for VPC Endpoints", "0.05", "VpcEndpoint")),
        ]
        for price_id, item in cases:
            with self.subTest(price_id):
                self.assert_price(item, price_id)

    # 알려진 결함: 화면은 att_endp_glb와 pergb_glb를 찾지만 Lambda는 다른 ID로 저장한다.
    # Lambda를 고치면 아래 기대값을 화면이 찾는 ID로 바꾼다.
    def test_known_defect_gateway_load_balancer_endpoint_ids(self):
        for price_id, description in (
            ("att_endpendp_glb", "Hourly charge for AWS Gateway Load Balancer VPC Endpoint"),
            ("pergbendp_glb", "Charge for per GB data processed by AWS Gateway Load Balancer VPC Endpoint"),
        ):
            with self.subTest(price_id):
                self.assert_price(grouped("AmazonVPC", description, "0.05", "VpcEndpoint"), price_id)

    @staticmethod
    def vpn_connection(usage_type, price):
        return product(
            "AmazonVPC", [("", price)], "Cloud Connectivity",
            endpointType="IPsec", operation="CreateVpnConnection", usagetype=usage_type, location=REGION,
        )

    def test_site_to_site_vpn_connection_hour(self):
        self.assert_price(self.vpn_connection("VPN-Usage-Hours:ipsec.1", "0.05"), "vpnh_vpc")

    # 알려진 결함: 규격이 다른 VPN 연결이 모두 vpnh_vpc에 저장되어, 마지막에 온 가격이 표준 연결의 가격을 덮어쓴다.
    # Lambda를 고치면 기대값을 표준 연결의 0.05로 바꾼다.
    def test_known_defect_vpn_sizes_overwrite_each_other(self):
        aws = self.scrape(
            self.vpn_connection("VPN-Usage-Hours:ipsec.1", "0.05"),
            self.vpn_connection("USE1-VPN-large-Usage-Hours:ipsec.1", "0.60"),
        )
        self.assertEqual(aws.prices, {f"vpnh_vpc--{REGION}": "0.60"})

    def test_tiered_prices_are_stored_per_tier(self):
        endpoint = product(
            "AmazonVPC",
            [
                ("$0.01 per GB for upto 1 PB monthly data processed by VPC Endpoints", "0.01"),
                ("$0.006 per GB for more than 1 PB and less than 5 PB monthly data processed by VPC Endpoints", "0.006"),
                ("$0.004 per GB for more than 5 PB monthly data processed by VPC Endpoints", "0.004"),
            ],
            "VpcEndpoint",
            groupDescription="Charge for per GB data processed by VPC Endpoints",
            location=REGION,
        )
        def dns(description, family, *tiers):
            return product("AmazonRoute53", tiers, family, description=description, location=REGION)

        items = [
            endpoint,
            dns(
                "Queries", "DNS Query",
                ("$0.40 per 1,000,000 resolver queries for the first 1 Billion queries", "0.0000004"),
                ("$0.20 per 1,000,000 resolver queries over 1 Billion queries", "0.0000002"),
            ),
            dns(
                "DNS Firewall", "DNS Query",
                ("$0.60 per 1,000,000 queries inspected by the firewall for the first 1 Billion queries", "0.0000006"),
                ("$0.40 per 1,000,000 queries inspected by the firewall over 1 Billion queries", "0.0000004"),
            ),
            dns("DNS Firewall", "DNS Domain Names", ("$0.0005 per DomainName stored within domain lists.", "0.0005")),
            dns("Endpoint", "DNS Query", ("$0.125 per hour per Resolver Network Interface", "0.125")),
        ]
        self.assertEqual(
            self.scrape(*items).prices,
            {
                f"pergb_vpce_lm1--{REGION}": "0.01",
                f"pergb_vpce_lm2--{REGION}": "0.006",
                f"pergb_vpce_lm3--{REGION}": "0.004",
                f"dnsr_ul--{REGION}": "0.0000004",
                f"dnsr_ol--{REGION}": "0.0000002",
                f"dnsfw_ul--{REGION}": "0.0000006",
                f"dnsfw_ol--{REGION}": "0.0000004",
                f"dnsfw_pdmn--{REGION}": "0.0005",
                f"att_dnsr_endp--{REGION}": "0.125",
            },
        )

    def test_network_firewall_hour_and_data(self):
        items = [
            product("AWSNetworkFirewall", [(text, price)], "AWS Firewall", subcategory=sub, location=REGION)
            for sub, text, price in (
                ("Endpoint", "per endpoint hour for AWS Network Firewall", "0.395"),
                ("Throughput", "per GB processed by AWS Network Firewall", "0.065"),
            )
        ]
        self.assertEqual(
            self.scrape(*items).prices,
            {f"att_endp_nwfw--{REGION}": "0.395", f"pergb_nwfw--{REGION}": "0.065"},
        )

    def test_data_transfer_ids_use_both_regions(self):
        def transfer(service, kind, family=None):
            return product(service, [("", "0.02")], family, transferType=kind, fromLocation="A", toLocation="B")

        aws = self.scrape(
            transfer("AWSDataTransfer", "InterRegion Outbound"),
            transfer("AmazonEC2", "IntraRegion"),
            transfer("AWSDirectConnect", "InterRegion Outbound", "Data Transfer"),
            transfer("AWSDirectConnect", "IntraRegion Outbound", "Data Transfer"),
        )
        self.assertEqual(
            aws.prices,
            {
                "DT_InterRegion--A---B": "0.02",
                "DT_IntraRegion--A---B": "0.02",
                "DX_DT_InterRegion--A---B": "0.02",
                "DX_DT_IntraRegion--A---B": "0.02",
            },
        )

    def test_internet_transfer_uses_the_highest_tier(self):
        tiers = [("", "0.05"), ("", "0.09"), ("", "0.0")]
        aws = self.scrape(product("AWSDataTransfer", tiers, transferType="AWS Outbound", fromLocation=REGION))
        self.assertEqual(aws.prices, {f"DTO_Internet--{REGION}": "0.09"})

    def test_cny_is_used_when_usd_is_missing(self):
        item = grouped("AmazonEC2", "Hourly charge for NAT Gateways", {"CNY": "0.05"}, "NAT Gateway")
        self.assert_price(item, "att_natg")

    def test_every_page_is_read_for_every_query(self):
        # 조회마다 빈 페이지 3개를 돌려준다. 모든 조회가 마지막 페이지까지 요청해야 한다.
        class ThreePages(FakeAws):
            def get_products(self, ServiceCode, Filters, MaxResults, NextToken="0"):
                self.requests.append((ServiceCode, json.dumps(Filters), NextToken))
                response = {"PriceList": []}
                if int(NextToken) < 2:
                    response["NextToken"] = str(int(NextToken) + 1)
                return response

        aws = ThreePages()
        self.load("PricingScraper", aws).lambda_handler({}, None)
        pages = {}
        for service, filters, token in aws.requests:
            pages.setdefault((service, filters), []).append(token)
        self.assertEqual(len(pages), 19)
        for query, tokens in pages.items():
            with self.subTest(query):
                self.assertEqual(tokens, ["0", "1", "2"])

    def test_items_on_later_pages_are_stored(self):
        items = [
            product("AWSDataTransfer", [("", "0.09")], transferType="AWS Outbound", fromLocation=f"R{i}")
            for i in range(5)
        ]
        aws = self.scrape(*items, page_size=2)
        self.assertEqual(set(aws.prices), {f"DTO_Internet--R{i}" for i in range(5)})
        self.assertEqual({table for table, _, _ in aws.puts}, {"prices"})

    def test_dedicated_connection_price_and_distinct_pops(self):
        def port(pop, capacity, region=REGION):
            return product(
                "AWSDirectConnect", [("", "2.25")], operation="CreateDirectConnectPort", connectionType="Dedicated",
                capacity=capacity, directConnectLocation=pop, location=region,
            )

        aws = self.scrape(port("PoP 1", "1G"), port("PoP 1", "10G"), port("PoP 2", "10G", "Asia Pacific (Seoul)"))
        self.assertEqual(set(aws.prices), {"dx_d_1G--PoP 1", "dx_d_10G--PoP 1", "dx_d_10G--PoP 2"})

        # 수집 Lambda가 저장한 파일을 조회 Lambda가 그대로 읽을 수 있어야 한다.
        pops = self.load("DistinctPopScraper", aws).lambda_handler({}, None)
        self.assertEqual(
            pops,
            [{"pop": "PoP 1", "region": REGION}, {"pop": "PoP 2", "region": "Asia Pacific (Seoul)"}],
        )

    def test_malformed_transit_gateway_product_does_not_stop_the_run(self):
        broken = product("AmazonVPC", [("", "0.05")], group="AWSTransitGateway")
        good = grouped("AmazonVPC", "Hourly charge for Transit Gateway VPC Attachments", "0.05", group="AWSTransitGateway")
        self.assertEqual(self.scrape(broken, good).prices, {f"att_vpc--{REGION}": "0.05"})


if __name__ == "__main__":
    unittest.main()
