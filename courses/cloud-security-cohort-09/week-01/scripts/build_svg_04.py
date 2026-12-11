import os

OUTPUT_DIR = "courses/cloud-security-cohort-09/week-01"
IMAGES_DIR = os.path.join(OUTPUT_DIR, "images")

svg_content = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 850" width="100%" height="100%">
  <defs>
    <style>
      @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
      text { font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, system-ui, Roboto, sans-serif; }
      .title { font-size: 26px; font-weight: 800; fill: #0F172A; }
      .subtitle { font-size: 14px; fill: #64748B; font-weight: 500; }
      .section-hdr { font-size: 16px; font-weight: 700; fill: #0F172A; }
      .pipe-step-title { font-size: 13px; font-weight: 700; fill: #1E40AF; }
      .pipe-desc { font-size: 11px; fill: #334155; line-height: 1.45; }
      .cnapp-title { font-size: 14px; font-weight: 700; }
      .cnapp-desc { font-size: 11px; line-height: 1.45; }
      .zt-title { font-size: 15px; font-weight: 700; fill: #38BDF8; }
      .zt-desc { font-size: 12px; fill: #E2E8F0; line-height: 1.5; }
    </style>
    <filter id="shadow" x="-5%" y="-5%" width="110%" height="110%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0F172A" flood-opacity="0.06"/>
    </filter>
    <marker id="arrow-blue" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#2563EB"/>
    </marker>
  </defs>

  <!-- Background -->
  <rect width="1200" height="850" fill="#FFFFFF"/>

  <!-- Top Title -->
  <text x="600" y="45" text-anchor="middle" class="title">04. 모던 보안 패러다임: DevSecOps (Shift Left) &amp; CNAPP 아키텍처</text>
  <text x="600" y="75" text-anchor="middle" class="subtitle">배포 병목 탈피! 개발 전 주기 자동화 보안 내재화와 클라우드 네이티브 보호 플랫폼</text>

  <!-- Section 1: DevSecOps Pipeline -->
  <rect x="50" y="105" width="1100" height="305" rx="14" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="75" y="133" class="section-hdr">🔄 DevSecOps 파이프라인 (Shift Left 전략)</text>

  <!-- Legacy Warning Bar -->
  <rect x="70" y="148" width="1060" height="30" rx="6" fill="#FEE2E2" stroke="#FCA5A5" stroke-width="1"/>
  <text x="600" y="168" text-anchor="middle" font-size="11" font-weight="700" fill="#991B1B">❌ 기존 레거시 모델: 개발(Dev) ➔ 운영(Ops) ➔ 🛑 [보안팀 경찰관 검수: 배포 지연 병목 및 릴리즈 직전 재개발]</text>

  <!-- 5 Pipeline Steps -->
  <!-- Step 1 -->
  <rect x="70" y="190" width="195" height="130" rx="8" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="1.5"/>
  <text x="85" y="212" class="pipe-step-title">1️⃣ Plan &amp; Code</text>
  <text x="85" y="234" class="pipe-desc">• IDE 실시간 시큐어 코딩</text>
  <text x="85" y="254" class="pipe-desc">• Pre-commit Hook 검증</text>
  <text x="85" y="274" class="pipe-desc">• 시크릿 키 유출 차단</text>
  <text x="85" y="294" class="pipe-desc">  (Gitleaks, Trufflehog)</text>

  <line x1="265" y1="255" x2="280" y2="255" stroke="#2563EB" stroke-width="2" marker-end="url(#arrow-blue)"/>

  <!-- Step 2 -->
  <rect x="285" y="190" width="195" height="130" rx="8" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="1.5"/>
  <text x="300" y="212" class="pipe-step-title">2️⃣ Build (CI)</text>
  <text x="300" y="234" class="pipe-desc">• SAST (정적 코드 분석)</text>
  <text x="300" y="254" class="pipe-desc">  (SonarQube, Semgrep)</text>
  <text x="300" y="274" class="pipe-desc">• SCA (오픈소스 의존성)</text>
  <text x="300" y="294" class="pipe-desc">  (Snyk, Dependency-Check)</text>

  <line x1="480" y1="255" x2="495" y2="255" stroke="#2563EB" stroke-width="2" marker-end="url(#arrow-blue)"/>

  <!-- Step 3 -->
  <rect x="500" y="190" width="195" height="130" rx="8" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="1.5"/>
  <text x="515" y="212" class="pipe-step-title">3️⃣ Test &amp; Package</text>
  <text x="515" y="234" class="pipe-desc">• 컨테이너 이미지 스캔</text>
  <text x="515" y="254" class="pipe-desc">  (Trivy, Grype)</text>
  <text x="515" y="274" class="pipe-desc">• DAST (동적 웹 취약점)</text>
  <text x="515" y="294" class="pipe-desc">• SBOM 생성 및 검증</text>

  <line x1="695" y1="255" x2="710" y2="255" stroke="#2563EB" stroke-width="2" marker-end="url(#arrow-blue)"/>

  <!-- Step 4 -->
  <rect x="715" y="190" width="195" height="130" rx="8" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="1.5"/>
  <text x="730" y="212" class="pipe-step-title">4️⃣ Deploy (CD)</text>
  <text x="730" y="234" class="pipe-desc">• IaC 보안 템플릿 검사</text>
  <text x="730" y="254" class="pipe-desc">  (Checkov, tfsec)</text>
  <text x="730" y="274" class="pipe-desc">• 이미지 서명 검증(Cosign)</text>
  <text x="730" y="294" class="pipe-desc">• 자동 배포 승인 게이트</text>

  <line x1="910" y1="255" x2="925" y2="255" stroke="#2563EB" stroke-width="2" marker-end="url(#arrow-blue)"/>

  <!-- Step 5 -->
  <rect x="930" y="190" width="200" height="130" rx="8" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="1.5"/>
  <text x="945" y="212" class="pipe-step-title">5️⃣ Run &amp; Monitor</text>
  <text x="945" y="234" class="pipe-desc">• 런타임 위협 탐지</text>
  <text x="945" y="254" class="pipe-desc">  (Falco, eBPF 추적)</text>
  <text x="945" y="274" class="pipe-desc">• 비정상 API 호출 감시</text>
  <text x="945" y="294" class="pipe-desc">• 자동 격리 및 긴급 알림</text>

  <!-- Shift Left Banner -->
  <rect x="70" y="335" width="1060" height="34" rx="8" fill="#DCFCE7" stroke="#86EFAC" stroke-width="1.5"/>
  <text x="600" y="357" text-anchor="middle" font-size="12" font-weight="700" fill="#166534">⬅️⬅️⬅️ [Shift Left]: 결함 발견 시점을 파이프라인 왼쪽(개발 초기)으로 앞당겨 보안 결함 수정 비용 90% 이상 절감!</text>


  <!-- Section 2: CNAPP -->
  <rect x="50" y="425" width="1100" height="395" rx="14" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="75" y="455" class="section-hdr">🛡️ 클라우드 네이티브 보안 플랫폼: CNAPP (Cloud Native Application Protection Platform)</text>

  <!-- 3 CNAPP Pillars -->
  <!-- CSPM -->
  <rect x="70" y="475" width="340" height="205" rx="10" fill="#FEF3C7" stroke="#F59E0B" stroke-width="1.5"/>
  <rect x="85" y="490" width="310" height="32" rx="6" fill="#D97706"/>
  <text x="240" y="511" text-anchor="middle" class="cnapp-title" fill="#FFFFFF">🛡️ CSPM (클라우드 보안 태세 관리)</text>
  <text x="90" y="540" class="cnapp-desc" font-weight="700" fill="#92400E">Cloud Security Posture Management</text>
  <text x="90" y="562" class="cnapp-desc" fill="#78350F">• 인프라 설정 오류(Misconfiguration) 실시간 탐지</text>
  <text x="90" y="582" class="cnapp-desc" fill="#78350F">• S3 버킷 퍼블릭 오픈, 보안그룹 0.0.0.0/0 상시 감시</text>
  <text x="90" y="602" class="cnapp-desc" fill="#78350F">• CIS Benchmark, ISMS-P 규제 컴플라이언스 감사</text>
  <text x="90" y="622" class="cnapp-desc" fill="#78350F">• 주요 도구: AWS Security Hub, Prowler, Wiz</text>
  <text x="90" y="652" class="cnapp-desc" font-weight="700" fill="#B45309">➔ "클라우드 리소스의 설정 위생 상태를 24시간 자동 진단"</text>

  <!-- CWPP -->
  <rect x="430" y="475" width="340" height="205" rx="10" fill="#DBEAFE" stroke="#3B82F6" stroke-width="1.5"/>
  <rect x="445" y="490" width="310" height="32" rx="6" fill="#2563EB"/>
  <text x="600" y="511" text-anchor="middle" class="cnapp-title" fill="#FFFFFF">🔍 CWPP (클라우드 워크로드 보호)</text>
  <text x="450" y="540" class="cnapp-desc" font-weight="700" fill="#1E40AF">Cloud Workload Protection Platform</text>
  <text x="450" y="562" class="cnapp-desc" fill="#1E3A8A">• VM, K8s Pod, 서버리스 런타임 위협 실시간 방어</text>
  <text x="450" y="582" class="cnapp-desc" fill="#1E3A8A">• 컨테이너 내부 악성 프로세스 및 역쉘(Reverse Shell) 차단</text>
  <text x="450" y="602" class="cnapp-desc" fill="#1E3A8A">• eBPF 커널 시스템 콜 감시로 제로데이 공격 방어</text>
  <text x="450" y="622" class="cnapp-desc" fill="#1E3A8A">• 주요 도구: Falco, Prisma Cloud, AWS GuardDuty</text>
  <text x="450" y="652" class="cnapp-desc" font-weight="700" fill="#1D4ED8">➔ "실행 중인 컨테이너와 서버의 침해 행위를 실시간 격리"</text>

  <!-- CIEM -->
  <rect x="790" y="475" width="340" height="205" rx="10" fill="#EDE9FE" stroke="#8B5CF6" stroke-width="1.5"/>
  <rect x="805" y="490" width="310" height="32" rx="6" fill="#7C3AED"/>
  <text x="960" y="511" text-anchor="middle" class="cnapp-title" fill="#FFFFFF">🔑 CIEM (클라우드 인프라 권한 관리)</text>
  <text x="810" y="540" class="cnapp-desc" font-weight="700" fill="#5B21B6">Cloud Infrastructure Entitlement Management</text>
  <text x="810" y="562" class="cnapp-desc" fill="#4C1D95">• 과도하게 부여된 과잉 IAM 권한(Over-privileged) 식별</text>
  <text x="810" y="582" class="cnapp-desc" fill="#4C1D95">• 90일간 미사용된 Access Key 및 역할 자동 회수</text>
  <text x="810" y="602" class="cnapp-desc" fill="#4C1D95">• 최소 권한 원칙(Least Privilege) 지속적 자동화</text>
  <text x="810" y="622" class="cnapp-desc" fill="#4C1D95">• 주요 도구: AWS IAM Access Analyzer, CyberArk</text>
  <text x="810" y="652" class="cnapp-desc" font-weight="700" fill="#6D28D9">➔ "권한 남용 및 탈취된 키에 의한 피해 반경을 최소화"</text>

  <!-- Zero Trust Bar -->
  <rect x="70" y="695" width="1060" height="105" rx="10" fill="#0F172A"/>
  <text x="600" y="725" text-anchor="middle" class="zt-title">🏛️ [Zero Trust 핵심 원칙] "Never Trust, Always Verify (아무도 신뢰하지 말고, 매 순간 검증하라)"</text>
  <text x="600" y="750" text-anchor="middle" class="zt-desc">• 내부 네트워크라고 해서 결코 안전하다고 가정하지 않습니다.</text>
  <text x="600" y="770" text-anchor="middle" class="zt-desc">• 신원(Identity) + 기기 상태(Device Posture) + 접속 맥락(Context)을 매 트랜잭션마다 평가하여 동적 최소 권한(Least Privilege)만 부여합니다.</text>
</svg>'''

with open(os.path.join(IMAGES_DIR, "04_devsecops_and_cnapp_architecture.svg"), "w", encoding="utf-8") as f:
    f.write(svg_content.strip())

print("Saved 04_devsecops_and_cnapp_architecture.svg successfully.")
