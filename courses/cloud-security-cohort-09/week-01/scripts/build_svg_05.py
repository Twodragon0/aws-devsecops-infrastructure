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
      .vpc-hdr { font-size: 15px; font-weight: 700; fill: #0369A1; }
      .sub-hdr { font-size: 13px; font-weight: 700; }
      .node-title { font-size: 12px; font-weight: 700; }
      .node-desc { font-size: 11px; line-height: 1.45; }
      .comp-hdr { font-size: 16px; font-weight: 700; fill: #0F172A; }
      .comp-box-title { font-size: 13px; font-weight: 700; }
      .comp-desc { font-size: 11px; line-height: 1.45; }
    </style>
    <filter id="shadow" x="-5%" y="-5%" width="110%" height="110%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0F172A" flood-opacity="0.06"/>
    </filter>
    <marker id="arrow-blue" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#2563EB"/>
    </marker>
    <marker id="arrow-green" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#16A34A"/>
    </marker>
  </defs>

  <!-- Background -->
  <rect width="1200" height="850" fill="#FFFFFF"/>

  <!-- Top Title -->
  <text x="600" y="45" text-anchor="middle" class="title">05. 실습을 위한 AWS 안전한 VPC 인프라 &amp; SSM Session Manager 아키텍처</text>
  <text x="600" y="75" text-anchor="middle" class="subtitle">SSH 인바운드 포트 없는 관리 접속 아키텍처 &amp; 네트워크 보안 기초</text>

  <!-- Section 1: VPC Architecture -->
  <rect x="50" y="105" width="1100" height="420" rx="14" fill="#F8FAFC" stroke="#0284C7" stroke-width="2" filter="url(#shadow)"/>
  <text x="75" y="133" class="vpc-hdr">☁️ AWS Region (ap-northeast-2 서울) | VPC (CIDR: 10.0.0.0/16)</text>

  <!-- IGW -->
  <rect x="75" y="148" width="220" height="38" rx="8" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.5"/>
  <text x="185" y="172" text-anchor="middle" class="node-title" fill="#0369A1">🌐 Internet Gateway (IGW)</text>

  <!-- Public Subnet -->
  <rect x="75" y="195" width="460" height="215" rx="10" fill="#EFF6FF" stroke="#3B82F6" stroke-width="1.5"/>
  <text x="95" y="220" class="sub-hdr" fill="#1E40AF">🛡️ Public Subnet (10.0.1.0/24) | Routing Table ➔ IGW (0.0.0.0/0)</text>

  <rect x="95" y="235" width="200" height="95" rx="8" fill="#DBEAFE" stroke="#2563EB" stroke-width="1"/>
  <text x="105" y="258" class="node-title" fill="#1E3A8A">⚖️ Application Load Balancer</text>
  <text x="105" y="278" class="node-desc" fill="#1E40AF">• 공인 IP 노출 지점</text>
  <text x="105" y="296" class="node-desc" fill="#1E40AF">• HTTPS(443) 암호화 트래픽</text>
  <text x="105" y="314" class="node-desc" fill="#1E40AF">• AWS WAF 웹 방화벽 연동</text>

  <rect x="315" y="235" width="200" height="95" rx="8" fill="#DBEAFE" stroke="#2563EB" stroke-width="1"/>
  <text x="325" y="258" class="node-title" fill="#1E3A8A">🔁 NAT Gateway</text>
  <text x="325" y="278" class="node-desc" fill="#1E40AF">• 고정 탄력적 IP (EIP) 할당</text>
  <text x="325" y="296" class="node-desc" fill="#1E40AF">• Private 서브넷 리소스의</text>
  <text x="325" y="314" class="node-desc" fill="#1E40AF">  프라이빗 서브넷의 외부 통신 경로</text>

  <rect x="95" y="345" width="420" height="48" rx="6" fill="#FFFFFF" stroke="#93C5FD" stroke-width="1"/>
  <text x="305" y="366" text-anchor="middle" font-size="11" font-weight="700" fill="#1D4ED8">💡 Public Subnet 보안 수칙</text>
  <text x="305" y="382" text-anchor="middle" font-size="10" fill="#475569">권장 예시: ALB·NAT는 Public, 백엔드 EC2는 Private에 배치</text>


  <!-- Private Subnet -->
  <rect x="560" y="195" width="570" height="215" rx="10" fill="#F0FDF4" stroke="#16A34A" stroke-width="1.5"/>
  <text x="580" y="220" class="sub-hdr" fill="#166534">🔒 Private Subnet (10.0.10.0/24) | 인터넷 직접 유입 경로 없음</text>

  <rect x="580" y="235" width="340" height="115" rx="8" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.5"/>
  <text x="595" y="258" class="node-title" fill="#14532D">🖥️ EC2 App Workload Instance</text>
  <text x="595" y="278" class="node-desc" fill="#166534">• <tspan font-weight="700">Private IP만 부여</tspan> (공인 IP 자체가 없음!)</text>
  <text x="595" y="296" class="node-desc" fill="#166534">• <tspan font-weight="700">보안그룹(SG):</tspan> 관리용 SSH 인바운드 불필요</text>
  <text x="595" y="314" class="node-desc" fill="#166534">• <tspan font-weight="700">아웃바운드:</tspan> HTTPS(443)만 허용 (SSM 통신용)</text>
  <text x="595" y="334" class="node-desc" fill="#15803D" font-weight="700">➔ SSM Agent가 백그라운드에서 AWS SSM과 안전하게 통신</text>

  <rect x="935" y="235" width="180" height="158" rx="8" fill="#FEF3C7" stroke="#F59E0B" stroke-width="1.5"/>
  <text x="945" y="258" class="node-title" fill="#92400E">🔌 AWS PrivateLink</text>
  <text x="945" y="276" font-size="11" font-weight="700" fill="#B45309">VPC Interface Endpoints</text>
  <text x="945" y="298" class="node-desc" fill="#78350F">• ssm</text>
  <text x="945" y="316" class="node-desc" fill="#78350F">• ssmmessages</text>
  <text x="945" y="334" class="node-desc" fill="#78350F">• ec2messages</text>
  <text x="945" y="358" font-size="10" font-weight="700" fill="#92400E">인터넷을 거치지 않고</text>
  <text x="945" y="374" font-size="10" font-weight="700" fill="#92400E">AWS 백본망 사설 연결!</text>

  <rect x="580" y="360" width="340" height="33" rx="6" fill="#FFFFFF" stroke="#86EFAC" stroke-width="1"/>
  <text x="750" y="381" text-anchor="middle" font-size="11" font-weight="700" fill="#15803D">✨ 결과: 관리용 SSH 인바운드 경로 축소</text>


  <!-- Section 2: SSH vs SSM Comparison -->
  <rect x="50" y="540" width="1100" height="280" rx="14" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="75" y="568" class="comp-hdr">⚔️ EC2 서버 접속 보안 패러다임 비교: 전통적 SSH 22 vs AWS SSM Session Manager</text>

  <!-- Left: Bad Practice SSH -->
  <rect x="70" y="585" width="510" height="215" rx="10" fill="#FEE2E2" stroke="#EF4444" stroke-width="1.5"/>
  <text x="85" y="612" class="comp-box-title" fill="#991B1B">❌ [안티 패턴] 전통적인 SSH (Port 22) 개방 방식</text>
  <text x="85" y="634" class="comp-desc" font-weight="700" fill="#7F1D1D">[엔지니어 PC] ──▶ [인터넷] ──▶ [EC2 Public IP (Port 22 SSH 오픈)]</text>
  
  <text x="85" y="662" class="comp-desc" fill="#7F1D1D">• <tspan font-weight="700">무차별 대입 공격(Brute Force) 위험:</tspan> 전 세계 봇넷의 상시 침투 공격 타깃</text>
  <text x="85" y="684" class="comp-desc" fill="#7F1D1D">• <tspan font-weight="700">Bastion Host 운영 부담:</tspan> 점프서버 패치, 보안 감시 등 고비용 발생</text>
  <text x="85" y="706" class="comp-desc" fill="#7F1D1D">• <tspan font-weight="700">SSH Key 탈취/유실 악몽:</tspan> .pem 키 파일 공유 및 퇴사자 발생 시 키 회수 곤란</text>
  <text x="85" y="728" class="comp-desc" fill="#7F1D1D">• <tspan font-weight="700">감사 설정:</tspan> 명령 기록은 별도 구성 필요</text>
  <text x="85" y="756" class="comp-desc" font-weight="700" fill="#991B1B">👉 인터넷 공개 SSH는 접근 범위를 재검토하세요.</text>

  <!-- Right: Best Practice SSM -->
  <rect x="620" y="585" width="510" height="215" rx="10" fill="#DCFCE7" stroke="#16A34A" stroke-width="2"/>
  <text x="635" y="612" class="comp-box-title" fill="#14532D">✅ [모범 사례] AWS Systems Manager (SSM) Session Manager</text>
  <text x="635" y="634" class="comp-desc" font-weight="700" fill="#14532D">[사용자] ──▶ [IAM 인증] ──▶ [SSM] ◀── HTTPS 443 ── [EC2 Agent]</text>
  
  <text x="635" y="662" class="comp-desc" fill="#14532D">• <tspan font-weight="700">SSH 인바운드 불필요:</tspan> SSM Agent의 HTTPS 아웃바운드 필요</text>
  <text x="635" y="684" class="comp-desc" fill="#14532D">• <tspan font-weight="700">SSH 키 관리 감소:</tspan> 사용자 권한과 인스턴스 역할 분리</text>
  <text x="635" y="706" class="comp-desc" fill="#14532D">• <tspan font-weight="700">강력한 브라우저 &amp; CLI 지원:</tspan> AWS 콘솔 원클릭 접속 및 aws ssm 터널링 지원</text>
  <text x="635" y="728" class="comp-desc" fill="#14532D">• <tspan font-weight="700">세션 감사:</tspan> API는 CloudTrail, 셸 내용은 별도 로깅 설정</text>
  <text x="635" y="756" class="comp-desc" font-weight="700" fill="#15803D">👉 접속 경로와 감사 설정을 함께 검증하세요.</text>
</svg>'''

with open(os.path.join(IMAGES_DIR, "05_aws_vpc_ssm_secure_architecture.svg"), "w", encoding="utf-8") as f:
    f.write(svg_content.strip())

print("Saved 05_aws_vpc_ssm_secure_architecture.svg successfully.")
