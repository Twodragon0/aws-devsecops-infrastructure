import os
import xml.sax.saxutils as saxutils

OUTPUT_DIR = "courses/cloud-security-cohort-09/week-01"
DRAWIO_DIR = os.path.join(OUTPUT_DIR, "drawio")
IMAGES_DIR = os.path.join(OUTPUT_DIR, "images")

cells = []

def add_cell(cid, value, style, x, y, w, h, parent="1"):
    val = saxutils.escape(value, {'"': '&quot;'})
    cells.append(f'''        <mxCell id="{cid}" value="{val}" style="{style}" vertex="1" parent="{parent}">
          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />
        </mxCell>''')

def add_edge(eid, source, target, style, value="", parent="1"):
    val = saxutils.escape(value, {'"': '&quot;'})
    cells.append(f'''        <mxCell id="{eid}" value="{val}" style="{style}" edge="1" parent="{parent}" source="{source}" target="{target}">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>''')

# Header
add_cell("title", "모던 보안 패러다임: DevSecOps (Shift Left) & CNAPP 아키텍처", 
         "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=24;fontStyle=1;fontColor=#0F172A;", 
         50, 30, 1100, 40)
add_cell("subtitle", "배포 병목 탈피! 개발 전 주기 자동화 보안 내재화와 클라우드 네이티브 보호 플랫폼", 
         "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=14;fontColor=#64748B;", 
         50, 70, 1100, 25)

# Top Box: DevSecOps Pipeline
add_cell("box_pipe", "", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#CBD5E1;strokeWidth=2;arcSize=4;", 
         50, 105, 1100, 320)
add_cell("pipe_header", "🔄 DevSecOps 파이프라인 (Shift Left 전략)", 
         "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=16;fontStyle=1;fontColor=#1E293B;", 
         70, 115, 600, 30)

# Legacy vs Modern banner
add_cell("legacy_bar", "❌ 기존 모델 (레거시): 개발(Dev) ──▶ 운영(Ops) ──▶ 🛑 [보안팀 경찰관 검수 - 배포 병목 & 오픈 직전 재개발]", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEE2E2;strokeColor=#EF4444;fontColor=#991B1B;fontSize=11;fontStyle=1;", 
         70, 150, 1060, 30)

# 5 Pipeline Steps
add_cell("p_1", "1️⃣ Plan & Code\n\n• IDE 실시간 보안 린터\n• Pre-commit Hook\n• 시크릿 유출 차단\n(Gitleaks, Trufflehog)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#3B82F6;strokeWidth=1.5;fontColor=#1E3A8A;fontSize=11;", 
         70, 195, 195, 140)

add_cell("p_2", "2️⃣ Build (CI)\n\n• SAST (정적 코드 분석)\n(SonarQube, Semgrep)\n• SCA (오픈소스 의존성)\n(Snyk, Dependency-Check)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#3B82F6;strokeWidth=1.5;fontColor=#1E3A8A;fontSize=11;", 
         285, 195, 195, 140)

add_cell("p_3", "3️⃣ Test & Package\n\n• 컨테이너 취약점 스캔\n(Trivy, Grype)\n• DAST (동적 웹 분석)\n(OWASP ZAP)\n• SBOM 생성", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#3B82F6;strokeWidth=1.5;fontColor=#1E3A8A;fontSize=11;", 
         500, 195, 195, 140)

add_cell("p_4", "4️⃣ Deploy (CD)\n\n• IaC 보안 템플릿 검사\n(Checkov, tfsec)\n• 서명 검증 (Cosign)\n• 배포 승인 가드레일", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#3B82F6;strokeWidth=1.5;fontColor=#1E3A8A;fontSize=11;", 
         715, 195, 195, 140)

add_cell("p_5", "5️⃣ Monitor & Run\n\n• 런타임 위협 탐지\n(Falco, eBPF)\n• API 비정상 행위 감시\n• 자동 격리 및 알림", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#3B82F6;strokeWidth=1.5;fontColor=#1E3A8A;fontSize=11;", 
         930, 195, 200, 140)

add_cell("shift_left_bar", "⬅️⬅️⬅️ [Shift Left]: 보안을 파이프라인 가장 왼쪽(개발 초기)으로 이동하여 버그 수정 비용을 90% 이상 절감!", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#DCFCE7;strokeColor=#10B981;fontColor=#065F46;fontSize=12;fontStyle=1;", 
         70, 350, 1060, 35)

add_edge("pe_1", "p_1", "p_2", "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#3B82F6;strokeWidth=2;endArrow=classic;endFill=1;")
add_edge("pe_2", "p_2", "p_3", "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#3B82F6;strokeWidth=2;endArrow=classic;endFill=1;")
add_edge("pe_3", "p_3", "p_4", "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#3B82F6;strokeWidth=2;endArrow=classic;endFill=1;")
add_edge("pe_4", "p_4", "p_5", "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#3B82F6;strokeWidth=2;endArrow=classic;endFill=1;")


# Bottom Box: CNAPP 3 Pillars & Zero Trust
add_cell("box_cnapp", "", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;strokeWidth=2;arcSize=4;", 
         50, 440, 1100, 380)
add_cell("cnapp_header", "🛡️ 클라우드 네이티브 보안 플랫폼: CNAPP (Cloud Native Application Protection Platform)", 
         "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=16;fontStyle=1;fontColor=#0F172A;", 
         70, 450, 800, 30)

# 3 Pillars
add_cell("cnapp_cspm", "🛡️ CSPM (클라우드 보안 태세 관리)\nCloud Security Posture Management\n\n• 인프라 설정 오류(Misconfiguration) 실시간 탐지\n• S3 버킷 퍼블릭 오픈, 보안그룹 0.0.0.0/0 감시\n• CIS Benchmark, ISMS 규제 컴플라이언스 감사\n• 대표 도구: AWS Security Hub, Prowler, Wiz", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#F59E0B;strokeWidth=2;fontColor=#92400E;fontSize=11;align=left;spacingLeft=12;", 
         70, 490, 340, 190)

add_cell("cnapp_cwpp", "🔍 CWPP (클라우드 워크로드 보호)\nCloud Workload Protection Platform\n\n• VM, K8s Pod, 서버리스 런타임 위협 보호\n• 컨테이너 런타임 내 악성 프로세스 및 역쉘 탐지\n• eBPF 커널 레벨 시스템 콜 실시간 모니터링\n• 대표 도구: Falco, Prisma Cloud, AWS GuardDuty", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#DBEAFE;strokeColor=#3B82F6;strokeWidth=2;fontColor=#1E40AF;fontSize=11;align=left;spacingLeft=12;", 
         430, 490, 340, 190)

add_cell("cnapp_ciem", "🔑 CIEM (클라우드 인프라 권한 관리)\nCloud Infrastructure Entitlement Management\n\n• 과도하게 부여된 과잉 IAM 권한(Over-privileged) 식별\n• 사용되지 않는 미사용 권한(Unused Role) 자동 회수\n• 최소 권한 원칙(Least Privilege) 지속적 자동화\n• 대표 도구: AWS IAM Access Analyzer, Ermetic", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EDE9FE;strokeColor=#8B5CF6;strokeWidth=2;fontColor=#5B21B6;fontSize=11;align=left;spacingLeft=12;", 
         790, 490, 340, 190)

# Zero Trust Core Bottom Bar
add_cell("zt_bar", "🏛️ [Zero Trust 핵심 원칙] \"Never Trust, Always Verify (아무도 신뢰하지 말고, 매 순간 검증하라)\"\n\n신원(Identity) + 기기 상태(Device Posture) + 접속 맥락(Context)을 매 요청마다 종합 평가하여 동적 최소 권한만 부여", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#1E293B;strokeColor=#0F172A;fontColor=#FFFFFF;fontSize=12;fontStyle=1;align=center;", 
         70, 700, 1060, 95)

xml_cells = "\n".join(cells)

drawio_content = f'''<mxfile host="app.diagrams.net" modified="2026-10-13T14:00:00.000Z" agent="Mozilla/5.0" version="21.0.0" type="device">
  <diagram id="diag_04_devsecops" name="DevSecOps_and_CNAPP">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1200" pageHeight="850" background="#FFFFFF" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{xml_cells}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''

with open(os.path.join(DRAWIO_DIR, "04_devsecops_and_cnapp_architecture.drawio"), "w", encoding="utf-8") as f:
    f.write(drawio_content)

print("Saved 04_devsecops_and_cnapp_architecture.drawio successfully.")
