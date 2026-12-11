import os
import re
from xml.sax.saxutils import escape

OUTPUT_DIR = "courses/cloud-security-cohort-09/week-01"
DRAWIO_DIR = os.path.join(OUTPUT_DIR, "drawio")

files = [
    ("01_onpremise_vs_cloud_network.drawio", "diag_01", "1. OnPremise vs Cloud Network"),
    ("02_csp_comparison_matrix.drawio", "diag_02", "2. CSP 3사 비교 매트릭스"),
    ("03_security_immunity_and_scale.drawio", "diag_03", "3. 면역 비유 및 규모별 전략"),
    ("04_devsecops_and_cnapp_architecture.drawio", "diag_04", "4. DevSecOps & CNAPP"),
    ("05_aws_vpc_ssm_secure_architecture.drawio", "diag_05", "5. AWS VPC & SSM 보안"),
    ("06_security_patch_response_flow.drawio", "diag_06", "6. 긴급 취약점 대응 절차")
]

diagrams_xml = []

for fname, did, dname in files:
    fpath = os.path.join(DRAWIO_DIR, fname)
    if os.path.exists(fpath):
        with open(fpath, "r", encoding="utf-8") as f:
            content = f.read()
            match = re.search(r'<diagram[^>]*>(.*?)</diagram>', content, re.DOTALL)
            if match:
                inner = match.group(1)
                diagrams_xml.append(f'  <diagram id="{did}" name="{escape(dname)}">\n{inner.strip()}\n  </diagram>')

all_in_one_content = f'''<mxfile host="app.diagrams.net" modified="2026-10-13T14:00:00.000Z" agent="Mozilla/5.0" version="21.0.0" type="device">
{chr(10).join(diagrams_xml)}
</mxfile>'''

all_in_one_path = os.path.join(DRAWIO_DIR, "00_cloud_security_week1_all_in_one.drawio")
with open(all_in_one_path, "w", encoding="utf-8") as f:
    f.write(all_in_one_content)

print(f"Created all-in-one drawio: {all_in_one_path}")
