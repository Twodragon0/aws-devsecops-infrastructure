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
      .card-title { font-size: 13px; font-weight: 700; }
      .card-desc { font-size: 11px; fill: #475569; line-height: 1.45; }
      .stage-title { font-size: 14px; font-weight: 700; }
      .stage-desc { font-size: 11px; fill: #334155; line-height: 1.45; }
      .finops-title { font-size: 15px; font-weight: 700; fill: #92400E; }
      .finops-desc { font-size: 11px; fill: #78350F; line-height: 1.45; }
    </style>
    <filter id="shadow" x="-5%" y="-5%" width="110%" height="110%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0F172A" flood-opacity="0.06"/>
    </filter>
  </defs>

  <!-- Background -->
  <rect width="1200" height="850" fill="#FFFFFF"/>

  <!-- Top Title -->
  <text x="600" y="45" text-anchor="middle" class="title">03. 인체 면역 비유(Human Analogy) &amp; 기업 규모별 보안 전략</text>
  <text x="600" y="75" text-anchor="middle" class="subtitle">"보안은 성장을 가로막는 브레이크가 아니라, 조직의 지속 가능한 생존을 위한 면역 체계입니다"</text>

  <!-- Section 1: Human Analogy -->
  <rect x="50" y="105" width="1100" height="225" rx="14" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="75" y="135" class="section-hdr">🧬 인체 면역 시스템(Human Analogy)으로 비유한 클라우드 보안</text>

  <!-- Card 1: Person -->
  <rect x="70" y="152" width="248" height="160" rx="10" fill="#EFF6FF" stroke="#BFDBFE" stroke-width="1.5"/>
  <text x="194" y="178" text-anchor="middle" font-size="24">👤</text>
  <text x="194" y="202" text-anchor="middle" class="card-title" fill="#1E40AF">사람(인체) ↔ 조직 및 시스템</text>
  <text x="85" y="226" class="card-desc">• 성장 단계에 있는 유기체</text>
  <text x="85" y="246" class="card-desc">• 초기에는 기초 체력과 면역력이</text>
  <text x="85" y="266" class="card-desc">  완성되지 않아 감염에 취약함</text>
  <text x="85" y="286" class="card-desc">• 정기적 건강 관리로 체질 개선 필요</text>

  <!-- Card 2: Blood -->
  <rect x="343" y="152" width="248" height="160" rx="10" fill="#FEE2E2" stroke="#FECACA" stroke-width="1.5"/>
  <text x="467" y="178" text-anchor="middle" font-size="24">🩸</text>
  <text x="467" y="202" text-anchor="middle" class="card-title" fill="#991B1B">혈액(피) ↔ 데이터 &amp; 핵심 자산</text>
  <text x="358" y="226" class="card-desc">• 전신을 순환하는 필수 생명 유지원</text>
  <text x="358" y="246" class="card-desc">• 유출 사고는 곧 "과다 출혈"을 의미</text>
  <text x="358" y="266" class="card-desc">• 출혈 발생 시 조직 생존 자체가 위협</text>
  <text x="358" y="286" class="card-desc">• 데이터 암호화로 지혈 및 보호 필수</text>

  <!-- Card 3: Virus -->
  <rect x="616" y="152" width="248" height="160" rx="10" fill="#FEF3C7" stroke="#FDE68A" stroke-width="1.5"/>
  <text x="740" y="178" text-anchor="middle" font-size="24">🦠</text>
  <text x="740" y="202" text-anchor="middle" class="card-title" fill="#92400E">바이러스 ↔ 보안 위협 &amp; 해킹</text>
  <text x="631" y="226" class="card-desc">• 외부 침입 악성코드/해커 위협</text>
  <text x="631" y="246" class="card-desc">• 내부 직원의 사소한 실수도 감염원</text>
  <text x="631" y="266" class="card-desc">• 한 번 침투하면 체내 급속 확산</text>
  <text x="631" y="286" class="card-desc">• 경계 방어만으로는 방어 불가</text>

  <!-- Card 4: Vaccine -->
  <rect x="889" y="152" width="248" height="160" rx="10" fill="#DCFCE7" stroke="#BBF7D0" stroke-width="1.5"/>
  <text x="1013" y="178" text-anchor="middle" font-size="24">🧼</text>
  <text x="1013" y="202" text-anchor="middle" class="card-title" fill="#166534">소독/백신 ↔ 보안 통제 &amp; 점검</text>
  <text x="904" y="226" class="card-desc">• 데이터 암호화 = 상시 손씻기/멸균</text>
  <text x="904" y="246" class="card-desc">• 취약점 분석/WAF = 예방접종</text>
  <text x="904" y="266" class="card-desc">• 모의해킹/감사 = 정기 종합건강검진</text>
  <text x="904" y="286" class="card-desc">• 사전 예방이 치료비보다 훨씬 저렴</text>


  <!-- Section 2: Scale Roadmap -->
  <rect x="50" y="345" width="1100" height="480" rx="14" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5" filter="url(#shadow)"/>
  <text x="75" y="375" class="section-hdr">🏢 기업 규모별 맞춤형 보안 로드맵 &amp; FinOps 최적화</text>

  <!-- Stage 1 -->
  <rect x="70" y="392" width="338" height="250" rx="10" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>
  <rect x="85" y="405" width="308" height="32" rx="6" fill="#475569"/>
  <text x="239" y="426" text-anchor="middle" class="stage-title" fill="#FFFFFF">1단계: 초기 스타트업 (SMB)</text>
  <text x="85" y="455" class="stage-desc" font-weight="700" fill="#0F172A">📌 기민하고 단단한 네이티브 기본기</text>
  <text x="85" y="475" class="stage-desc">• 고가 솔루션 대신 클라우드 기본 기능 활용</text>
  <text x="85" y="495" class="stage-desc">• Security Group 최소 인바운드 (SSH 차단)</text>
  <text x="85" y="515" class="stage-desc">• 루트 계정 잠금 &amp; 전 직원 MFA 필수 적용</text>
  <text x="85" y="535" class="stage-desc">• 오픈소스 보안 도구 활용 (비용 0원):</text>
  <text x="95" y="555" class="stage-desc">- Prowler: AWS 보안 설정 오류(CSPM) 점검</text>
  <text x="95" y="575" class="stage-desc">- Trivy: 컨테이너 이미지 취약점 무료 스캔</text>
  <text x="85" y="600" class="stage-desc" fill="#2563EB" font-weight="700">➔ 사업 속도를 저해하지 않는 위생 수칙 중심</text>

  <!-- Stage 2 -->
  <rect x="431" y="392" width="338" height="250" rx="10" fill="#EFF6FF" stroke="#93C5FD" stroke-width="1.5"/>
  <rect x="446" y="405" width="308" height="32" rx="6" fill="#2563EB"/>
  <text x="600" y="426" text-anchor="middle" class="stage-title" fill="#FFFFFF">2단계: 성장기 스케일업 (Growth)</text>
  <text x="446" y="455" class="stage-desc" font-weight="700" fill="#1E3A8A">📌 파이프라인 자동화 &amp; 최소 권한 원칙</text>
  <text x="446" y="475" class="stage-desc">• CI/CD 파이프라인 내 DevSecOps 보안 게이트</text>
  <text x="446" y="495" class="stage-desc">• SAST 정적 분석 &amp; 오픈소스 SCA 검사 자동화</text>
  <text x="446" y="515" class="stage-desc">• 개발자 장기 Access Key 회수 및 IAM Role 전환</text>
  <text x="446" y="535" class="stage-desc">• 최소 권한 원칙(Least Privilege) 공식 적용</text>
  <text x="446" y="555" class="stage-desc">• 중앙 집중식 CloudWatch / S3 로깅 체계</text>
  <text x="446" y="575" class="stage-desc">• 침해 사고 대응 런북(Playbook) 초안 마련</text>
  <text x="446" y="600" class="stage-desc" fill="#1D4ED8" font-weight="700">➔ 자동화를 통한 인력 의존도 최소화</text>

  <!-- Stage 3 -->
  <rect x="792" y="392" width="338" height="250" rx="10" fill="#F0FDF4" stroke="#86EFAC" stroke-width="1.5"/>
  <rect x="807" y="405" width="308" height="32" rx="6" fill="#059669"/>
  <text x="961" y="426" text-anchor="middle" class="stage-title" fill="#FFFFFF">3단계: 엔터프라이즈 (Enterprise)</text>
  <text x="807" y="455" class="stage-desc" font-weight="700" fill="#065F46">📌 중앙 거버넌스 &amp; 규제 컴플라이언스</text>
  <text x="807" y="475" class="stage-desc">• AWS Organizations 기반 OU 계정 분리 체계</text>
  <text x="807" y="495" class="stage-desc">• SCP (Service Control Policy) 전사 강제 가드레일</text>
  <text x="807" y="515" class="stage-desc">• 사내 IdP (Okta / Entra ID) 단일 SSO 체계 구축</text>
  <text x="807" y="535" class="stage-desc">• 계정 분리: Security / Log / Prod / Dev / Stg</text>
  <text x="807" y="555" class="stage-desc">• 24x7 보안 관제 SIEM / SOAR 자동 대응 연동</text>
  <text x="807" y="575" class="stage-desc">• ISMS-P, ISO27001, SOC2 컴플라이언스 인증</text>
  <text x="807" y="600" class="stage-desc" fill="#047857" font-weight="700">➔ 전사 차원의 무결성 및 감사 신뢰도 확보</text>

  <!-- FinOps Box -->
  <rect x="70" y="655" width="1060" height="152" rx="10" fill="#FEF3C7" stroke="#F59E0B" stroke-width="2"/>
  <text x="90" y="682" class="finops-title">⚖️ [FinOps x Security] 보안성과 비용 효율성의 황금 밸런스 실천 수칙</text>
  <text x="90" y="706" class="finops-desc">• <tspan font-weight="700">가상 보안 어플라이언스 점검:</tspan> 월 수백만 원짜리 레거시 방화벽 VM 대신 AWS WAF, Security Group 등 서버리스 네이티브 보안 적극 도입</text>
  <text x="90" y="730" class="finops-desc">• <tspan font-weight="700">좀비 리소스 실시간 정리:</tspan> 미사용 ALB/NLB, 연결되지 않은 탄력적 IP(EIP), 방치된 미사용 EBS 스냅샷 정기 감사 및 회수</text>
  <text x="90" y="754" class="finops-desc">• <tspan font-weight="700">로그 보존 주기(Retention) 최적화:</tspan> 모든 CloudWatch 로그를 무제한 보관하는 비용 누수 방지 (30일 보존 후 S3 Glacier 이전 수명주기 적용)</text>
  <text x="90" y="778" class="finops-desc" font-weight="700" fill="#B45309">👉 "맹목적인 고비용 솔루션 구매가 보안이 아닙니다. 비즈니스 맥락에 맞춘 경제적 보안 설계가 진정한 실력입니다."</text>
</svg>'''

with open(os.path.join(IMAGES_DIR, "03_security_immunity_and_scale.svg"), "w", encoding="utf-8") as f:
    f.write(svg_content.strip())

print("Saved 03_security_immunity_and_scale.svg successfully.")
