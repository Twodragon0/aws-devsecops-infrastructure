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
add_cell("title", "보안 담당자를 위한 긴급 보안 취약점 대응 5단계 표준 프로세스", 
         "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=22;fontStyle=1;fontColor=#0F172A;", 
         50, 25, 1100, 35)
add_cell("subtitle", "KISA 보호나라 긴급 취약점(네트워크 장비 RCE, 엔드포인트 S/W 등) 발령 시 엔터프라이즈 조치 절차", 
         "text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;fontSize=13;fontColor=#64748B;", 
         50, 60, 1100, 25)

# 5 Steps Cards
add_cell("s1", "1단계: 위협 인지 및 수집\n\n• KISA 보호나라 보안공지 확인\n• CVE 식별자 및 CVSS 점수 분석\n• 공격 벡터 (PoC 공개 여부 확인)", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#3B82F6;strokeWidth=1.5;fontColor=#1E40AF;fontSize=11;align=left;spacingLeft=10;", 
         50, 105, 205, 140)

add_cell("s2", "2단계: 인프라 자산 식별\n\n• 조직 내 취약 버전 장비 전수 조사\n• 외부 인터넷 노출 여부 점검 (Shodan)\n• 영향받는 호스트 및 인스턴스 리스트업", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#3B82F6;strokeWidth=1.5;fontColor=#1E40AF;fontSize=11;align=left;spacingLeft=10;", 
         275, 105, 205, 140)

add_cell("s3", "3단계: 긴급 임시 완화 조치\n\n• 관리자 콘솔 사설망/VPN 제한\n• WAF 룰셋 긴급 차단 룰 적용\n• 불필요한 공인 IP 바인딩 해제", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#F59E0B;strokeWidth=1.5;fontColor=#92400E;fontSize=11;align=left;spacingLeft=10;", 
         500, 105, 205, 140)

add_cell("s4", "4단계: 패치 검증 및 배포\n\n• 스테이징 환경에서 호환성 테스트\n• 백업 및 롤백 플랜 사전 수립\n• 승인된 정기/긴급 점검시간 펌웨어 업데이트", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#DCFCE7;strokeColor=#16A34A;strokeWidth=1.5;fontColor=#14532D;fontSize=11;align=left;spacingLeft=10;", 
         725, 105, 205, 140)

add_cell("s5", "5단계: 사후 점검 및 재발 방지\n\n• 패치 적용 버전 재검증 및 스캔\n• 침해 흔적(IoC) 로그 역추적\n• 자산 관리 DB 및 보안 정책 갱신", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#94A3B8;strokeWidth=1.5;fontColor=#334155;fontSize=11;align=left;spacingLeft=10;", 
         945, 105, 205, 140)

add_edge("es1", "s1", "s2", "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#3B82F6;strokeWidth=2;endArrow=classic;endFill=1;")
add_edge("es2", "s2", "s3", "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#3B82F6;strokeWidth=2;endArrow=classic;endFill=1;")
add_edge("es3", "s3", "s4", "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#F59E0B;strokeWidth=2;endArrow=classic;endFill=1;")
add_edge("es4", "s4", "s5", "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#16A34A;strokeWidth=2;endArrow=classic;endFill=1;")

# Bottom Case Note
add_cell("box_case", "🚨 최근 핵심 주의 사례: 1) 네트워크 장비(Fortinet 등) 관리자 콘솔 원격코드실행(RCE) 취약점 ➔ 펌웨어 최신화 및 접근 IP 화이트리스트 필수\n2) PC 보안 모듈(AnySign 등) 구버전 취약점 ➔ 사내 엔드포인트 PC 전수 점검 및 미사용 잔존 모듈 즉시 삭제", 
         "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEE2E2;strokeColor=#EF4444;strokeWidth=1.5;fontColor=#991B1B;fontSize=11;align=left;spacingLeft=12;", 
         50, 270, 1100, 65)

xml_cells = "\n".join(cells)

drawio_content = f'''<mxfile host="app.diagrams.net" modified="2026-10-13T14:00:00.000Z" agent="Mozilla/5.0" version="21.0.0" type="device">
  <diagram id="diag_06_patch" name="Security_Patch_Response_Flow">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1200" pageHeight="400" background="#FFFFFF" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{xml_cells}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''

with open(os.path.join(DRAWIO_DIR, "06_security_patch_response_flow.drawio"), "w", encoding="utf-8") as f:
    f.write(drawio_content)

print("Saved 06_security_patch_response_flow.drawio successfully.")
