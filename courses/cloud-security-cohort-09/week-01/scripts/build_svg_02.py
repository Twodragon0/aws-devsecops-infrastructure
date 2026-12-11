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
      .csp-header { font-size: 16px; font-weight: 700; fill: #FFFFFF; }
      .cat-title { font-size: 12px; font-weight: 700; }
      .cat-desc { font-size: 11px; fill: #475569; line-height: 1.4; }
      .sum-title { font-size: 16px; font-weight: 700; fill: #0F172A; }
      .sum-step { font-size: 12px; font-weight: 700; }
      .sum-desc { font-size: 11px; fill: #475569; line-height: 1.4; }
    </style>
    <filter id="shadow" x="-5%" y="-5%" width="110%" height="110%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0F172A" flood-opacity="0.06"/>
    </filter>
  </defs>

  <!-- Background -->
  <rect width="1200" height="850" fill="#FFFFFF"/>

  <!-- Top Title -->
  <text x="600" y="45" text-anchor="middle" class="title">02. 주요 멀티 클라우드 3사(CSP) 전격 비교 매트릭스</text>
  <text x="600" y="75" text-anchor="middle" class="subtitle">AWS vs Azure vs Google Cloud 핵심 인프라 &amp; 보안 거버넌스 아키텍처 비교</text>

  <!-- Column 1: AWS -->
  <rect x="50" y="105" width="350" height="535" rx="14" fill="#FFFBEB" stroke="#FDE68A" stroke-width="1.5" filter="url(#shadow)"/>
  <rect x="65" y="120" width="320" height="42" rx="8" fill="#D97706"/>
  <text x="225" y="146" text-anchor="middle" class="csp-header">🟧 AWS (Amazon Web Services)</text>

  <!-- AWS Categories -->
  <rect x="65" y="172" width="320" height="74" rx="8" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1"/>
  <text x="75" y="192" class="cat-title" fill="#B45309">💻 컴퓨팅: Amazon EC2</text>
  <text x="75" y="210" class="cat-desc">• 글로벌 1위의 압도적 시장 점유율 및 성숙도</text>
  <text x="75" y="228" class="cat-desc">• 700+ 다양한 인스턴스 패밀리 (Graviton CPU 등)</text>

  <rect x="65" y="254" width="320" height="74" rx="8" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1"/>
  <text x="75" y="274" class="cat-title" fill="#B45309">🗄️ 스토리지: Amazon S3</text>
  <text x="75" y="292" class="cat-desc">• 오브젝트 스토리지의 사실상 글로벌 표준</text>
  <text x="75" y="310" class="cat-desc">• 99.999999999% 내구성, 수명주기/WORM 잠금</text>

  <rect x="65" y="336" width="320" height="74" rx="8" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1"/>
  <text x="75" y="356" class="cat-title" fill="#B45309">🌐 네트워크: Amazon VPC</text>
  <text x="75" y="374" class="cat-desc">• 리전(Region) 기반 가상 격리 네트워크</text>
  <text x="75" y="392" class="cat-desc">• Transit Gateway(TGW), VPC Peering 메시</text>

  <rect x="65" y="418" width="320" height="74" rx="8" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1"/>
  <text x="75" y="438" class="cat-title" fill="#B45309">🔑 거버넌스: AWS Organizations &amp; IAM</text>
  <text x="75" y="456" class="cat-desc">• SCP (Service Control Policy) 계정 가드레일</text>
  <text x="75" y="474" class="cat-desc">• CloudTrail 전 계정 불변 API 감사 로깅</text>

  <rect x="65" y="500" width="320" height="125" rx="8" fill="#FEF3C7" stroke="#F59E0B" stroke-width="1.5"/>
  <text x="75" y="522" class="cat-title" fill="#92400E">🛡️ 보안 도구: Security Hub &amp; GuardDuty</text>
  <text x="75" y="542" class="cat-desc">• GuardDuty: ML 기반 비정상 행위 및 위협 탐지</text>
  <text x="75" y="560" class="cat-desc">• IAM Access Analyzer: 미사용 과잉 권한 식별</text>
  <text x="75" y="578" class="cat-desc">• AWS WAF &amp; Shield: 레이어 7 및 DDoS 방어</text>


  <!-- Column 2: Azure -->
  <rect x="425" y="105" width="350" height="535" rx="14" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="1.5" filter="url(#shadow)"/>
  <rect x="440" y="120" width="320" height="42" rx="8" fill="#2563EB"/>
  <text x="600" y="146" text-anchor="middle" class="csp-header">🟦 Microsoft Azure</text>

  <!-- Azure Categories -->
  <rect x="440" y="172" width="320" height="74" rx="8" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1"/>
  <text x="450" y="192" class="cat-title" fill="#1D4ED8">💻 컴퓨팅: Virtual Machines</text>
  <text x="450" y="210" class="cat-desc">• Windows / Microsoft 엔터프라이즈 환경 최적</text>
  <text x="450" y="228" class="cat-desc">• Azure Hybrid Benefit으로 라이선스 대폭 절감</text>

  <rect x="440" y="254" width="320" height="74" rx="8" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1"/>
  <text x="450" y="274" class="cat-title" fill="#1D4ED8">🗄️ 스토리지: Azure Blob Storage</text>
  <text x="450" y="292" class="cat-desc">• 핫, 쿨, 콜드, 아카이브 4단계 계층화</text>
  <text x="450" y="310" class="cat-desc">• ADLS Gen2 통합 (빅데이터 분석 생태계 연동)</text>

  <rect x="440" y="336" width="320" height="74" rx="8" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1"/>
  <text x="450" y="356" class="cat-title" fill="#1D4ED8">🌐 네트워크: Azure VNet</text>
  <text x="450" y="374" class="cat-desc">• 글로벌 VNet 피어링 (마이크로소프트 글로벌 백본)</text>
  <text x="450" y="392" class="cat-desc">• Network Security Group (NSG) 기반 트래픽 제어</text>

  <rect x="440" y="418" width="320" height="74" rx="8" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1"/>
  <text x="450" y="438" class="cat-title" fill="#1D4ED8">🔑 거버넌스: Microsoft Entra ID</text>
  <text x="450" y="456" class="cat-desc">• 온프레미스 Active Directory(AD) 연동 원조</text>
  <text x="450" y="474" class="cat-desc">• 조건부 액세스(Conditional Access) 세밀한 정책</text>

  <rect x="440" y="500" width="320" height="125" rx="8" fill="#DBEAFE" stroke="#3B82F6" stroke-width="1.5"/>
  <text x="450" y="522" class="cat-title" fill="#1E40AF">🛡️ 보안 도구: Defender for Cloud</text>
  <text x="450" y="542" class="cat-desc">• 하이브리드 &amp; 멀티클라우드 기본 지원 CSPM</text>
  <text x="450" y="560" class="cat-desc">• Microsoft Sentinel (클라우드 네이티브 SIEM/SOAR)</text>
  <text x="450" y="578" class="cat-desc">• 강력한 글로벌 위협 인텔리전스 피드 연계</text>


  <!-- Column 3: GCP -->
  <rect x="800" y="105" width="350" height="535" rx="14" fill="#F0FDF4" stroke="#A7F3D0" stroke-width="1.5" filter="url(#shadow)"/>
  <rect x="815" y="120" width="320" height="42" rx="8" fill="#059669"/>
  <text x="975" y="146" text-anchor="middle" class="csp-header">🟩 Google Cloud (GCP)</text>

  <!-- GCP Categories -->
  <rect x="815" y="172" width="320" height="74" rx="8" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1"/>
  <text x="825" y="192" class="cat-title" fill="#047857">💻 컴퓨팅: Compute Engine (GCE)</text>
  <text x="825" y="210" class="cat-desc">• 업계에서 가장 빠른 VM 부팅 속도 (초 단위)</text>
  <text x="825" y="228" class="cat-desc">• vCPU와 메모리를 자유롭게 구성하는 커스텀 스펙</text>

  <rect x="815" y="254" width="320" height="74" rx="8" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1"/>
  <text x="825" y="274" class="cat-title" fill="#047857">🗄️ 스토리지: Cloud Storage (GCS)</text>
  <text x="825" y="292" class="cat-desc">• 단일 글로벌 네임스페이스 및 API 구조</text>
  <text x="825" y="310" class="cat-desc">• BigQuery 등 구글 AI/빅데이터 생태계 초고속 연계</text>

  <rect x="815" y="336" width="320" height="74" rx="8" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1"/>
  <text x="825" y="356" class="cat-title" fill="#047857">🌐 네트워크: Google Global VPC</text>
  <text x="825" y="374" class="cat-desc">• [핵심 차별점] 전 세계 리전이 단일 VPC로 결합!</text>
  <text x="825" y="392" class="cat-desc">• 구글 해저 케이블 전용망 기반 초고속 글로벌 전송</text>

  <rect x="815" y="418" width="320" height="74" rx="8" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1"/>
  <text x="825" y="438" class="cat-title" fill="#047857">🔑 거버넌스: Cloud IAM</text>
  <text x="825" y="456" class="cat-desc">• 직관적 리소스 계층 (Org ➔ Folder ➔ Project)</text>
  <text x="825" y="474" class="cat-desc">• 강력한 역할 상속 구조 및 Cloud Audit Logs</text>

  <rect x="815" y="500" width="320" height="125" rx="8" fill="#D1FAE5" stroke="#10B981" stroke-width="1.5"/>
  <text x="825" y="522" class="cat-title" fill="#065F46">🛡️ 보안 도구: Security Command Center</text>
  <text x="825" y="542" class="cat-desc">• SCC: 설정 오류 및 컨테이너 취약점 중앙 감시</text>
  <text x="825" y="560" class="cat-desc">• Cloud Armor: 엔터프라이즈 DDoS 및 WAF 방어</text>
  <text x="825" y="578" class="cat-desc">• Event Threat Detection: 이상 징후 실시간 추적</text>


  <!-- Bottom Summary Box -->
  <rect x="50" y="660" width="1100" height="160" rx="14" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="75" y="690" class="sum-title">🎯 멀티 클라우드 보안 아키텍처 수립의 3대 핵심 거버넌스 수칙</text>

  <rect x="70" y="705" width="340" height="98" rx="8" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1"/>
  <text x="85" y="728" class="sum-step" fill="#1D4ED8">1️⃣ 통합 Identity Federation (SSO)</text>
  <text x="85" y="748" class="sum-desc">CSP마다 로컬 사용자를 파편화하지 않고,</text>
  <text x="85" y="766" class="sum-desc">Okta/Entra ID 등 중앙 IdP에서 OIDC/SAML로</text>
  <text x="85" y="784" class="sum-desc">임시 자격증명(IAM Role)을 안전하게 위임 발급</text>

  <rect x="430" y="705" width="340" height="98" rx="8" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1"/>
  <text x="445" y="728" class="sum-step" fill="#059669">2️⃣ IaC (Terraform) 보안 가드레일</text>
  <text x="445" y="748" class="sum-desc">VPC, VNet, 서브넷 및 방화벽 정책을</text>
  <text x="445" y="766" class="sum-desc">콘솔 수동 클릭 대신 코드로 정의하고,</text>
  <text x="445" y="784" class="sum-desc">Tfsec/Checkov로 배포 전 보안 검사를 자동 통일</text>

  <rect x="790" y="705" width="340" height="98" rx="8" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1"/>
  <text x="805" y="728" class="sum-step" fill="#D97706">3️⃣ 통합 CSPM 가시성 확보</text>
  <text x="805" y="748" class="sum-desc">Prowler, Wiz, Prisma Cloud 등 단일 도구로</text>
  <text x="805" y="766" class="sum-desc">멀티 클라우드의 리소스 미설정 오류와</text>
  <text x="805" y="784" class="sum-desc">컴플라이언스 준수율을 원스크린 통합 관제</text>
</svg>'''

with open(os.path.join(IMAGES_DIR, "02_csp_comparison_matrix.svg"), "w", encoding="utf-8") as f:
    f.write(svg_content.strip())

print("Saved 02_csp_comparison_matrix.svg successfully.")
