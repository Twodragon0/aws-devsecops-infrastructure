import os
import xml.sax.saxutils as saxutils

OUTPUT_DIR = "courses/cloud-security-cohort-09/week-01"
DRAWIO_DIR = os.path.join(OUTPUT_DIR, "drawio")
IMAGES_DIR = os.path.join(OUTPUT_DIR, "images")

os.makedirs(DRAWIO_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)

# 1. DRAWIO XML GENERATION
cells = []

def add_cell(cid, value, style, x, y, w, h, parent="1"):
    val = saxutils.escape(value)
    cells.append(f'''        <mxCell id="{cid}" value="{val}" style="{style}" vertex="1" parent="{parent}">
          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />
        </mxCell>''')

def add_edge(eid, source, target, style, value="", parent="1", points=None):
    val = saxutils.escape(value)
    pts_xml = ""
    if points:
        pts_xml = '<mxPoint as="offset" />'
    cells.append(f'''        <mxCell id="{eid}" value="{val}" style="{style}" edge="1" parent="{parent}" source="{source}" target="{target}">
          <mxGeometry relative="1" as="geometry">{pts_xml}</mxGeometry>
        </mxCell>''')

# Header
add_cell("title", "인프라의 진화: On-Premise (IDC) vs Cloud (CDC)", 
         "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=24;fontStyle=1;fontColor=#0F172A;", 
         50, 30, 1100, 40)
add_cell("subtitle", "North-South 트래픽(경계 방어) vs East-West 트래픽(논리적/코드 기반 방어) & 서브넷 CIDR 설계 원칙", 
         "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=14;fontColor=#64748B;", 
         50, 70, 1100, 25)

# Left Box: On-Premise (IDC)
add_cell("box_onprem", "", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#CBD5E1;strokeWidth=2;arcSize=4;", 
         50, 110, 520, 540)
add_cell("onprem_header", "🏰 온프레미스 (IDC): 수직적 경계 방어", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#1E293B;strokeColor=#0F172A;fontColor=#FFFFFF;fontSize=16;fontStyle=1;arcSize=6;", 
         70, 125, 480, 45)
add_cell("onprem_badge", "트래픽 흐름: North-South 트래픽 중심 (외부 ↔ 내부)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EF4444;strokeColor=#DC2626;fontColor=#FFFFFF;fontSize=12;fontStyle=1;", 
         110, 180, 400, 28)

add_cell("op_internet", "🌐 외부 인터넷 (Public Internet)", 
         "ellipse;shape=cloud;whiteSpace=wrap;html=1;fillColor=#E2E8F0;strokeColor=#94A3B8;fontColor=#1E293B;fontSize=13;fontStyle=1;", 
         185, 220, 250, 60)
add_cell("op_fw", "🛡️ 관문 경계 방화벽 & IPS/IDS (물리 하드웨어)\n[Perimeter Defense / 수직 통제 관문]", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEE2E2;strokeColor=#EF4444;strokeWidth=2;fontColor=#991B1B;fontSize=12;fontStyle=1;", 
         120, 310, 380, 55)
add_cell("op_dmz", "🏢 DMZ 영역: L4/L7 스위치 & Web Server\n(공인 IP 노출 지점)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#F59E0B;fontColor=#92400E;fontSize=12;", 
         140, 395, 340, 50)
add_cell("op_internal", "🗄️ 내부망 (Internal DB & Core Server)\n[Flat Network - 일단 침투하면 횡적이동 용이]", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EDE9FE;strokeColor=#8B5CF6;fontColor=#5B21B6;fontSize=12;fontStyle=1;", 
         140, 475, 340, 50)

add_cell("op_notes", "⚠️ 온프레미스 보안의 한계점:\n• 경계선(Perimeter) 돌파 시 내부 확산(Lateral Movement) 방어 취약\n• 물리 장비 교체/정책 변경에 긴 리드타임 소요 (느린 민첩성)\n• IP 절약형 타이트한 서브넷 설계 관습 (고정 인프라 중심)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#475569;fontSize=11;align=left;spacingLeft=15;", 
         70, 545, 480, 85)

add_edge("e_op1", "op_internet", "op_fw", "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#EF4444;strokeWidth=3;endArrow=classic;endFill=1;", "North-South")
add_edge("e_op2", "op_fw", "op_dmz", "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#EF4444;strokeWidth=2;endArrow=classic;endFill=1;")
add_edge("e_op3", "op_dmz", "op_internal", "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#EF4444;strokeWidth=2;endArrow=classic;endFill=1;")


# Right Box: Cloud (CDC)
add_cell("box_cloud", "", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#CBD5E1;strokeWidth=2;arcSize=4;", 
         630, 110, 520, 540)
add_cell("cloud_header", "☁️ 클라우드 (CDC): 수평적 확장의 바다", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#1E293B;strokeColor=#0F172A;fontColor=#FFFFFF;fontSize=16;fontStyle=1;arcSize=6;", 
         650, 125, 480, 45)
add_cell("cloud_badge", "트래픽 흐름: East-West 트래픽 폭발 (서비스 ↔ 서비스)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#2563EB;strokeColor=#1D4ED8;fontColor=#FFFFFF;fontSize=12;fontStyle=1;", 
         690, 180, 400, 28)

add_cell("cl_igw", "🌐 Internet Gateway (IGW) & Cloud WAF\n(소프트웨어 정의 논리적 관문)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#E0F2FE;strokeColor=#0284C7;fontColor=#0369A1;fontSize=12;fontStyle=1;", 
         720, 225, 340, 45)
add_cell("cl_alb", "⚖️ Public Subnet: Application Load Balancer (ALB)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#E0E7FF;strokeColor=#6366F1;fontColor=#4338CA;fontSize=12;", 
         720, 290, 340, 40)

# Cloud MSA Container cluster
add_cell("cl_msa_bg", "Private Subnet: MSA / K8s 컨테이너 클러스터 (Micro-segmentation)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#F0FDF4;strokeColor=#22C55E;strokeWidth=2;strokeDasharray=3 3;fontColor=#15803D;fontSize=11;fontStyle=1;verticalAlign=top;spacingTop=8;", 
         650, 350, 480, 180)

add_cell("cl_pod_a", "📦 Pod A\n(Order Service)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#DCFCE7;strokeColor=#16A34A;fontColor=#166534;fontSize=11;fontStyle=1;", 
         670, 385, 120, 60)
add_cell("cl_pod_b", "📦 Pod B\n(Payment Service)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#DCFCE7;strokeColor=#16A34A;fontColor=#166534;fontSize=11;fontStyle=1;", 
         830, 385, 120, 60)
add_cell("cl_pod_c", "📦 Pod C\n(Inventory Service)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#DCFCE7;strokeColor=#16A34A;fontColor=#166534;fontSize=11;fontStyle=1;", 
         990, 385, 120, 60)

add_cell("cl_db", "🗄️ Aurora DB Multi-AZ (Security Group 통제)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#D97706;fontColor=#92400E;fontSize=11;fontStyle=1;", 
         720, 465, 340, 45)

add_cell("cl_notes", "🛡️ 클라우드 보안의 핵심 원칙:\n• SDN 논리적 보안: Security Group / NACL / VPC 라우팅으로 코드(IaC) 제어\n• East-West mTLS & 제로 트러스트: 서비스 간 상호 인증 필수\n• K8s / ASG 동적 확장에 대비한 광대역 CIDR 사전 설계 필수", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#475569;fontSize=11;align=left;spacingLeft=15;", 
         650, 545, 480, 85)

add_edge("e_cl1", "cl_igw", "cl_alb", "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#0284C7;strokeWidth=2;endArrow=classic;endFill=1;")
add_edge("e_cl2", "cl_alb", "cl_pod_a", "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#2563EB;strokeWidth=2;endArrow=classic;endFill=1;")
add_edge("e_cl3", "cl_pod_a", "cl_pod_b", "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#2563EB;strokeWidth=3;endArrow=classic;startArrow=classic;endFill=1;startFill=1;", "East-West")
add_edge("e_cl4", "cl_pod_b", "cl_pod_c", "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#2563EB;strokeWidth=3;endArrow=classic;startArrow=classic;endFill=1;startFill=1;", "East-West")
add_edge("e_cl5", "cl_pod_b", "cl_db", "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#D97706;strokeWidth=2;endArrow=classic;endFill=1;")


# Bottom Tip Box: CIDR Subnet allocation
add_cell("box_tip", "", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#3B82F6;strokeWidth=2;arcSize=6;", 
         50, 670, 1100, 150)
add_cell("tip_title", "💡 [실무 핵심 Tip] 클라우드 네트워크 설계 시 서브넷(Subnet CIDR) 할당의 법칙", 
         "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=15;fontStyle=1;fontColor=#1D4ED8;", 
         70, 680, 800, 30)

add_cell("tip_bad", "❌ 온프레미스식 타이트한 CIDR (/24)\n• 사용 가능 IP: 약 251개 (AWS 예약 5개 제외)\n• ASG 대량 스케일아웃 및 K8s Pod 생성 시 순식간에 IP 고갈\n• 결과: 신규 Pod 스케줄링 실패(Error: FailedCreatePodSandBox)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEE2E2;strokeColor=#F87171;fontColor=#991B1B;fontSize=11;align=left;spacingLeft=10;", 
         70, 715, 510, 85)

add_cell("tip_good", "✅ 클라우드 네이티브 광대역 CIDR (/16 VPC, /20 서브넷)\n• 서브넷당 사용 가능 IP: 약 4,091개 이상 확보\n• Pod 대량 스케일아웃 및 Multi-AZ 이중화 환경에서도 여유\n• 결과: 서비스 트래픽 폭증에도 네트워크 인프라 병목 사전 차단!", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#DCFCE7;strokeColor=#4ADE80;fontColor=#166534;fontSize=11;align=left;spacingLeft=10;", 
         620, 715, 510, 85)

xml_cells = "\n".join(cells)

drawio_content = f'''<mxfile host="app.diagrams.net" modified="2026-10-13T14:00:00.000Z" agent="Mozilla/5.0" version="21.0.0" type="device">
  <diagram id="diag_01_network" name="OnPremise_vs_Cloud_Network">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1200" pageHeight="850" background="#FFFFFF" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{xml_cells}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''

with open(os.path.join(DRAWIO_DIR, "01_onpremise_vs_cloud_network.drawio"), "w", encoding="utf-8") as f:
    f.write(drawio_content)

print("Saved 01_onpremise_vs_cloud_network.drawio successfully.")
