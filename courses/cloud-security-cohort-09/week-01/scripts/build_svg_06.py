import os

OUTPUT_DIR = "courses/cloud-security-cohort-09/week-01"
IMAGES_DIR = os.path.join(OUTPUT_DIR, "images")

svg_content = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 420" width="100%" height="100%">
  <defs>
    <style>
      @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
      text { font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, system-ui, Roboto, sans-serif; }
      .title { font-size: 24px; font-weight: 800; fill: #0F172A; }
      .subtitle { font-size: 13px; fill: #64748B; font-weight: 500; }
      .step-hdr { font-size: 13px; font-weight: 700; fill: #1E40AF; }
      .step-desc { font-size: 11px; fill: #334155; line-height: 1.45; }
      .case-title { font-size: 12px; font-weight: 700; fill: #991B1B; }
      .case-desc { font-size: 11px; fill: #7F1D1D; line-height: 1.45; }
    </style>
    <filter id="shadow" x="-5%" y="-5%" width="110%" height="110%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0F172A" flood-opacity="0.06"/>
    </filter>
    <marker id="arrow-blue" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#2563EB"/>
    </marker>
  </defs>

  <!-- Background -->
  <rect width="1200" height="420" fill="#FFFFFF"/>

  <!-- Top Title -->
  <text x="600" y="40" text-anchor="middle" class="title">06. 보안 담당자를 위한 긴급 보안 취약점 대응 5단계 표준 프로세스</text>
  <text x="600" y="66" text-anchor="middle" class="subtitle">KISA 보호나라 긴급 취약점 경보 발령 시 조직의 체계적인 자산 식별 및 패치 롤아웃 절차</text>

  <!-- 5 Steps -->
  <!-- Step 1 -->
  <rect x="50" y="95" width="205" height="180" rx="10" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="1.5" filter="url(#shadow)"/>
  <rect x="65" y="110" width="175" height="30" rx="6" fill="#2563EB"/>
  <text x="152" y="130" text-anchor="middle" font-size="12" font-weight="700" fill="#FFFFFF">1단계: 위협 인지</text>
  <text x="65" y="160" class="step-desc" font-weight="700">• KISA 보안공지 확인</text>
  <text x="65" y="180" class="step-desc">• CVE 번호 및 CVSS 점수</text>
  <text x="65" y="200" class="step-desc">• 악용 PoC 코드 공개 여부</text>
  <text x="65" y="220" class="step-desc">• 원격 코드 실행(RCE) 등</text>
  <text x="65" y="240" class="step-desc">  공격 벡터 위험도 분석</text>

  <line x1="255" y1="185" x2="270" y2="185" stroke="#2563EB" stroke-width="2" marker-end="url(#arrow-blue)"/>

  <!-- Step 2 -->
  <rect x="275" y="95" width="205" height="180" rx="10" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="1.5" filter="url(#shadow)"/>
  <rect x="290" y="110" width="175" height="30" rx="6" fill="#2563EB"/>
  <text x="377" y="130" text-anchor="middle" font-size="12" font-weight="700" fill="#FFFFFF">2단계: 자산 식별</text>
  <text x="290" y="160" class="step-desc" font-weight="700">• 사내 영향 자산 전수 조사</text>
  <text x="290" y="180" class="step-desc">• 취약 펌웨어/버전 확인</text>
  <text x="290" y="200" class="step-desc">• 외부 인터넷 노출 여부</text>
  <text x="290" y="220" class="step-desc">• 엔드포인트 PC 설치 현황</text>
  <text x="290" y="240" class="step-desc">  (EDR / 자산관리 솔루션)</text>

  <line x1="480" y1="185" x2="495" y2="185" stroke="#2563EB" stroke-width="2" marker-end="url(#arrow-blue)"/>

  <!-- Step 3 -->
  <rect x="500" y="95" width="205" height="180" rx="10" fill="#FEF3C7" stroke="#FDE68A" stroke-width="1.5" filter="url(#shadow)"/>
  <rect x="515" y="110" width="175" height="30" rx="6" fill="#D97706"/>
  <text x="602" y="130" text-anchor="middle" font-size="12" font-weight="700" fill="#FFFFFF">3단계: 긴급 임시 완화</text>
  <text x="515" y="160" class="step-desc" font-weight="700" fill="#92400E">• 관리자 콘솔 접근 통제</text>
  <text x="515" y="180" class="step-desc" fill="#78350F">• 외부 공인 IP 바인딩 해제</text>
  <text x="515" y="200" class="step-desc" fill="#78350F">• 사내 VPN/사설망만 허용</text>
  <text x="515" y="220" class="step-desc" fill="#78350F">• WAF 취약점 시그니처</text>
  <text x="515" y="240" class="step-desc" fill="#78350F">  긴급 차단 룰셋 적용</text>

  <line x1="705" y1="185" x2="720" y2="185" stroke="#2563EB" stroke-width="2" marker-end="url(#arrow-blue)"/>

  <!-- Step 4 -->
  <rect x="725" y="95" width="205" height="180" rx="10" fill="#DCFCE7" stroke="#BBF7D0" stroke-width="1.5" filter="url(#shadow)"/>
  <rect x="740" y="110" width="175" height="30" rx="6" fill="#16A34A"/>
  <text x="827" y="130" text-anchor="middle" font-size="12" font-weight="700" fill="#FFFFFF">4단계: 패치 검증·배포</text>
  <text x="740" y="160" class="step-desc" font-weight="700" fill="#166534">• 스테이징 환경 사전 검증</text>
  <text x="740" y="180" class="step-desc" fill="#14532D">• 서비스 호환성/무중단 테스트</text>
  <text x="740" y="200" class="step-desc" fill="#14532D">• 백업 및 롤백 플랜 수립</text>
  <text x="740" y="220" class="step-desc" fill="#14532D">• 제조사 공식 최신 펌웨어</text>
  <text x="740" y="240" class="step-desc" fill="#14532D">  및 정식 보안 패치 배포</text>

  <line x1="930" y1="185" x2="945" y2="185" stroke="#2563EB" stroke-width="2" marker-end="url(#arrow-blue)"/>

  <!-- Step 5 -->
  <rect x="950" y="95" width="200" height="180" rx="10" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5" filter="url(#shadow)"/>
  <rect x="965" y="110" width="170" height="30" rx="6" fill="#475569"/>
  <text x="1050" y="130" text-anchor="middle" font-size="12" font-weight="700" fill="#FFFFFF">5단계: 사후 점검</text>
  <text x="965" y="160" class="step-desc" font-weight="700">• 패치 적용 버전 재스캔</text>
  <text x="965" y="180" class="step-desc">• 침해 흔적(IoC) 로그 역추적</text>
  <text x="965" y="200" class="step-desc">• 비인가 백도어 잔존 점검</text>
  <text x="965" y="220" class="step-desc">• 재발 방지 정책 수립 및</text>
  <text x="965" y="240" class="step-desc">  자산 대장 최신화 완료</text>

  <!-- Bottom Critical Case -->
  <rect x="50" y="300" width="1100" height="95" rx="10" fill="#FEE2E2" stroke="#F87171" stroke-width="1.5"/>
  <text x="70" y="325" class="case-title">🚨 현업 보안 담당자 즉시 조치 체크리스트</text>
  <text x="70" y="347" class="case-desc">1. <tspan font-weight="700">네트워크 및 보안 장비(Fortinet 등) 관리 콘솔 원격코드실행(RCE) 취약점:</tspan> 외부 인터넷에 노출된 장비의 펌웨어 최신화 및 관리자 콘솔 접근 IP 화이트리스트 제한 필수</text>
  <text x="70" y="369" class="case-desc">2. <tspan font-weight="700">PC 보안 인증 S/W(AnySign 등) 구버전 취약점 클리닝:</tspan> 사내 임직원 PC 내 구버전 잔존 모듈 전수 점검 및 최신 버전 업데이트 또는 불필요 모듈 삭제 권고</text>
</svg>'''

with open(os.path.join(IMAGES_DIR, "06_security_patch_response_flow.svg"), "w", encoding="utf-8") as f:
    f.write(svg_content.strip())

print("Saved 06_security_patch_response_flow.svg successfully.")
