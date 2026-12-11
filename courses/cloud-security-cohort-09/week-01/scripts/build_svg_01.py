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
      .card-header { font-size: 17px; font-weight: 700; fill: #FFFFFF; }
      .badge-text { font-size: 12px; font-weight: 700; fill: #FFFFFF; }
      .node-title { font-size: 13px; font-weight: 700; }
      .node-desc { font-size: 11px; fill: #64748B; }
      .note-text { font-size: 12px; fill: #475569; line-height: 1.5; }
      .tip-title { font-size: 16px; font-weight: 700; fill: #1D4ED8; }
      .tip-text { font-size: 12px; line-height: 1.5; }
    </style>
    <filter id="shadow" x="-5%" y="-5%" width="110%" height="110%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0F172A" flood-opacity="0.06"/>
    </filter>
    <linearGradient id="onprem-header" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#1E293B"/>
      <stop offset="1%" stop-color="#334155"/>
    </linearGradient>
    <linearGradient id="cloud-header" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#1E293B"/>
      <stop offset="1%" stop-color="#2563EB"/>
    </linearGradient>
    <marker id="arrow-red" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#EF4444"/>
    </marker>
    <marker id="arrow-blue" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#2563EB"/>
    </marker>
    <marker id="arrow-amber" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#D97706"/>
    </marker>
  </defs>

  <!-- Background -->
  <rect width="1200" height="850" fill="#FFFFFF"/>

  <!-- Top Title -->
  <text x="600" y="45" text-anchor="middle" class="title">01. 인프라의 진화: On-Premise(IDC) vs Cloud(CDC)</text>
  <text x="600" y="75" text-anchor="middle" class="subtitle">North-South 트래픽(경계 방어) vs East-West 트래픽(논리적/코드 기반 방어) &amp; 서브넷 CIDR 설계</text>

  <!-- Left: On-Premise Box -->
  <rect x="50" y="105" width="520" height="545" rx="16" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="2" filter="url(#shadow)"/>
  
  <rect x="70" y="125" width="480" height="46" rx="8" fill="url(#onprem-header)"/>
  <text x="310" y="154" text-anchor="middle" class="card-header">🏰 온프레미스 (IDC): 수직적 경계 방어</text>
  
  <rect x="110" y="183" width="400" height="28" rx="14" fill="#EF4444"/>
  <text x="310" y="202" text-anchor="middle" class="badge-text">트래픽: North-South 중심 (외부 인터넷 ➔ 내부망)</text>

  <!-- Nodes On-Premise -->
  <rect x="185" y="225" width="250" height="50" rx="25" fill="#E2E8F0" stroke="#94A3B8" stroke-width="1.5"/>
  <text x="310" y="255" text-anchor="middle" class="node-title" fill="#1E293B">🌐 외부 인터넷 (Public Internet)</text>

  <!-- Arrow Red 1 -->
  <line x1="310" y1="275" x2="310" y2="305" stroke="#EF4444" stroke-width="3" marker-end="url(#arrow-red)"/>

  <rect x="110" y="310" width="400" height="55" rx="10" fill="#FEE2E2" stroke="#EF4444" stroke-width="2"/>
  <text x="310" y="333" text-anchor="middle" class="node-title" fill="#991B1B">🛡️ 관문 경계 방화벽 &amp; IPS/IDS (물리 하드웨어)</text>
  <text x="310" y="352" text-anchor="middle" class="node-desc" fill="#B91C1C">Perimeter Defense (물리적 관문에 모든 보안 통제 집중)</text>

  <!-- Arrow Red 2 -->
  <line x1="310" y1="365" x2="310" y2="395" stroke="#EF4444" stroke-width="2" marker-end="url(#arrow-red)"/>

  <rect x="135" y="400" width="350" height="48" rx="8" fill="#FEF3C7" stroke="#F59E0B" stroke-width="1.5"/>
  <text x="310" y="423" text-anchor="middle" class="node-title" fill="#92400E">🏢 DMZ 영역: L4/L7 스위치 &amp; Web Server</text>
  <text x="310" y="439" text-anchor="middle" class="node-desc">공인 IP 노출 지점 / 하드웨어 스위칭</text>

  <!-- Arrow Red 3 -->
  <line x1="310" y1="448" x2="310" y2="475" stroke="#EF4444" stroke-width="2" marker-end="url(#arrow-red)"/>

  <rect x="135" y="480" width="350" height="48" rx="8" fill="#EDE9FE" stroke="#8B5CF6" stroke-width="1.5"/>
  <text x="310" y="503" text-anchor="middle" class="node-title" fill="#5B21B6">🗄️ 내부망 (Internal Core DB &amp; Server)</text>
  <text x="310" y="519" text-anchor="middle" class="node-desc" fill="#6D28D9">Flat Network 구조 (일단 침투하면 횡적이동 용이)</text>

  <!-- On-Premise Notes -->
  <rect x="70" y="545" width="480" height="88" rx="10" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1"/>
  <text x="90" y="570" class="note-text" font-weight="700" fill="#B91C1C">⚠️ 온프레미스 경계 보안의 한계점</text>
  <text x="90" y="592" class="note-text">• 관문 침파 시 내부 통제 미흡 (Lateral Movement 무방비 노출)</text>
  <text x="90" y="612" class="note-text">• 물리 장비 기반으로 변경 작업 리드타임 과다 (수동 배선/설정)</text>


  <!-- Right: Cloud Box -->
  <rect x="630" y="105" width="520" height="545" rx="16" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="2" filter="url(#shadow)"/>
  
  <rect x="650" y="125" width="480" height="46" rx="8" fill="url(#cloud-header)"/>
  <text x="890" y="154" text-anchor="middle" class="card-header">☁️ 클라우드 (CDC): 수평적 논리적 방어</text>
  
  <rect x="690" y="183" width="400" height="28" rx="14" fill="#2563EB"/>
  <text x="890" y="202" text-anchor="middle" class="badge-text">트래픽: East-West 폭발 (마이크로서비스 Pod ↔ Pod)</text>

  <!-- Nodes Cloud -->
  <rect x="715" y="225" width="350" height="42" rx="8" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.5"/>
  <text x="890" y="251" text-anchor="middle" class="node-title" fill="#0369A1">🌐 Internet Gateway (IGW) &amp; Cloud WAF (논리적 관문)</text>

  <line x1="890" y1="267" x2="890" y2="288" stroke="#2563EB" stroke-width="2" marker-end="url(#arrow-blue)"/>

  <rect x="715" y="290" width="350" height="40" rx="8" fill="#E0E7FF" stroke="#6366F1" stroke-width="1.5"/>
  <text x="890" y="315" text-anchor="middle" class="node-title" fill="#4338CA">⚖️ Public Subnet: Application Load Balancer (ALB)</text>

  <line x1="890" y1="330" x2="890" y2="350" stroke="#2563EB" stroke-width="2" marker-end="url(#arrow-blue)"/>

  <!-- Private Subnet K8s Cluster -->
  <rect x="650" y="352" width="480" height="178" rx="12" fill="#F0FDF4" stroke="#22C55E" stroke-width="2" stroke-dasharray="4 4"/>
  <text x="890" y="375" text-anchor="middle" class="node-title" fill="#15803D">🔒 Private Subnet: K8s / MSA 컨테이너 클러스터 (Micro-segmentation)</text>

  <!-- Pod A, B, C -->
  <rect x="670" y="390" width="125" height="55" rx="8" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.5"/>
  <text x="732" y="414" text-anchor="middle" class="node-title" fill="#166534">📦 Pod A</text>
  <text x="732" y="432" text-anchor="middle" class="node-desc" fill="#15803D">Order Service</text>

  <rect x="828" y="390" width="125" height="55" rx="8" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.5"/>
  <text x="890" y="414" text-anchor="middle" class="node-title" fill="#166534">📦 Pod B</text>
  <text x="890" y="432" text-anchor="middle" class="node-desc" fill="#15803D">Payment Service</text>

  <rect x="985" y="390" width="125" height="55" rx="8" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.5"/>
  <text x="1047" y="414" text-anchor="middle" class="node-title" fill="#166534">📦 Pod C</text>
  <text x="1047" y="432" text-anchor="middle" class="node-desc" fill="#15803D">Inventory Service</text>

  <!-- East-West Double Arrows -->
  <line x1="795" y1="417" x2="823" y2="417" stroke="#2563EB" stroke-width="3" marker-end="url(#arrow-blue)"/>
  <line x1="828" y1="417" x2="800" y2="417" stroke="#2563EB" stroke-width="3" marker-end="url(#arrow-blue)"/>
  <text x="811" y="410" text-anchor="middle" font-size="10" font-weight="700" fill="#2563EB">E-W</text>

  <line x1="953" y1="417" x2="980" y2="417" stroke="#2563EB" stroke-width="3" marker-end="url(#arrow-blue)"/>
  <line x1="985" y1="417" x2="958" y2="417" stroke="#2563EB" stroke-width="3" marker-end="url(#arrow-blue)"/>
  <text x="969" y="410" text-anchor="middle" font-size="10" font-weight="700" fill="#2563EB">E-W</text>

  <!-- Aurora DB -->
  <line x1="890" y1="445" x2="890" y2="465" stroke="#D97706" stroke-width="2" marker-end="url(#arrow-amber)"/>
  <rect x="715" y="468" width="350" height="42" rx="8" fill="#FEF3C7" stroke="#D97706" stroke-width="1.5"/>
  <text x="890" y="493" text-anchor="middle" class="node-title" fill="#92400E">🗄️ Aurora DB Multi-AZ (Security Group 논리적 방화벽 통제)</text>

  <!-- Cloud Notes -->
  <rect x="650" y="545" width="480" height="88" rx="10" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1"/>
  <text x="670" y="570" class="note-text" font-weight="700" fill="#15803D">🛡️ 클라우드 보안의 핵심 원칙</text>
  <text x="670" y="592" class="note-text">• SDN 기반 Security Group / NACL로 서비스별 세분화된 접근 통제</text>
  <text x="670" y="612" class="note-text">• 서비스 메시(mTLS) &amp; 제로 트러스트로 컨테이너 간 신원 검증</text>

  <!-- Bottom Tip Box -->
  <rect x="50" y="668" width="1100" height="155" rx="14" fill="#EFF6FF" stroke="#3B82F6" stroke-width="2" filter="url(#shadow)"/>
  <text x="75" y="698" class="tip-title">💡 [실무 핵심 Tip] 클라우드 네트워크 설계 시 서브넷(Subnet CIDR) 할당의 절대 원칙</text>

  <rect x="70" y="712" width="510" height="92" rx="10" fill="#FEE2E2" stroke="#F87171" stroke-width="1.5"/>
  <text x="85" y="734" class="tip-text" font-weight="700" fill="#991B1B">❌ 온프레미스식 타이트한 CIDR (/24)</text>
  <text x="85" y="756" class="tip-text" fill="#7F1D1D">• 서브넷당 가용 IP 약 251개 (AWS 예약 IP 5개 제외)</text>
  <text x="85" y="776" class="tip-text" fill="#7F1D1D">• Auto Scaling 피크 또는 K8s Pod 대량 생성 시 즉각 IP 고갈 발생!</text>
  <text x="85" y="794" class="tip-text" fill="#991B1B" font-weight="700">• 결과: "FailedCreatePodSandBox" 에러 및 서비스 전면 장애 초래</text>

  <rect x="620" y="712" width="510" height="92" rx="10" fill="#DCFCE7" stroke="#4ADE80" stroke-width="1.5"/>
  <text x="635" y="734" class="tip-text" font-weight="700" fill="#166534">✅ 클라우드 네이티브 광대역 CIDR (/16 VPC, /20 서브넷 권장)</text>
  <text x="635" y="756" class="tip-text" fill="#14532D">• 서브넷당 가용 IP 4,091개 이상 충분히 확보</text>
  <text x="635" y="776" class="tip-text" fill="#14532D">• Multi-AZ 이중화 및 대규모 Pod 스케일아웃에도 안정적인 주소 공간 보장</text>
  <text x="635" y="794" class="tip-text" fill="#166534" font-weight="700">• 결과: 트래픽 폭증에도 네트워크 인프라 변경 없이 무중단 확장 가능</text>
</svg>'''

with open(os.path.join(IMAGES_DIR, "01_onpremise_vs_cloud_network.svg"), "w", encoding="utf-8") as f:
    f.write(svg_content.strip())

print("Saved 01_onpremise_vs_cloud_network.svg successfully.")
