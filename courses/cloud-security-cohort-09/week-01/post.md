# [클라우드 시큐리티 9기] 1주차 핵심 정리: On-Premise vs Cloud, CSP 3사 비교, 인체 면역 비유 & DevSecOps

> **작성자:** Twodragon  
> **카테고리:** Cloud Security / DevSecOps / AWS Architecture  
> **태그:** `#클라우드보안` `#DevSecOps` `#AWS` `#ZeroTrust` `#CNAPP` `#OnPremise` `#네트워크보안` `#SSM`

---

안녕하세요! **Twodragon**입니다. 😃

많은 분들의 뜨거운 관심과 열정 속에 **클라우드 시큐리티 9기**가 드디어 힘차게 닻을 올렸습니다! 🚀

이번 9기 역시 온라인 미팅을 통해 **'20분 집중 강의 + 5분 휴식'**이라는 가장 효율적인 학습 루틴으로 진행됩니다. 0주차 OT에서 나눈 클라우드 보안의 거시적 로드맵(Shift Left, FinOps, 커리어 전략)부터 1주차 본 강의의 핵심 인프라·보안 아키텍처 이론까지 알차게 정리해 드립니다.

단순한 지식 전달을 넘어 현업의 깊은 고민을 나눈 **9기 1주차 통합 핵심 정리**, 지금 시작합니다!

---

## 📌 목차
1. [인프라의 진화: On-Premise(IDC) vs Cloud(CDC)](#1-인프라의-진화-on-premiseidc-vs-cloudcdc)
2. [주요 멀티 클라우드 3사(CSP) 전격 비교 매트릭스](#2-주요-멀티-클라우드-3sacsp-전격-비교)
3. [기업 규모별 보안 전략 & 인체 면역 비유 (Human Analogy)](#3-기업-규모별-보안-전략--인체-면역-비유-)
4. [모던 보안 패러다임: DevSecOps & Zero Trust](#4-모던-보안-패러다임-devsecops--zero-trust)
5. [실습을 위한 AWS 핵심 인프라 기초 (VPC & SSM 보안 접속)](#5-실습을-위한-aws-핵심-인프라-기초-)
6. [보안 담당자 필독! 최신 긴급 보안 권고 대응](#-보안-담당자-필독-최신-보안-권고)
7. [9기 1주차를 마치며: 2주차 핸즈온 실습을 향하여](#-9기-1주차를-마치며)
8. [부록: draw.io 다이어그램 원본 다운로드 및 편집 안내](#-부록-drawio-다이어그램-편집-가이드)

---

## 1. 인프라의 진화: On-Premise(IDC) vs Cloud(CDC)

보안의 첫걸음은 **"우리가 방어해야 할 전장이 어디인가"**를 정확히 이해하는 것에서 출발합니다. 서버가 물리적으로 어디에 위치해 있는지를 넘어, 네트워크 아키텍처와 트래픽 흐름의 본질적인 차이를 짚어보았습니다.

![01_onpremise_vs_cloud_network](./images/01_onpremise_vs_cloud_network.svg)

### 🏰 온프레미스(IDC): 수직적 방어의 성
* **트래픽 흐름:** 주로 외부 인터넷에서 내부 서비스로 유입되는 **North-South 트래픽**이 중심입니다.
* **보안 방식:** 방화벽(Firewall), IPS/IDS 등 **물리 보안 장비를 관문에 배치하는 전통적인 '경계 방어(Perimeter Defense)'** 구조입니다. 물리적 데이터 통제와 망분리가 엄격히 요구되는 금융·공공 분야에서 여전히 유효합니다.
* **보안적 한계:** 성벽(관문)이 한 번 뚫리면 내부망(Flat Network)에서는 서버 간 통신 통제가 미흡하여, 공격자가 손쉽게 내부 시스템을 장악하는 **횡적 이동(Lateral Movement)** 위협에 취약합니다.

### ☁️ 클라우드(CDC): 수평적 확장의 바다
* **트래픽 흐름:** MSA(마이크로서비스 아키텍처) 및 컨테이너 환경에서는 가상 리소스 간 통신인 **East-West 트래픽**이 폭발적으로 증가합니다.
* **보안 방식:** 소프트웨어 정의 네트워크(SDN) 기반이므로, 물리 장비 대신 **Security Group, NACL, VPC 라우팅 테이블** 등 논리적 정책과 코드(**IaC, Terraform** 등)를 통한 자동화 관리가 필수적입니다.
* **마이크로 세그멘테이션:** 컨테이너 Pod 단위, 서비스 단위로 상호 인증(mTLS)과 최소 권한 네트워크 정책을 적용해 침해 사고의 확산을 격리합니다.

```mermaid
flowchart TD
    subgraph OnPremise["🏰 온프레미스: North-South 경계 방어"]
        direction TB
        INET1["🌐 외부 인터넷"] -->|North-South 유입| FW["🛡️ 관문 하드웨어 방화벽 / IPS"]
        FW --> DMZ["🏢 DMZ (Web Server)"]
        DMZ --> DB1["🗄️ 내부 Core DB (Flat Network)"]
    end

    subgraph Cloud["☁️ 클라우드: East-West 분산 논리적 방어"]
        direction TB
        INET2["🌐 외부 인터넷"] --> IGW["🌐 Internet Gateway & WAF"]
        IGW --> ALB["⚖️ Public ALB"]
        ALB --> POD_A["📦 Pod A (Order Svc)"]
        POD_A <-->|East-West 트래픽| POD_B["📦 Pod B (Payment Svc)"]
        POD_B <-->|East-West 트래픽| POD_C["📦 Pod C (Inventory Svc)"]
        POD_B --> CLOUD_DB["🗄️ Aurora DB (보안그룹 통제)"]
    end
```

> 💡 **[실무 Tip] 클라우드 네트워크 설계 시 서브넷(Subnet) 할당**  
> *"서브넷 CIDR은 초기에 무조건 여유 있게 넓게 잡으세요!"*  
> 
> 온프레미스 시절의 타이트한 IP 할당 습관(/24 등)을 클라우드에 그대로 적용하면 나중에 IP 고갈로 큰 낭패를 봅니다. 특히 **Auto Scaling Group(ASG)**이나 **쿠버네티스(EKS/K8s)** 환경은 수시로 Pod와 노드가 생성·소멸되며 IP를 대량으로 소모합니다.  
> 
> * ❌ **/24 서브넷:** 사용 가능 IP 약 251개 (AWS 예약 5개 제외) ➔ Pod 생성 시 `FailedCreatePodSandBox` 에러로 대량 배포 실패!  
> * ✅ **/16 VPC & /20 서브넷 권장:** 서브넷당 4,091개 이상의 여유 IP 확보 ➔ 트래픽 폭증 및 멀티 AZ 확장 시 무중단 운영 가능.

📚 **[참고 자료]**
* [온프레미스 vs 가상머신 가상화 vs 클라우드](https://grandiose-enquiry-687.notion.site/vs-vs-18359faef87c80fc9acfe310025d5006?pvs=74)
* [온프레미스 vs 퍼블릭 클라우드 - 네트워크 특징 및 서브넷 범위](https://gasidaseo.notion.site/vs-094d88adb3df4d20aa7b0e9e1ba32814)

---

## 2. 주요 멀티 클라우드 3사(CSP) 전격 비교

현대의 클라우드 보안 엔지니어에게 멀티 클라우드에 대한 이해는 선택이 아닌 필수입니다. 글로벌 3대 CSP(AWS, Azure, GCP)의 핵심 인프라 및 보안 서비스를 한눈에 비교해 보았습니다.

![02_csp_comparison_matrix](./images/02_csp_comparison_matrix.svg)

| 카테고리 | 🟧 AWS (Amazon Web Services) | 🟦 Azure (Microsoft) | 🟩 Google Cloud (GCP) |
| :--- | :--- | :--- | :--- |
| **컴퓨팅** | **Amazon EC2**<br>• 가장 높은 성숙도와 700+ 인스턴스 옵션<br>• 커스텀 Graviton 실리콘 | **Virtual Machines**<br>• Windows / Entra ID 친화적<br>• Azure Hybrid Benefit 비용 절감 | **Compute Engine**<br>• 업계 최속의 초 단위 프로비저닝<br>• vCPU/메모리 커스텀 스펙 자유화 |
| **스토리지** | **Amazon S3**<br>• 글로벌 오브젝트 스토리지 표준<br>• 11 9s 내구성, WORM(Object Lock) | **Azure Blob Storage**<br>• Hot/Cool/Cold/Archive 4단계 계층화<br>• ADLS Gen2 엔터프라이즈 빅데이터 | **Cloud Storage (GCS)**<br>• 글로벌 단일 네임스페이스 버킷<br>• BigQuery 분석 생태계 초고속 연계 |
| **네트워크** | **VPC** (리전 기반 격리)<br>• Transit Gateway, VPC Peering | **VNet** (가상 네트워크)<br>• 글로벌 VNet 피어링 고속 백본 | **Global VPC**<br>• **[독보적 특징]** 전 세계 리전이 단일 VPC로 동작! |
| **거버넌스 / IAM** | **IAM, Organizations, CloudTrail**<br>• SCP 가드레일, 정교한 JSON 정책 | **Microsoft Entra ID (구 Azure AD)**<br>• 사내 온프레 AD 연동 최강, 조건부 액세스 | **Cloud IAM, Cloud Audit Logs**<br>• Org ➔ Folder ➔ Project 명확한 리소스 계층 |
| **통합 보안** | **AWS Security Hub, GuardDuty** | **Microsoft Defender for Cloud, Sentinel** | **Security Command Center (SCC), Cloud Armor** |

### 🎯 멀티 클라우드 보안 아키텍처 수립의 3대 핵심 원칙
1. **중앙화된 Identity Federation (SSO):** CSP마다 로컬 계정을 파편화하지 않고, Okta나 Microsoft Entra ID 등 단일 IdP에서 OIDC/SAML을 통해 각 CSP의 IAM Role을 임시 위임 발급합니다.
2. **IaC(Terraform) 보안 가드레일 표준화:** 콘솔 수동 생성 대신 코드로 인프라를 정의하고, Checkov / tfsec을 통해 보안 검사를 일원화합니다.
3. **통합 보안 태세 가시성 확보:** Prowler, Wiz 등의 도구로 지원하는 CSP의 설정 오류와 정책 점검 결과를 모아 확인합니다. 서비스·계정별 수집 범위와 점검 주기도 함께 확인해야 합니다.

```mermaid
flowchart LR
    IDP["🔑 중앙 IdP\n(Okta / Entra ID SSO)"] -->|OIDC 임시 역할 위임| AWS_ROLE["🟧 AWS IAM Role\n(AssumeRole)"]
    IDP -->|SAML 조건부 액세스| AZ_ROLE["🟦 Azure Service Principal\n(RBAC)"]
    IDP -->|Workload Identity| GCP_ROLE["🟩 GCP Service Account\n(Cloud IAM)"]

    subgraph Governance["통합 보안 거버넌스 파이프라인"]
        TF["📜 Terraform (IaC 표준화)"] --> GATE["🛡️ Checkov / tfsec 보안 검사"]
        GATE --> CSPM["📊 멀티 CSPM 통합 관제\n(Prowler / Wiz / Security Hub)"]
    end
```

📚 **[참고 자료]**
* [AWS 및 Azure 서비스를 Google Cloud와 비교 (공식 문서)](https://cloud.google.com/docs/get-started/aws-azure-gcp-service-comparison?hl=ko)

---

## 3. 기업 규모별 보안 전략 & 인체 면역 비유 🧬

많은 주니어와 스타트업 실무자분들이 *"초기 스타트업이나 작은 조직에서도 거창한 보안이 필요한가요?"*라는 질문을 던집니다. 이에 대해 수업 시간에 나눈 **인체 면역 시스템(Human Analogy)** 비유를 소개합니다.

![03_security_immunity_and_scale](./images/03_security_immunity_and_scale.svg)

### 🧬 인체 면역 시스템 vs 클라우드 보안
* 👤 **사람 = 조직 및 시스템:** 성장 단계에 있지만 아직 기초 체력과 면역력이 완성되지 않은 상태
* 🩸 **피 = 데이터(Data) & 정보 자산:** 조직 전체를 순환하며 생명을 유지하는 핵심 (유출 시 과다출혈로 사망)
* 🦠 **바이러스 = 보안 위협 & 해킹:** 외부 침입뿐 아니라 내부 직원의 사소한 실수도 악성코드처럼 순식간에 확산
* 🧼 **소독·예방접종·건강검진 = 보안 통제:** 데이터 암호화는 '멸균/소독', 침입 차단은 '백신 접종', 취약점 점검 및 모의해킹은 '정기 종합건강검진'

> *"보안은 사업 속도를 늦추는 브레이크가 아니라, 조직이 질병 없이 장기 생존하기 위한 면역 체계입니다."*  
> 병이 깊어진 후 막대한 치료비를 쓰는 것보다, 초기에 가벼운 위생 수칙과 예방접종을 갖추는 것이 훨씬 비용 효율적입니다.

---

### 🏢 기업 규모별 맞춤형 보안 로드맵

```mermaid
flowchart TD
    START["🏢 조직의 현재 성장 단계 파악"] --> Q1{"현재 단계는?"}
    
    Q1 -->|Seed ~ Series A| SMB["1단계: 초기 스타트업 (SMB)\n• 비용 효율적인 네이티브 방어선\n• Security Group 최소 인바운드\n• 루트 계정 봉인 & 전 직원 MFA\n• 오픈소스: Prowler, Trivy 활용"]
    
    Q1 -->|Series B ~ C| GROWTH["2단계: 성장기 스케일업 (Growth)\n• DevSecOps 파이프라인 자동화\n• CI/CD SAST/SCA 보안 게이트\n• 장기 Access Key 회수 및 IAM Role 위임\n• 중앙 집중식 로깅 체계 구축"]
    
    Q1 -->|대기업 / 유니콘| ENTERPRISE["3단계: 엔터프라이즈 (Enterprise)\n• AWS Organizations SCP 가드레일\n• 사내 IdP (Okta / Entra ID) 통합 SSO\n• 멀티 계정 분리 (Sec/Log/Prod/Dev)\n• ISMS-P, SOC2 컴플라이언스 준수"]

    SMB --> FINOPS["⚖️ FinOps x Security 관점 점검\n1. 유휴 ALB/EIP/EBS 스냅샷 즉시 회수\n2. 고비용 방화벽 VM ➔ 네이티브 WAF 전환\n3. CloudWatch 로그 보존 주기 30일 + S3 Glacier 티어링"]
    GROWTH --> FINOPS
    ENTERPRISE --> FINOPS
```

1. **초기 스타트업 (SMB):**
   * 고가의 엔터프라이즈 솔루션 도입보다는 클라우드 네이티브 기능(**Security Group, AWS IAM MFA, WAF**)과 오픈소스 보안 도구(**Prowler, Trivy**)를 활용해 기민하고 비용 효율적인 방어선을 구축합니다.
2. **엔터프라이즈 (Enterprise):**
   * 중앙 집중식 거버넌스가 핵심입니다. **AWS Organizations(SCP/OU), Okta, Microsoft Entra ID** 등을 기반으로 통합 ID 관리(IdP/SSO)와 엄격한 컴플라이언스 체계를 확립합니다.
3. **FinOps 관점의 보안:**
   * 무분별하게 켜둔 고비용 보안 어플라이언스나 미사용 로드밸런서, 과도한 로그 적재 비용을 식별하고 최적화하여 **보안성과 비용 효율성을 동시에 달성**합니다.

📚 **[참고 자료]**
* [회사 규모에 따른 보안 전략 정리](https://grandiose-enquiry-687.notion.site/1be59faef87c806ca26ed0fb2c82b976?pvs=74)

---

## 4. 모던 보안 패러다임: DevSecOps & Zero Trust

클라우드 네이티브 환경에서는 더 이상 "내부 네트워크는 안전하다"는 경계 보안의 전제가 통하지 않습니다.

![04_devsecops_and_cnapp_architecture](./images/04_devsecops_and_cnapp_architecture.svg)

### 1) DevSecOps (Shift Left)
* 과거의 보안팀은 릴리즈 직전에 배포를 가로막는 '경찰관' 역할을 했습니다.
* DevSecOps는 보안을 파이프라인의 가장 왼쪽(개발 초기 단계)으로 당겨오는 **Shift Left** 전략을 취합니다. 코드 작성 단계의 정적 분석(SAST), 컨테이너 이미지 취약점 분석, 배포 자동화 단계의 동적 분석을 CI/CD에 통합하여 개발 속도와 보안성을 모두 챙깁니다.

```mermaid
flowchart LR
    subgraph ShiftLeft["⬅️ Shift Left (개발 초기부터 보안 내재화)"]
        direction LR
        P1["1. Plan & Code\n• IDE 린터\n• Pre-commit\n• Gitleaks"] --> P2["2. Build (CI)\n• SAST (SonarQube)\n• SCA (Snyk)\n• 의존성 점검"]
        P2 --> P3["3. Test & Pkg\n• Trivy (컨테이너)\n• DAST (OWASP ZAP)\n• SBOM 검증"]
        P3 --> P4["4. Deploy (CD)\n• IaC (Checkov)\n• Cosign 서명 검증\n• 승인 가드레일"]
        P4 --> P5["5. Run & Monitor\n• Falco 런타임\n• eBPF 커널 감시\n• 이상 탐지"]
    end
```

### 2) 제로 트러스트 (Zero Trust)
* **원칙:** *"Never Trust, Always Verify (아무도 신뢰하지 말고, 매 순간 검증하라)"*
* IP 기반의 접근 제어를 탈피하고, **신원(Identity), 기기 상태(Device Posture), 접속 맥락(Context)**을 기반으로 최소 권한(Least Privilege)만을 부여합니다.

### 3) 클라우드 네이티브 보안 플랫폼: CNAPP
클라우드 보안은 단편적인 도구의 파편화를 넘어 **CNAPP(Cloud Native Application Protection Platform)**으로 수렴하고 있습니다.

* **CSPM (클라우드 보안 태세 관리):** 설정 오류와 퍼블릭 노출 리소스의 주기적·이벤트 기반 점검 (예: AWS Config, Security Hub, Prowler)
* **CWPP (클라우드 워크로드 보호):** VM, 컨테이너, 서버리스 런타임의 위협 탐지 및 차단 (예: EKS 런타임 보안, Falco)
* **CIEM (클라우드 인프라 권한 관리):** 과도하게 부여된 IAM 권한 분석 및 최소 권한 자동화 (예: IAM Access Analyzer)

📚 **[참고 자료]**
* [QueryPie Zero Trust Architecture Framework (PDF)](https://github.com/querypie/resources/blob/main/QueryPie_Zero_Trust_Framework_V4/QueryPie%20Zero%20Trust%20Framework%20V4-1.pdf)
* [KISA 국가 제로트러스트 보안 가이드라인 (한국인터넷진흥원)](https://www.kisa.or.kr)

---

## 5. 실습을 위한 AWS 핵심 인프라 기초 ☁️

2주차부터 본격적으로 시작될 핸즈온 실습을 위해 반드시 숙지해야 할 AWS 3대 핵심 서비스를 점검했습니다.

![05_aws_vpc_ssm_secure_architecture](./images/05_aws_vpc_ssm_secure_architecture.svg)

### 1) VPC (Virtual Private Cloud)
* 사용자 전용 격리 가상 네트워크입니다.
* **Public Subnet:** 인터넷 연결이 필요한 ALB나 Zonal NAT Gateway 등을 배치하는 예시입니다. 백엔드 서버는 필요성과 접근 경로를 검토해 프라이빗 서브넷에 배치하는 편이 안전합니다.
* **Private Subnet:** 외부에서 직접 접근할 필요가 없는 EC2, 컨테이너, RDS를 배치하고 공인 IP 부여 여부를 점검합니다.
* **VPC Endpoint:** 서비스별로 지원되는 Gateway 또는 Interface Endpoint를 구성하면 IGW나 NAT Gateway를 거치지 않고 S3·Systems Manager 등 지원 서비스에 접근할 수 있습니다. 필요한 엔드포인트와 정책·DNS 설정을 확인해야 합니다.

### 2) IAM (Identity and Access Management)
* **루트(Root) 계정 배제:** MFA를 활성화한 뒤 자격증명을 금고에 보관하고 일상적인 업무에서는 사용을 엄격히 배제합니다.
* **AWS Organizations & SCP:** 최상위 조직 레벨에서 서비스 제어 정책(SCP)을 적용하여 특정 리전 사용 제한, CloudTrail 로깅 삭제 차단 등 전사적 가드레일을 강제합니다.

### 3) EC2 접속 보안의 대변혁: SSH 22 포트 vs AWS SSM Session Manager
SSH 관리 접속을 위해 포트 22를 인터넷에 개방하면 무차별 대입 공격과 키 유출의 위험이 커집니다. 요건이 맞는 EC2에서는 **AWS Systems Manager(SSM) Session Manager**를 사용해 SSH 인바운드 포트 없이 접속할 수 있습니다. SSM Agent, 인스턴스 역할, Systems Manager 엔드포인트로 나가는 HTTPS 경로가 필요합니다. [AWS Session Manager 사전 요구 사항](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html)

| 비교 항목 | ❌ 전통적 SSH (Port 22) 방식 | ✅ AWS SSM Session Manager (모범 사례) |
| :--- | :--- | :--- |
| **관리 접속 경로** | SSH 포트 22에 도달할 경로 필요. 인터넷 공개는 피할 수 있음 | **SSH 인바운드 불필요**, SSM Agent의 HTTPS 아웃바운드 경로 필요 |
| **인증 방식** | SSH 키 또는 별도 SSH 인증 설정 필요 | 사용자는 IAM 권한·SSO/MFA 등으로 인증하고, EC2에는 SSM Agent용 인스턴스 역할을 별도로 연결 |
| **관리 경로** | 공인 IP 없이도 VPN·Direct Connect·EC2 Instance Connect Endpoint 등으로 사설 IP에 접속 가능 | 프라이빗 서브넷에서 필요한 VPC Interface Endpoint를 통한 사설 연결 가능 |
| **감사 로깅** | 별도 명령·세션 로깅 구성 필요 | CloudTrail로 세션 API 호출 확인. 일반 셸 세션 내용은 CloudWatch Logs 또는 S3 로깅을 별도 설정해야 하며, SSH·포트 포워딩 세션 내용은 기록되지 않음 |

SSH를 사설 IP로 연결하는 경로의 요건은 [AWS EC2 Instance Connect 문서](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-connect-prerequisites.html)를 참고하세요. 접속 방법마다 필요한 네트워크·인증 설정은 다릅니다.

CloudWatch Logs는 설정에 따라 세션 내용을 스트리밍하거나 종료 후 업로드할 수 있고, S3에는 세션 종료 후 저장합니다. 저장·전송 암호화와 보존 기간도 목적에 맞게 설정하세요. [AWS Session Manager 세션 로깅](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-logging.html)

```mermaid
sequenceDiagram
    autonumber
    actor Admin as 👨‍💻 보안 엔지니어
    participant IAM as 🔑 AWS IAM / MFA
    participant SSM as ☁️ AWS Systems Manager
    participant EC2 as 🖥️ Private EC2 (SSM Agent)
    participant Log as 📜 CloudWatch / S3

    Admin->>IAM: 1. SSO 로그인 및 세션 매니저 권한 인증
    IAM-->>Admin: 2. 임시 보안 자격증명(Token) 발급
    EC2->>SSM: 3. SSM Agent의 HTTPS 아웃바운드 연결 준비
    Admin->>SSM: 4. 세션 시작 요청
    SSM-->>EC2: 5. 준비된 채널로 셸 세션 연결
    Note over EC2: SSH 인바운드 포트 없이 관리 접속
    Admin->>EC2: 6. 터미널 명령 실행
    SSM->>Log: 7. 별도 설정 시 일반 셸 세션 내용 기록
```

📚 **[참고 자료]**
* [VPC 개념 및 네트워크 기초 설명](https://gasidaseo.notion.site/VPC-3-c561be69fa064d38ae6191687dc8994b)
* [AWS SCP, OU, Policy 거버넌스 가이드](https://going-to-end.tistory.com/entry/AWS-SCP-OU-Policy-%EC%97%90-%EB%8C%80%ED%95%B4-%EC%95%8C%EC%95%84%EB%B3%B4%EC%9E%90)
* [AWS 공식 Immersion Day - EC2 모듈 핸즈온](https://catalog.workshops.aws/general-immersionday/ko-KR/basic-modules/10-ec2)

---

## 🚨 보안 담당자 필독! 최신 보안 권고

보안은 **정확한 정보력과 신속한 패치 대응**의 싸움입니다. 조직 내 인프라 영향도를 즉시 점검해 보세요.

![06_security_patch_response_flow](./images/06_security_patch_response_flow.svg)

* 👉 [KISA 보호나라 보안공지 바로가기](https://knvd.krcert.or.kr/securityNotice.do)

```mermaid
flowchart LR
    S1["1단계: 위협 인지\n• KISA 보안공지\n• CVE/CVSS 분석"] --> S2["2단계: 자산 식별\n• 사내 장비 전수조사\n• 외부 노출 여부 점검"]
    S2 --> S3["3단계: 임시 완화\n• 관리콘솔 접근 제한\n• WAF 차단 룰 적용"]
    S3 --> S4["4단계: 패치 배포\n• 스테이징 사전 검증\n• 최신 펌웨어 업데이트"]
    S4 --> S5["5단계: 사후 점검\n• 버전 재스캔\n• IoC 침해 흔적 역추적"]
```

1. **네트워크 및 보안 장비(Fortinet 등) 원격 코드 실행(RCE) 취약점 패치:**
   * 외부 인터넷 접점에 노출된 장비의 펌웨어 최신화가 시급합니다.
   * 관리자 콘솔은 절대 공인망에 노출하지 말고, 사내 전용 VPN 또는 관리망 IP 화이트리스트로만 접근을 통제해야 합니다.
2. **PC 보안 인증 S/W(AnySign 등) 구버전 취약점 클리닝:**
   * 사내 엔드포인트 임직원 단말에 과거 설치된 구버전 잔존 모듈을 전수 점검하고 최신 버전으로 업데이트하거나 불필요한 모듈을 제거할 것을 강력히 권고합니다.

---

## 📝 9기 1주차를 마치며

클라우드 시큐리티 9기 멘티 여러분, 첫 주차 여정은 어떠셨나요?

숲을 보는 거시적 시야(**기업 규모별 전략, 제로 트러스트, FinOps/DevSecOps 트렌드**)와 나무를 관찰하는 미시적 역량(**네트워크 CIDR 설계, AWS 핵심 컴포넌트, SSM 무포트 접속**)을 균형 있게 다루며 엔지니어로서의 시야를 넓히는 시간이 되셨기를 바랍니다.

다음 주부터는 **직접 안전한 AWS 네트워크 인프라를 구축하고 세부 보안 정책을 코드로 적용해보는 본격적인 핸즈온 실습**이 펼쳐집니다. 이번 주차 핵심 이론을 꼭 복습해 주시고, 2주차 수업에서 더욱 열정적인 모습으로 뵙겠습니다!

궁금한 점이나 실습 관련 질문은 언제든 디스코드/댓글로 남겨주세요. 감사합니다! 🙌

---

## 🎨 부록: draw.io 다이어그램 편집 가이드

본 포스팅에 수록된 모든 다이어그램은 오픈소스 다이어그램 도구인 [draw.io (diagrams.net)](https://app.diagrams.net/)에서 직접 열어 수정 및 내보내기(PNG/SVG/PDF)가 가능하도록 제작되었습니다.

### 📁 제공 파일 목록
* `00_cloud_security_week1_all_in_one.drawio`: 전 챕터 다이어그램이 6개 탭으로 통합된 마스터 파일
* `01_onpremise_vs_cloud_network.drawio`: 온프레미스 vs 클라우드 네트워크 및 CIDR 설계
* `02_csp_comparison_matrix.drawio`: AWS vs Azure vs GCP 3사 비교 매트릭스
* `03_security_immunity_and_scale.drawio`: 인체 면역 비유 및 기업 규모별 보안 로드맵
* `04_devsecops_and_cnapp_architecture.drawio`: DevSecOps Shift-Left & CNAPP 3대 축
* `05_aws_vpc_ssm_secure_architecture.drawio`: AWS 안전한 VPC 인프라 & SSM Session Manager 접속
* `06_security_patch_response_flow.drawio`: 긴급 보안 취약점 대응 5단계 프로세스

### 🛠️ 사용 방법
1. [draw.io 웹사이트](https://app.diagrams.net/)에 접속합니다.
2. 상단 메뉴에서 **파일 (File) ➔ 열기 (Open from) ➔ 기기 (Device)**를 선택합니다.
3. 다운로드한 `.drawio` 파일을 업로드하면 자유롭게 텍스트 및 레이아웃을 수정하여 나만의 아키텍처 다이어그램으로 활용할 수 있습니다.
