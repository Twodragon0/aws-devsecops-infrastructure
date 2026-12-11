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
add_cell("title", "인체 면역 비유 (Human Analogy) & 기업 규모별 보안 전략", 
         "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=24;fontStyle=1;fontColor=#0F172A;", 
         50, 30, 1100, 40)
add_cell("subtitle", "보안은 성장을 가로막는 브레이크가 아니라, 조직의 장기 생존을 위한 면역 체계입니다", 
         "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=14;fontColor=#64748B;", 
         50, 70, 1100, 25)

# Top: Human Body Analogy 4 Cards
add_cell("box_analogy", "", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#E2E8F0;strokeWidth=2;arcSize=4;", 
         50, 110, 1100, 220)
add_cell("an_header", "🧬 인체 면역 시스템(Human Analogy)으로 이해하는 클라우드 보안의 본질", 
         "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=16;fontStyle=1;fontColor=#1E293B;", 
         70, 120, 800, 30)

add_cell("an_1", "👤 사람 (인체)\n↕\n🏢 시스템 & 조직\n\n성장 단계에 있지만 아직 기초 체력과 면역력이 완성되지 않은 유기체", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#3B82F6;strokeWidth=1.5;fontColor=#1E3A8A;fontSize=11;align=center;", 
         70, 160, 245, 150)
add_cell("an_2", "🩸 혈액 (피)\n↕\n💾 데이터 & 핵심 자산\n\n조직 전체를 순환하는 생명줄!\n유출 사고 발생 시 과다출혈로\n조직 전체가 치명상에 이름", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEE2E2;strokeColor=#EF4444;strokeWidth=1.5;fontColor=#991B1B;fontSize=11;align=center;", 
         340, 160, 245, 150)
add_cell("an_3", "🦠 바이러스 & 세균\n↕\n⚠️ 보안 위협 & 해킹\n\n외부 침입 악성코드뿐 아니라,\n내부 직원의 사소한 실수도\n순식간에 감염되어 확산", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#F59E0B;strokeWidth=1.5;fontColor=#92400E;fontSize=11;align=center;", 
         610, 160, 245, 150)
add_cell("an_4", "🧼 소독 & 예방접종\n↕\n🛡️ 보안 통제 & 점검\n\n• 데이터 암호화 = 멸균/소독\n• 침입 탐지/차단 = 백신 접종\n• 정기 모의해킹 = 건강검진", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#DCFCE7;strokeColor=#10B981;strokeWidth=1.5;fontColor=#065F46;fontSize=11;align=center;", 
         880, 160, 245, 150)


# Bottom: Scale Roadmap (SMB -> Enterprise & FinOps)
add_cell("box_scale", "", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#CBD5E1;strokeWidth=2;arcSize=4;", 
         50, 350, 1100, 470)
add_cell("sc_header", "🏢 기업 규모별 맞춤형 보안 로드맵 & FinOps 관점의 비용 최적화", 
         "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=16;fontStyle=1;fontColor=#0F172A;", 
         70, 365, 800, 30)

# Stage 1: SMB
add_cell("st_1", "1️⃣ 초기 스타트업 (SMB / Seed~Series A)\n\n📌 전략: 기민하고 비용 효율적인 네이티브 방어선\n• 고가 엔터프라이즈 솔루션 대신 클라우드 기본 기능 활용\n• Security Group (최소 인바운드 허용, SSH 22 인터넷 차단)\n• 루트 계정 봉인 및 IAM 사용자 전원 MFA 강제\n• 오픈소스 보안 도구 활용: Prowler (CSPM 감사), Trivy (취약점)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#94A3B8;strokeWidth=1.5;fontColor=#1E293B;fontSize=11;align=left;spacingLeft=12;", 
         70, 405, 335, 230)

# Stage 2: Growth
add_cell("st_2", "2️⃣ 성장기 스케일업 (Growth / Series B~C)\n\n📌 전략: 파이프라인 자동화 & 최소 권한 원칙 확립\n• 개발 속도를 해치지 않는 DevSecOps Shift-Left 내재화\n• CI/CD 파이프라인 내 코드(SAST)/의존성(SCA) 검사 자동 게이트\n• 장기 자격증명(Access Key) 제거 및 IAM Role 위임 전환\n• 중앙 집중식 로깅 체계 (CloudWatch / S3 로그 감사) 구축", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#3B82F6;strokeWidth=1.5;fontColor=#1E3A8A;fontSize=11;align=left;spacingLeft=12;", 
         430, 405, 335, 230)

# Stage 3: Enterprise
add_cell("st_3", "3️⃣ 대기업 / 유니콘 (Enterprise)\n\n📌 전략: 중앙 집중식 멀티 계정 거버넌스 & 컴플라이언스\n• AWS Organizations 기반 OU(조직 단위) 및 SCP 가드레일\n• 통합 사내 IdP (Okta, Microsoft Entra ID) 기반 SSO\n• 전사 멀티 계정 분리: Security / Log Archive / Prod / Stg\n• ISMS-P, ISO 27001, SOC2 글로벌 보안 인증 획득", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#F0FDF4;strokeColor=#10B981;strokeWidth=1.5;fontColor=#065F46;fontSize=11;align=left;spacingLeft=12;", 
         790, 405, 335, 230)

# Horizontal FinOps Bar
add_cell("finops_bar", "⚖️ [FinOps 관점의 보안] 보안성과 비용 효율성의 황금 밸런스 달성\n\n• 무분별하게 켜둔 고비용 가상 보안 어플라이언스(방화벽 VM) 지양 ➔ 클라우드 관리형 WAF / Security Group으로 대체\n• 미사용 로드밸런서(ALB/NLB), 미할당 탄력적 IP(EIP), 방치된 EBS 볼륨 스냅샷 실시간 정리\n• 과도하게 모든 로그를 무기한 적재하는 비용 낭비 방지 ➔ CloudWatch 로그 보존 주기(Retention) 30일 설정 및 S3 Glacier 티어링", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#F59E0B;strokeWidth=2;fontColor=#92400E;fontSize=11;align=left;spacingLeft=15;", 
         70, 655, 1055, 145)

xml_cells = "\n".join(cells)

drawio_content = f'''<mxfile host="app.diagrams.net" modified="2026-10-13T14:00:00.000Z" agent="Mozilla/5.0" version="21.0.0" type="device">
  <diagram id="diag_03_immunity" name="Security_Immunity_and_Scale">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1200" pageHeight="850" background="#FFFFFF" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{xml_cells}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''

with open(os.path.join(DRAWIO_DIR, "03_security_immunity_and_scale.drawio"), "w", encoding="utf-8") as f:
    f.write(drawio_content)

print("Saved 03_security_immunity_and_scale.drawio successfully.")
