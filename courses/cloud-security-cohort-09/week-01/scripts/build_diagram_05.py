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

def add_edge(eid, source, target, style, value="", parent="1"):
    val = saxutils.escape(value)
    cells.append(f'''        <mxCell id="{eid}" value="{val}" style="{style}" edge="1" parent="{parent}" source="{source}" target="{target}">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>''')

# Header
add_cell("title", "실습을 위한 AWS 안전한 VPC 인프라 & SSM Session Manager 아키텍처", 
         "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=24;fontStyle=1;fontColor=#0F172A;", 
         50, 30, 1100, 40)
add_cell("subtitle", "포트 22 개방 없는 완벽한 프라이빗 접속 아키텍처 & 네트워크 보안 기초", 
         "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=14;fontColor=#64748B;", 
         50, 70, 1100, 25)

# Top AWS VPC Architecture
add_cell("box_vpc", "AWS Region (ap-northeast-2 서울) | VPC (10.0.0.0/16)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#0284C7;strokeWidth=2;arcSize=4;verticalAlign=top;spacingTop=10;fontColor=#0369A1;fontSize=13;fontStyle=1;", 
         50, 105, 1100, 420)

# IGW
add_cell("vpc_igw", "🌐 Internet Gateway (IGW)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#E0F2FE;strokeColor=#0284C7;fontColor=#0369A1;fontSize=11;fontStyle=1;", 
         80, 145, 200, 40)

# Public Subnet
add_cell("sub_pub", "Public Subnet (10.0.1.0/24) | Routing Table ➔ IGW (0.0.0.0/0)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#3B82F6;strokeWidth=1.5;verticalAlign=top;spacingTop=8;fontColor=#1E40AF;fontSize=11;fontStyle=1;", 
         80, 200, 460, 200)

add_cell("pub_alb", "⚖️ Application Load Balancer (ALB)\n• 공인 IP 노출\n• HTTPS 443 수신\n• WAF 연동", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#DBEAFE;strokeColor=#2563EB;fontColor=#1E3A8A;fontSize=11;", 
         100, 240, 200, 80)

add_cell("pub_nat", "🔁 NAT Gateway\n• 탄력적 IP (EIP) 할당\n• Private 리소스의\n  안전한 외부 아웃바운드 제공", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#DBEAFE;strokeColor=#2563EB;fontColor=#1E3A8A;fontSize=11;", 
         320, 240, 200, 80)

add_cell("pub_note", "🛡️ 권장 배치: 인터넷 연결이 필요한 ALB·NAT를 Public 서브넷에, 백엔드는 Private 서브넷에 배치", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#BFDBFE;fontColor=#1D4ED8;fontSize=10;align=center;", 
         100, 335, 420, 45)


# Private Subnet
add_cell("sub_priv", "Private Subnet (10.0.10.0/24) | Routing Table ➔ NAT GW 또는 VPC Endpoint", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#F0FDF4;strokeColor=#16A34A;strokeWidth=1.5;verticalAlign=top;spacingTop=8;fontColor=#166534;fontSize=11;fontStyle=1;", 
         580, 200, 540, 200)

add_cell("priv_ec2", "🖥️ EC2 App Workload Instance\n• Private IP만 보유 (퍼블릭 IP 없음)\n• SSM Agent 백그라운드 구동 중\n• 관리용 SSH 인바운드 불필요\n• SSM 엔드포인트로 HTTPS 아웃바운드", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#DCFCE7;strokeColor=#16A34A;strokeWidth=2;fontColor=#14532D;fontSize=11;align=left;spacingLeft=10;", 
         600, 240, 320, 95)

add_cell("priv_vpce", "🔌 AWS PrivateLink VPC Endpoints\n• ssm (엔드포인트)\n• ssmmessages (데이터 스트림)\n• ec2messages (세션 제어)\n➔ 인터넷 경유 없이 AWS 백본 사설 통신!", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#D97706;fontColor=#92400E;fontSize=10;align=left;spacingLeft=8;", 
         940, 240, 160, 140)

add_cell("priv_note", "✨ 핵심 성과: 인터넷에 노출된 포트가 0개여도 안전하게 서버에 터널링 접속 가능!", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#BBF7D0;fontColor=#15803D;fontSize=10;align=center;", 
         600, 345, 320, 35)

add_edge("e_vpc1", "vpc_igw", "pub_alb", "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#0284C7;strokeWidth=2;endArrow=classic;endFill=1;")
add_edge("e_vpc2", "pub_alb", "priv_ec2", "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#2563EB;strokeWidth=2;endArrow=classic;endFill=1;", "안전한 내부 포워딩")


# Bottom Box: SSH vs SSM Comparison
add_cell("box_access_comp", "", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;strokeWidth=2;arcSize=4;", 
         50, 545, 1100, 275)
add_cell("comp_header", "⚔️ EC2 인스턴스 접속 보안 패러다임 비교: 전통적 SSH 22 포트 vs AWS SSM Session Manager", 
         "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=16;fontStyle=1;fontColor=#0F172A;", 
         70, 555, 900, 30)

# Left: Bad Practice (SSH)
add_cell("c_bad", "❌ [위험 사례] 인터넷에 SSH 포트 22를 공개\n\n[엔지니어 PC] ──▶ [인터넷] ──▶ [EC2 Public IP (Port 22 SSH 오픈)]\n\n⚠️ 검토할 위험과 운영 부담:\n• 공개 SSH는 무차별 대입 공격의 표적이 될 수 있음\n• Bastion Host를 사용한다면 패치와 접근 통제 필요\n• SSH Private Key(*.pem) 분실·공유·회수 관리 필요\n• 명령 기록은 별도 감사 설정 필요", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEE2E2;strokeColor=#EF4444;strokeWidth=1.5;fontColor=#991B1B;fontSize=11;align=left;spacingLeft=12;", 
         70, 595, 510, 205)

# Right: Best Practice (SSM)
add_cell("c_good", "✅ [대안] AWS SSM Session Manager 방식\n\n[엔지니어 PC] ──▶ [IAM MFA 인증] ──▶ [AWS SSM] ◀── HTTPS 443 ── [Private EC2]\n\n🛡️ 구성과 감사 점검 사항:\n• SSH 인바운드 포트 없이 접속, SSM Agent의 아웃바운드 필요\n• 사용자 세션 권한과 인스턴스 역할을 별도로 구성\n• 콘솔·CLI 접속 가능 여부와 필요한 엔드포인트 확인\n• CloudTrail API 기록과 일반 셸 세션 내용 로깅을 별도 설정", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#DCFCE7;strokeColor=#16A34A;strokeWidth=2;fontColor=#14532D;fontSize=11;align=left;spacingLeft=12;", 
         620, 595, 510, 205)

xml_cells = "\n".join(cells)

drawio_content = f'''<mxfile host="app.diagrams.net" modified="2026-10-13T14:00:00.000Z" agent="Mozilla/5.0" version="21.0.0" type="device">
  <diagram id="diag_05_aws_ssm" name="AWS_VPC_and_SSM_Security">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1200" pageHeight="850" background="#FFFFFF" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{xml_cells}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''

with open(os.path.join(DRAWIO_DIR, "05_aws_vpc_ssm_secure_architecture.drawio"), "w", encoding="utf-8") as f:
    f.write(drawio_content)

print("Saved 05_aws_vpc_ssm_secure_architecture.drawio successfully.")
