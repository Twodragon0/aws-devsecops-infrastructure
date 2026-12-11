import os
import xml.sax.saxutils as saxutils

OUTPUT_DIR = "courses/cloud-security-cohort-09/week-01"
DRAWIO_DIR = os.path.join(OUTPUT_DIR, "drawio")
IMAGES_DIR = os.path.join(OUTPUT_DIR, "images")

cells = []

def add_cell(cid, value, style, x, y, w, h, parent="1"):
    val = saxutils.escape(value)
    cells.append(f'''        <mxCell id="{cid}" value="{val}" style="{style}" vertex="1" parent="{parent}">
          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />
        </mxCell>''')

# Header
add_cell("title", "주요 멀티 클라우드 3사 (CSP) 전격 비교 매트릭스", 
         "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=24;fontStyle=1;fontColor=#0F172A;", 
         50, 30, 1100, 40)
add_cell("subtitle", "AWS vs Azure vs Google Cloud 핵심 인프라 스펙 & 보안 거버넌스 아키텍처 비교", 
         "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=14;fontColor=#64748B;", 
         50, 70, 1100, 25)

# 3 Columns: AWS, Azure, GCP
# Column 1: AWS
add_cell("card_aws", "", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFBEB;strokeColor=#F59E0B;strokeWidth=2;arcSize=4;", 
         50, 110, 350, 530)
add_cell("h_aws", "🟧 AWS (Amazon Web Services)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#D97706;strokeColor=#B45309;fontColor=#FFFFFF;fontSize=15;fontStyle=1;", 
         65, 125, 320, 40)

add_cell("aws_comp", "💻 컴퓨팅: Amazon EC2\n• 가장 높은 글로벌 시장 점유율 및 성숙도\n• 700+ 다양한 인스턴스 패밀리 (Graviton 등)\n• 세밀한 탄력적 스케일링 (ASG)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#1E293B;fontSize=11;align=left;spacingLeft=10;", 
         65, 180, 320, 75)
add_cell("aws_stor", "🗄️ 스토리지: Amazon S3\n• 사실상의 오브젝트 스토리지 글로벌 표준\n• 99.999999999% (11 9s) 내구성\n• 수명주기 정책(Glacier) 및 WORM 잠금", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#1E293B;fontSize=11;align=left;spacingLeft=10;", 
         65, 265, 320, 75)
add_cell("aws_net", "🌐 네트워크: Amazon VPC\n• 리전(Region) 기반 가상 격리 네트워크\n• CIDR 불변성 (생성 후 변경 제한적)\n• VPC Peering, Transit Gateway(TGW)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#1E293B;fontSize=11;align=left;spacingLeft=10;", 
         65, 350, 320, 75)
add_cell("aws_iam", "🔑 IAM & 거버넌스: AWS Organizations\n• SCP (Service Control Policy) 가드레일\n• 세분화된 JSON 기반 IAM Policy 권한 통제\n• CloudTrail 전 계정 API 감사 로깅", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#1E293B;fontSize=11;align=left;spacingLeft=10;", 
         65, 435, 320, 75)
add_cell("aws_sec", "🛡️ 통합 보안: AWS Security Hub\n• GuardDuty (위협 탐지 ML 분석)\n• IAM Access Analyzer (과도한 권한 점검)\n• AWS WAF & Shield (DDoS 방어)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#F59E0B;fontColor=#92400E;fontSize=11;fontStyle=1;align=left;spacingLeft=10;", 
         65, 520, 320, 105)


# Column 2: Azure
add_cell("card_azure", "", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#3B82F6;strokeWidth=2;arcSize=4;", 
         425, 110, 350, 530)
add_cell("h_azure", "🟦 Microsoft Azure", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#2563EB;strokeColor=#1D4ED8;fontColor=#FFFFFF;fontSize=15;fontStyle=1;", 
         440, 125, 320, 40)

add_cell("az_comp", "💻 컴퓨팅: Virtual Machines (VM)\n• Windows Server 및 엔터프라이즈 친화적\n• Azure Hybrid Benefit으로 라이선스 절감\n• Microsoft Entra ID 원활한 연동", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#1E293B;fontSize=11;align=left;spacingLeft=10;", 
         440, 180, 320, 75)
add_cell("az_stor", "🗄️ 스토리지: Azure Blob Storage\n• 계층화 (Hot, Cool, Cold, Archive)\n• ADLS Gen2 통합 (빅데이터/분석 특화)\n• Microsoft 엔터프라이즈 에코시스템 결합", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#1E293B;fontSize=11;align=left;spacingLeft=10;", 
         440, 265, 320, 75)
add_cell("az_net", "🌐 네트워크: Azure Virtual Network (VNet)\n• 글로벌 VNet 피어링 (대역폭 고속 전송)\n• Network Security Group (NSG) 기반 제어\n• Azure Virtual WAN 통합 허브", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#1E293B;fontSize=11;align=left;spacingLeft=10;", 
         440, 350, 320, 75)
add_cell("az_iam", "🔑 IAM & 거버넌스: Microsoft Entra ID\n• 사내 Active Directory(AD) 연동 최강\n• 조건부 액세스(Conditional Access) 정책\n• 관리 그룹(Management Groups) & Azure Policy", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#1E293B;fontSize=11;align=left;spacingLeft=10;", 
         440, 435, 320, 75)
add_cell("az_sec", "🛡️ 통합 보안: Microsoft Defender for Cloud\n• 강력한 하이브리드/멀티클라우드 CSPM\n• Microsoft Sentinel (클라우드 SIEM/SOAR)\n• 위협 인텔리전스 글로벌 연동", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#DBEAFE;strokeColor=#3B82F6;fontColor=#1E40AF;fontSize=11;fontStyle=1;align=left;spacingLeft=10;", 
         440, 520, 320, 105)


# Column 3: GCP
add_cell("card_gcp", "", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#F0FDF4;strokeColor=#10B981;strokeWidth=2;arcSize=4;", 
         800, 110, 350, 530)
add_cell("h_gcp", "🟩 Google Cloud (GCP)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#059669;strokeColor=#047857;fontColor=#FFFFFF;fontSize=15;fontStyle=1;", 
         815, 125, 320, 40)

add_cell("gcp_comp", "💻 컴퓨팅: Compute Engine (GCE)\n• 업계 최속의 VM 프로비저닝 속도 (초 단위)\n• 커스텀 머신 스펙 (vCPU, RAM 자유 지정)\n• 쿠버네티스 원조: 최고 수준의 GKE", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#1E293B;fontSize=11;align=left;spacingLeft=10;", 
         815, 180, 320, 75)
add_cell("gcp_stor", "🗄️ 스토리지: Cloud Storage (GCS)\n• 단일 API 기반 멀티 리전/글로벌 버킷\n• 구글 글로벌 전용 광케이블 백본망 전송\n• 뛰어난 빅데이터(BigQuery) 직접 연동", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#1E293B;fontSize=11;align=left;spacingLeft=10;", 
         815, 265, 320, 75)
add_cell("gcp_net", "🌐 네트워크: Google VPC (글로벌 단일!)\n• [독보적 차별점] 전 세계 리전 단일 VPC 구성!\n• 단일 가상 네트워크에서 글로벌 서브넷 연결\n• Cloud Armor & Andromeda SDN 백본", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#1E293B;fontSize=11;align=left;spacingLeft=10;", 
         815, 350, 320, 75)
add_cell("gcp_iam", "🔑 IAM & 거버넌스: Cloud IAM\n• 명확한 리소스 트리: Org ➔ Folder ➔ Project\n• 역할(Predefined/Custom Role) 상속 모델\n• Cloud Audit Logs (불변 감사 기록)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#1E293B;fontSize=11;align=left;spacingLeft=10;", 
         815, 435, 320, 75)
add_cell("gcp_sec", "🛡️ 통합 보안: Security Command Center (SCC)\n• 설정 오류 및 웹 취약점 자동 감지\n• Event Threat Detection (이상 행동 감시)\n• 컨테이너 취약점 스캐닝 네이티브 내장", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#D1FAE5;strokeColor=#10B981;fontColor=#065F46;fontSize=11;fontStyle=1;align=left;spacingLeft=10;", 
         815, 520, 320, 105)


# Bottom Summary Box
add_cell("box_csp_summary", "", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#64748B;strokeWidth=2;arcSize=6;", 
         50, 660, 1100, 160)
add_cell("sum_title", "🎯 멀티 클라우드 보안 아키텍처 수립의 3대 핵심 거버넌스 수칙", 
         "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=15;fontStyle=1;fontColor=#0F172A;", 
         70, 670, 800, 25)

add_cell("sum_1", "1️⃣ 중앙화된 Identity Federation (SSO)\nCSP마다 로컬 사용자를 만들지 말고 Okta / Entra ID 등 단일 IdP에서 OIDC/SAML로 각 CSP의 IAM Role을 임시 위임 발급", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#334155;fontSize=11;align=left;spacingLeft=10;", 
         70, 700, 340, 105)
add_cell("sum_2", "2️⃣ IaC (Terraform) 보안 가드레일 표준화\nAWS VPC, Azure VNet, GCP VPC의 파편화된 콘솔 설정 대신 코드로 보안 정책(암호화 강제, 포트 제한)을 사전 통일", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#334155;fontSize=11;align=left;spacingLeft=10;", 
         430, 700, 340, 105)
add_cell("sum_3", "3️⃣ 멀티 클라우드 통합 CSPM 가시성 확보\nProwler, Wiz, Prisma Cloud 등 단일 도구로 멀티 CSP의 설정 오류 및 규제 준수 현황을 원스크린 통합 대시보드로 관제", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#334155;fontSize=11;align=left;spacingLeft=10;", 
         790, 700, 340, 105)

xml_cells = "\n".join(cells)

drawio_content = f'''<mxfile host="app.diagrams.net" modified="2026-10-13T14:00:00.000Z" agent="Mozilla/5.0" version="21.0.0" type="device">
  <diagram id="diag_02_csp" name="CSP_Comparison_Matrix">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1200" pageHeight="850" background="#FFFFFF" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{xml_cells}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''

with open(os.path.join(DRAWIO_DIR, "02_csp_comparison_matrix.drawio"), "w", encoding="utf-8") as f:
    f.write(drawio_content)

print("Saved 02_csp_comparison_matrix.drawio successfully.")
