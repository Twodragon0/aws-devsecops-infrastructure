# 클라우드 시큐리티 9기 3주차: AWS 보안 점검과 FinOps를 한 장의 운영표로 연결하기

> **작성자:** Twodragon<br>
> **카테고리:** 클라우드 시큐리티 / DevSecOps<br>
> **태그:** `#클라우드시큐리티9기` `#AWS보안` `#FinOps` `#SecurityHubCSPM` `#Prowler` `#AWSConfig` `#AmazonInspector` `#CloudFormation` `#Terraform`

안녕하세요, **Twodragon**입니다. 😃

2주차에는 VPC·IAM·S3·GuardDuty로 **요청과 데이터가 지나는 경로**를 그렸습니다. 3주차에는 그 그림을 운영표로 바꿔 보겠습니다. 핵심 질문은 두 가지입니다. **“이 구성이 안전하다는 근거는 어디에 있는가?”** 그리고 **“그 근거를 수집·보관하고 서비스를 운영하는 비용은 누가 확인하는가?”**

실제 계정의 서비스 활성화 상태, 권한, 리전과 요금은 실습 전에 확인하세요. 아래의 콘솔 점검은 가능한 한 **기존 설정을 읽는 방식**으로 진행하며, 새로운 보안 서비스나 로그 수집을 켜기 전에 비용과 보존 기간을 먼저 정합니다. [Cost Explorer 최초 활성화](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-enable.html) 또는 [Billing and Cost Management 콘솔 첫 방문](https://aws.amazon.com/aws-cost-management/billing-and-cost-management-console-home/faqs/)은 비용 데이터 처리를 시작하고, 계정 유형과 기존 설정에 따라 Cost Anomaly Detection 기본 모니터·알림을 구성할 수 있습니다. 실습 전에 기존 활성화 상태와 알림 수신 설정을 확인하세요.

## 📌 이번 주의 결과물

1. **보안 점검표:** 주체·자원·탐지·로그별 설정, 근거, 담당자를 기록한다.
2. **비용 점검표:** 서비스·계정·태그별 비용과 이상 징후를 확인한다.
3. **변경 기록:** 보안 개선이 비용·가용성에 미치는 영향을 적고 재검증한다.

> 보안 점수나 예상 절감액 하나로 결론을 내리지 않습니다. **확인한 설정과 측정 기간, 미확인 항목**을 함께 남기는 것이 이번 주의 목표입니다.

## 1. AWS 보안: 설정에서 증거까지 🔐

2주차 구성도를 다시 펼쳐 놓고, 인터넷 → ALB → 애플리케이션 → S3/DB와 운영자 → Session Manager 경로를 따라가 봅시다. 각 경로에서 “누가 접근할 수 있는가”, “무슨 일이 있었는가”, “이상을 누가 검토하는가”를 분리하면 보안 도구의 역할이 명확해집니다.

![IAM·Access Analyzer, CloudTrail, Config·Security Hub CSPM·Prowler·Inspector·GuardDuty의 접근·활동·구성·취약점 근거를 구분한 AWS 보안 증거 지도](./images/01_security_evidence_map.png)

| 질문 | AWS에서 확인할 곳 | 남길 근거 | 주의할 점 |
| :--- | :--- | :--- | :--- |
| 누가 어떤 자원에 접근할 수 있나? | IAM 역할·정책, IAM Access Analyzer | 권한 범위, 외부 공유 Finding, 검토 담당자 | Finding은 **가능한 접근 경로**를 뜻하며 실제 접근 사건의 증거는 아니다. |
| 어떤 API 작업이 있었나? | CloudTrail Event history | 사건 시각, 주체, API 작업, 리전 | Event history는 리전별 **최근 90일의 관리 이벤트**다. 장기 보관이나 데이터 이벤트는 별도 구성이 필요하다. |
| 설정이 기준을 벗어났나? | AWS Config, Security Hub CSPM, Prowler | 적용한 기준·검사 도구·시각, Finding 상태 | 도구별 검사 범위와 계정·리전을 맞춰 비교한다. |
| 워크로드에 알려진 취약점이 있나? | Amazon Inspector | 자원·패키지·취약점 ID·심각도·탐지 시각 | Finding만으로 악용 사실을 단정하지 않는다. |
| 의심 활동이 탐지됐나? | GuardDuty | Finding 유형, 영향 자원, 조사·종결 기록 | Finding은 조사 출발점이다. 자동 격리 전에 오탐과 서비스 영향을 검토한다. |
| 데이터 공개·복구 상태는? | S3 Block Public Access, 버전 관리, 백업 | 버킷 설정, 접근 정책, 복구 시험 결과 | 접근 차단과 백업은 서로 다른 통제다. |

[IAM Access Analyzer Finding](https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-findings.html)은 외부·내부·미사용 접근으로 나뉩니다. 외부·내부 접근 Finding은 정책상 가능한 접근을 분석하고, 미사용 접근 Finding은 IAM 역할·사용자·권한의 사용 이력을 분석합니다. 외부 접근 Finding은 실제 사용 기록을 뜻하지 않으므로 CloudTrail 등 활동 기록과 함께 조사해야 합니다. 외부 접근 분석과 내부·미사용 접근 분석은 [과금 조건도 다릅니다](https://aws.amazon.com/iam/access-analyzer/pricing/).

[CloudTrail Event history](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/how-cloudtrail-works.html)는 최근 90일의 관리 이벤트를 조회할 수 있습니다. S3 객체 수준의 읽기·쓰기처럼 **데이터 이벤트**가 필요한 경우에는 기록 범위와 비용을 별도로 설계하세요. Session Manager의 세션 시작 같은 API 기록과 셸 명령 내용도 다릅니다. 셸 내용은 CloudWatch Logs 또는 S3로 [세션 로깅을 따로 설정](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-logging.html)해야 하며, SSH·포트 포워딩 세션 내용은 기록되지 않습니다.

[Security Hub CSPM](https://docs.aws.amazon.com/securityhub/latest/userguide/what-is-securityhub.html)은 보안 기준에 맞춘 통제 검사와 Finding을 모아 보여줍니다. 이것은 **선택한 기준과 수집 범위 안의 점검 결과**입니다. 모든 AWS 자원의 안전성이나 ISMS-P 인증 충족을 자동으로 보증하지 않습니다. 실제 감사에서는 조직의 정책, 담당자, 변경·사고 기록과 예외 처리 근거도 필요합니다.

### Security Hub CSPM과 Prowler를 함께 읽는 법

**Security Hub CSPM**은 활성화한 보안 표준의 **Control(검사 항목)**을 평가하고 **Finding(검사 결과)**을 모아 보여줍니다. **Prowler**는 별도로 실행하는 보안 점검 도구로, 자체 검사 결과를 CSV·OCSF JSON·HTML로 저장하거나 설정에 따라 [Security Hub에 ASFF 형식으로 전송](https://docs.prowler.com/user-guide/providers/aws/securityhub)할 수 있습니다. Prowler가 보낸 Finding은 **Prowler 검사 결과**이며 Security Hub CSPM이 직접 수행한 통제 검사가 아닙니다.

| 구분 | Security Hub CSPM | Prowler |
| :--- | :--- | :--- |
| 시작점 | AWS 계정·리전에서 서비스와 표준·통제 활성화 | 허가된 자격 증명으로 대상 계정·리전의 스캔 실행 |
| 주된 결과 | 활성화된 통제 검사와 수집된 서비스·파트너 Finding | 실행 시점의 검사 결과와 로컬 보고서; 선택 시 Security Hub로 전송 |
| 확인할 범위 | 표준, 통제, 리전·계정, AWS Config 기록 범위 | 실행 버전, 검사 항목, 리전·계정, 스캔 시각 |
| 운영 질문 | 누가 Finding을 분류·예외 처리하고 재평가하는가? | 누가 실행 주기·출력 보관·재스캔을 관리하는가? |
| 비용 질문 | 검사·Finding 수집·자동화 규칙과 관련 서비스 비용 | 실행 환경·보고서 보관·전송한 Finding 및 대상 AWS 서비스 비용 |

AWS Config는 Security Hub CSPM의 **리소스 기반 통제 검사 범위**에 영향을 줍니다. 현재 AWS 문서에 따르면 CSPM을 단독으로 사용하는 경우 계정·리전에서 Config 기록을 구성해야 하며, 별도 서비스인 Security Hub와 함께 활성화하는 구성에서는 CSPM용 서비스 연결 recorder를 자동 관리할 수 있습니다. 따라서 `WARNING`이나 기록되지 않은 자원을 `PASS`로 해석하면 안 됩니다. [AWS CSPM 사전 요구 사항](https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-setup-prereqs.html)

Prowler와 Security Hub CSPM을 비교할 때는 **Finding 개수보다 같은 자원·리전·검사 의도·관찰 시각**을 먼저 맞춥니다. 두 도구의 규칙과 평가 시점이 다를 수 있어 결과가 일치하지 않는다고 즉시 한쪽을 오탐으로 처리하지 않습니다. 정책 변경 이력은 CloudTrail에서, 실제 객체 접근은 이미 수집된 데이터 이벤트 등에서 따로 확인합니다.

> **ISMS-P 연결:** Security Hub·Prowler의 통제 결과는 기술 점검 근거가 될 수 있지만, [ISMS-P 인증](https://isms.kisa.or.kr/sysm/intro/selectSysmCertDetail.do)은 조직의 관리·보호 조치와 운영 활동까지 심사합니다. 도구의 PASS나 프레임워크 매핑을 인증 취득으로 표현하지 않습니다.

#### 실습: 같은 S3 자원을 두 도구에서 대조하기

1. 이미 활성화된 Security Hub CSPM에서 **S3 관련 Control Finding** 하나를 고르고, 표준·통제 ID·계정·리전·자원 ID·검사 시각·상태를 기록합니다. Finding이 없다면 `미설정`, `기록 범위 밖`, `해당 항목 없음`을 구분합니다.
2. Prowler를 실행할 권한이 있는 실습 계정이라면 **같은 계정·리전**을 대상으로 스캔하고, 보고서에서 같은 S3 자원의 검사 ID·상태·시각을 찾습니다. Prowler를 사용할 수 없는 환경에서는 실행 결과를 꾸며 쓰지 않고 이 단계를 `미실행`으로 남깁니다.
3. 두 결과의 차이를 버킷 정책·Public Access Block·수집 범위·평가 시각으로 설명합니다. **FAIL은 설정상의 위험 신호**, PASS는 그 검사의 통과 결과입니다. 어느 쪽도 실제 무단 접근의 단독 증거는 아닙니다.
4. 변경이 필요하면 CloudFormation·Terraform 원본과 Change Set·plan을 검토하고 승인 후 배포합니다. 두 도구를 다시 확인하고, 정상 요청·비용 영향도 기록합니다.

Prowler 결과를 Security Hub로 모으려면 대상 **리전마다 서비스와 Prowler 파트너의 Finding 수신을 준비**해야 합니다. 공식 문서의 `prowler aws --security-hub`는 Finding을 전송합니다. `--send-sh-only-fails`는 로컬 결과는 유지하면서 FAIL만 전송하므로, 수정 후에는 **재스캔과 기존 Finding 상태 확인**을 별도로 수행하세요. 연동을 켜기 전에 권한과 [Security Hub CSPM 요금](https://aws.amazon.com/security-hub/cspm/pricing/)의 검사·Finding 수집·규칙 평가 항목을 확인합니다. [AWS Prowler 파트너 안내](https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-partner-providers.html) · [Prowler 공식 연동 가이드](https://docs.prowler.com/user-guide/providers/aws/securityhub)

### Config·Inspector까지 연결한 조사 실습

네 도구를 한 화면에서 보더라도 **각각 답하는 질문은 다릅니다.** Config는 기록된 자원의 구성 상태·변경 이력을, Security Hub CSPM은 활성화한 통제와 수집된 Finding을, Prowler는 실행 시점의 독립 점검 결과를, Inspector는 EC2·ECR·Lambda 등 지원 대상의 취약점 Finding을 제공합니다. Inspector와 Security Hub CSPM을 활성화하면 Inspector Finding을 Security Hub에서 함께 볼 수 있지만, **제품 출처는 Inspector**로 구분해야 합니다. Config가 Inspector 스캔의 선행 조건인 것은 아닙니다. [Inspector 연동](https://docs.aws.amazon.com/inspector/latest/user/securityhub-integration.html) · [Inspector Finding 유형](https://docs.aws.amazon.com/inspector/latest/user/findings-types.html)

| 조사 질문 | 먼저 볼 근거 | 해석할 때의 한계 |
| :--- | :--- | :--- |
| EC2 패키지에 알려진 취약점이 있나? | Inspector 패키지 취약점 Finding의 자원·취약점 ID·패키지·버전·심각도·시각 | 취약점 발견은 악용 증거가 아니다. 네트워크 도달성 Finding은 별도 유형으로 확인한다. |
| 자원 구성이 언제 바뀌었나? | Config의 자원 구성 기록·타임라인 | 미기록 자원·기간은 판단할 수 없다. API 호출 주체는 CloudTrail에서 확인한다. |
| 활성화된 보안 기준에서 어떤 통제가 실패했나? | Security Hub CSPM의 표준·Control Finding·원본 제품 | 수집된 Inspector·Prowler Finding을 CSPM 자체 Control 평가와 혼동하지 않는다. |
| 독립 스캔에서도 문제가 보이나? | Prowler 검사 ID·자원 ID·리전·스캔 시각·보고서 | 검사 규칙·시점이 다르면 결과가 달라질 수 있다. |

**강의 실습: 한 자원의 조사 카드 작성**

1. 이미 활성화된 Inspector에서 **EC2 패키지 취약점 Finding**이 있는 인스턴스 하나를 고릅니다. 없으면 [Inspector Finding 필드 설명](https://docs.aws.amazon.com/inspector/latest/user/findings-understanding.html)을 바탕으로 `모의 사례`라고 표시하고 진행합니다. 취약한 자원을 새로 배포하지 않습니다.
2. 계정·리전·자원 ID를 고정하고 **Inspector Finding ID, 취약점 ID, 영향받는 패키지·버전, 심각도, 첫 탐지·마지막 관찰 시각**을 기록합니다. 실제 악용·인터넷 노출 여부는 별도 근거로 확인합니다.
3. Config 타임라인에서 **해당 EC2 인스턴스와 관련 보안 그룹의 구성 변경**을 찾고, CloudTrail에서 변경 API와 호출 주체를 대조합니다. Config 구성 기록은 패키지 업데이트 자체의 증거가 아닙니다. 기록이 없으면 `미기록`으로 표시합니다. [Config 자원 타임라인](https://docs.aws.amazon.com/config/latest/developerguide/view-manage-resource-console.html)
4. Security Hub에서 해당 자원 Finding의 **제품 출처**가 Inspector인지 CSPM Control인지 구분합니다. Prowler 보고서에서는 같은 자원의 **설정·노출 관련 검사**를 찾습니다. Prowler 설정 점검과 Inspector 패키지 CVE를 일대일로 대응시키지 않습니다. 결과가 없으면 `검사 범위 밖`과 `미실행`을 구분합니다.
5. 자산 중요도·노출 경로·영향받는 버전·업무 영향을 근거로 우선순위를 정합니다. 승인된 패키지·이미지·구성 변경을 Change Set 또는 Terraform plan으로 검토한 뒤 배포하고, Inspector 재평가·CSPM/Prowler 재점검·정상 동작·비용을 기록합니다. `SUPPRESSED`나 `CLOSED`만으로 수정 완료라고 쓰지 말고 검사 범위·수정 버전·최근 관찰 시각을 확인합니다.

![Config 구성 변경과 Inspector 취약점 Finding을 Security Hub에서 분류하고 Prowler로 교차 점검하는 조사 시퀀스](./images/05_inspector_vulnerability_sequence.png)

> **운영·비용 경계:** 이 실습은 네 도구를 새로 켜지 않습니다. 계정·리전별 활성화, Config 기록 범위, Inspector 스캔 대상, Security Hub Finding 수집, Prowler 실행·보관 주기를 먼저 확인하세요. 활성화나 수집 확대는 담당자 승인과 요금 검토 후 진행합니다.

Inspector 비용은 **EC2 검사 대상과 시간, ECR 최초·재검사 수, Lambda 표준·코드 검사 범위**에 따라 달라집니다. 에이전트리스 EC2 검사에서는 EBS 스냅샷 저장 비용도 확인합니다. 사용 리전의 [Inspector 요금표](https://aws.amazon.com/inspector/pricing/)와 실제 활성화 범위로 산정하세요. 별도 기능인 **Inspector Code Security의 Finding은 이 Security Hub 연동 범위에 포함되지 않습니다**. [Inspector 연동 범위](https://docs.aws.amazon.com/inspector/latest/user/securityhub-integration.html)

> **실습 질문:** 공개 S3 버킷을 의심한다면 “접근 정책이 공개를 허용하는가”, “실제 객체 접근 기록이 있는가”, “업무상 공개가 승인됐는가”를 각각 어떤 자료로 확인할까요?

## 2. Finding을 운영 작업으로 바꾸기 🛡️

보안 알림이 많아질수록 모든 Finding을 같은 긴급도로 처리하면 중요한 사건을 놓치기 쉽습니다. 예를 들어 GuardDuty Finding을 받으면 다음 순서로 기록합니다.

1. **범위 확인:** 계정·리전·자원·발생 시각과 영향받는 서비스의 소유자를 적습니다.
2. **근거 대조:** 관련 CloudTrail 이벤트, 네트워크·애플리케이션 로그, IAM 정책과 변경 이력을 확인합니다. 필요한 로그가 없다면 그 공백도 기록합니다.
3. **대응 결정:** 실제 위험과 오탐 가능성, 격리 시 서비스 영향을 평가하고 변경 승인자를 지정합니다.
4. **재검증:** 권한 또는 네트워크 설정을 수정했다면 Finding 상태뿐 아니라 정상 요청·운영 접속이 계속되는지도 확인합니다.

[GuardDuty 샘플 Finding](https://docs.aws.amazon.com/guardduty/latest/ug/sample_findings.html)은 실제 공격을 만들지 않고 알림 전달 경로를 연습할 때 사용할 수 있습니다. 샘플과 실제 사고는 조사·종결 기록에서 구분하세요. 자동화는 처음에는 **알림과 티켓 생성**에 적용하고, 격리·권한 회수 같은 영향이 큰 조치는 별도 조건을 정합니다.

### 따라 해보기: S3 외부 공유 의심 Finding

다음은 **이미 활성화된 서비스와 기존 자원만 조회**하는 예시입니다. Finding이 없는 계정에서는 아래 순서와 기록 항목을 2주차 가상 구성도에 적용하세요. 학습을 위해 버킷을 공개하거나 정책을 변경하지 않습니다.

![운영자가 Access Analyzer Finding과 S3 설정·CloudTrail 변경 이력을 대조하고 담당자 승인 후 변경·재검증하는 10단계 시퀀스](./images/02_s3_investigation_sequence.png)

1. IAM 콘솔의 **Access Analyzer → 외부 접근 Finding**에서 S3 버킷 관련 항목 하나를 고릅니다. 분석기의 신뢰 범위가 계정인지 조직인지, Finding의 자원·외부 주체·허용된 작업·상태·조회 시각을 적습니다.
2. 같은 버킷의 **S3 → Permissions**에서 Block Public Access와 버킷 정책을 읽습니다. 외부 계정과 공유되는 항목이 곧 인터넷 전체 공개를 뜻하지는 않습니다. 정책의 주체와 조건을 Finding과 대조합니다.
3. **CloudTrail → Event history**에서 해당 계정·리전과 최대 90일 기간을 지정하고, `Event name`을 `PutBucketPolicy`로 필터링해 정책 변경 이력을 찾습니다. Event history는 관리 이벤트만 보여줍니다. 객체를 실제로 읽었는지는 **기존에 수집된 S3 데이터 이벤트** 등 별도 근거가 있어야 판단할 수 있습니다. 기록이 없다는 이유만으로 접근이 없었다고 결론 내리지 않습니다. [CloudTrail 데이터 이벤트](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html)
4. 결과를 **정책상 접근 가능 / 실제 사용 확인 / 업무상 승인**의 세 칸으로 나눠 기록하고 담당자에게 검토를 요청합니다. 세 칸 중 하나라도 근거가 없으면 `미확인`으로 남깁니다.

이 사례에서 객체 접근 기록을 새로 켜야 한다면 먼저 버킷 범위와 수집할 작업, 예상 이벤트 수, 보존 기간을 정합니다. CloudTrail 데이터 이벤트는 기본 기록 범위에 포함되지 않으며 추가 비용이 발생할 수 있습니다.

## 3. FinOps: 보안 운영의 비용을 설명하기 💰

FinOps는 비용을 무작정 줄이는 작업이 아닙니다. **어떤 워크로드가 왜 비용을 쓰는지 보이게 하고**, 보안·가용성 요구를 유지하면서 낭비를 찾는 운영 과정입니다. 이번 주에는 2주차에 그린 NAT·엔드포인트·GPU 경로를 실제 비용 항목과 연결합니다.

| 비용 질문 | 확인할 도구·항목 | 판단 전에 확인할 조건 |
| :--- | :--- | :--- |
| 어느 서비스·계정이 증가했나? | Cost Explorer의 서비스·계정별 추세 | 날짜 범위, 리전, 크레딧·환불 및 데이터 갱신 시차 |
| 어느 팀·환경의 비용인가? | 비용 할당 태그(`Project`, `Environment`, `Owner` 등) | 리소스에 태그를 붙인 뒤 Billing에서 해당 **태그 키를 활성화**했는가 |
| 예상보다 빨리 늘었나? | AWS Budgets 알림, Cost Anomaly Detection | 임계값·수신자·조사 담당자와 실제 사용량 |
| 어떤 자원을 조정할 수 있나? | Cost Optimization Hub, Compute Optimizer | 추천의 근거·성능·가용성·변경 후 비용 |
| 네트워크 비용은 어디서 생기나? | NAT 사용 시간·처리량, AZ 간 전송, 엔드포인트 | 실제 트래픽 경로와 리전별 요금 |
| 보안 점검·로그 비용은 적절한가? | CloudTrail 추가 기록, Config·Security Hub CSPM·Inspector·GuardDuty, Prowler 실행·결과 보관, CloudWatch Logs·S3 | 검사·Finding 수집·스캔 대상·주기, 로그량·보존 기간, 조사 요구 |

[비용 할당 태그](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/activating-tags.html)는 리소스에 붙이기만 해서는 청구 분석에 나타나지 않습니다. Billing에서 태그 키를 활성화하고 반영 시간을 기다려야 합니다. [Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-enable.html)의 비용 데이터도 적어도 24시간 주기로 갱신되므로, 방금 한 변경의 절감 효과를 즉시 단정하지 마세요.

예산 알림은 **지출 상한선이 아닙니다**. 자동 조치가 필요하면 [AWS Budgets Actions](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-action-review.html)의 동작과 승인 방식을 별도로 설계해야 합니다. 실습에서는 먼저 알림 수신자와 자원 종료 절차를 확인합니다.

### 보안과 비용을 함께 보는 네트워크 예시

![프라이빗 EC2에서 NAT Gateway·인터넷 게이트웨이를 거쳐 S3로 가는 경로와 S3 Gateway Endpoint 경로의 비용 발생 지점 비교](./images/03_finops_network_cost_paths.png)

프라이빗 EC2가 같은 리전의 S3에 자주 접근한다고 가정해 봅시다. 요청이 NAT Gateway와 인터넷 게이트웨이(IGW)를 거치는지 먼저 확인하고, S3 **Gateway VPC Endpoint**로 보낼 수 있는 경로를 검토합니다. [AWS 문서](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)에 따르면 Gateway Endpoint 자체에는 추가 사용 요금이 없으며, IGW나 NAT 없이 S3와 DynamoDB로 연결할 수 있습니다. 다만 **S3 자체 요금, 요청량, 기존 NAT의 다른 트래픽과 실제 라우팅**을 함께 보아야 절감액을 계산할 수 있습니다.

숫자를 넣을 때는 [AWS NAT 요금 설명](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html)을 따라 항목을 분리합니다.

```text
월 NAT 관련 비용 추정
= NAT 가동 시간 × 해당 리전의 시간 단가
+ NAT 처리 데이터량(GB) × 해당 리전의 처리 단가
+ 적용되는 데이터 전송 요금
```

S3 요청 일부를 Gateway Endpoint로 옮겨도 **NAT가 다른 트래픽 때문에 계속 켜져 있다면 NAT 시간 요금은 그대로 남습니다.** 따라서 `전환 전후 NAT 처리량`, `NAT 가동 시간`, `AZ 간 전송량`, `S3 요청량`을 같은 기간으로 비교하세요. 로그 비용도 **수집량·저장량·보존 기간**을 따로 보고, 수집을 줄이기 전에 사고 조사에 필요한 근거가 남는지 확인합니다.

보안 통제를 켜거나 끄는 변경에는 **보호 효과, 비용, 조사 가능성**을 한 줄씩 함께 기록하세요.

## 4. CloudFormation·Terraform: 배포 전부터 보안과 비용을 검토하기 🧱

콘솔에서 발견한 문제를 고쳤다면 같은 설정을 코드에도 반영해야 다음 배포에서 되돌아가지 않습니다. **CloudFormation 템플릿**과 **Terraform 구성**을 검토할 때는 문법 검사만으로 끝내지 말고, 생성·변경·삭제될 자원과 비용 요인을 함께 읽습니다.

![CloudFormation Change Set 또는 Terraform plan 미리보기부터 보안·비용 검토, 승인된 실행, 운영 증거 재검증까지의 흐름](./images/04_iac_security_cost_gate.png)

| 단계 | CloudFormation | Terraform | 공통 검토 질문 |
| :--- | :--- | :--- | :--- |
| 작성 | 템플릿의 리소스·파라미터·태그 확인 | 구성 파일의 리소스·변수·태그 확인 | S3 공개 접근, IAM `*`, 암호화·로그, `Project`·`Environment` 태그가 의도대로인가? |
| 배포 전 | [Change Set](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-cfn-updating-stacks-changesets.html)의 추가·수정·교체·삭제 확인 | [`terraform plan`](https://developer.hashicorp.com/terraform/cli/commands/plan)의 추가·수정·삭제 확인 | NAT·GPU·로그 수집 같은 지속 과금 자원이 생기거나 교체되는가? |
| 승인·실행 | 검토한 Change Set을 승인 후 실행 | 검토한 plan을 승인 후 적용 | 변경 창, 담당자, 롤백·복구 방법이 정해졌는가? |
| 배포 후 | 실제 설정과 CloudFormation drift 확인 | 실제 설정과 Terraform state·다음 plan 확인 | 운영 환경의 권한·라우팅·태그와 비용 추세가 예상과 같은가? |

Change Set과 `terraform plan`은 **예상 변경을 보여주는 검토 자료**이지 배포 성공이나 비용 절감의 보증서가 아닙니다. CloudFormation의 [drift detection](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-cfn-stack-drift.html)도 지원 자원과 템플릿에 명시한 속성 범위에서 작동합니다. `terraform validate`는 구성의 문법·내적 일관성을 점검하지만 [원격 서비스 상태를 검증하지는 않습니다](https://developer.hashicorp.com/terraform/cli/commands/validate). Terraform state와 저장된 plan에는 민감한 값이 들어갈 수 있으므로 [Git에 올리거나 공개 게시물에 첨부하지 마세요](https://developer.hashicorp.com/terraform/language/manage-sensitive-data).

아래 두 예시는 **같은 검토 의도**를 표현합니다. S3 버킷의 퍼블릭 접근 차단과 비용 할당용 태그를 코드에 명시합니다. 실습 계정에 바로 배포할 완성형 스택·모듈은 아닙니다.

**CloudFormation YAML 예시**

```yaml
AWSTemplateFormatVersion: '2010-09-09'
Resources:
  StudyBucket:
    Type: AWS::S3::Bucket
    Properties:
      PublicAccessBlockConfiguration:
        BlockPublicAcls: true
        BlockPublicPolicy: true
        IgnorePublicAcls: true
        RestrictPublicBuckets: true
      Tags:
        - Key: Project
          Value: CloudSecurity9
        - Key: Environment
          Value: Training
```

**Terraform HCL 예시**

```hcl
resource "aws_s3_bucket" "study" {
  tags = {
    Project     = "CloudSecurity9"
    Environment = "Training"
  }
}

resource "aws_s3_bucket_public_access_block" "study" {
  bucket                  = aws_s3_bucket.study.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
```

[CloudFormation S3 리소스](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-s3-bucket.html)와 [Terraform AWS Provider 리소스](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket_public_access_block)를 참고해 속성을 확인하세요. 이 예시는 계정 수준의 S3 설정, 버킷 정책, 데이터 보존·암호화 요구를 대신하지 않습니다. `Project`·`Environment`를 비용 보고에 쓰려면 앞 절처럼 Billing에서 태그 키를 활성화해야 합니다.

## 5. 실습: 보안·비용 운영표 만들기 🛠️

기존 AWS 계정에 읽기 권한이 있다면 아래 순서로 진행합니다. 서비스가 비활성화돼 있으면 활성화하지 않고 `미설정`으로 기록해도 됩니다. **Billing 콘솔 첫 방문이나 Cost Explorer 최초 실행은 자동 설정을 시작할 수 있으므로** 실습에서는 이미 활성화된 계정에서만 조회합니다. 실제 계정이 없다면 2주차 구성도를 가상 환경으로 삼아 표를 채웁니다.

| 점검 대상 | 현재 관찰 결과 | 근거 위치·기간 | 담당자 | 다음 조치와 비용 영향 |
| :--- | :--- | :--- | :--- | :--- |
| IAM 외부 공유 | 예: 확인 필요 | Access Analyzer, 계정·리전·조회 시각 | 지정 | 공개 필요성 검토; 분석 유형별 과금 확인 |
| CloudTrail 기록 | 예: Event history 확인 | 조회 리전·90일 범위 | 지정 | 장기 보관 필요성·예상 로그량 확인 |
| GuardDuty 알림 | 예: 비활성 / 활성 | 계정·리전·설정 화면 | 지정 | 활성화 전 범위·요금 확인 |
| Config·CSPM·Inspector·Prowler 조사 | 예: 기록·활성·미설정·미실행 구분 | 같은 EC2의 구성 변경·제품별 Finding·검사 ID, 계정·리전·시각 | 지정 | 출처별 결과 대조; 재검사·Finding 수집 비용 확인 |
| 서비스별 비용 | 예: EC2·NAT 추세 확인 | Cost Explorer, 날짜 범위 | 지정 | 비용 증가 원인과 성능 영향 확인 |
| 예산 알림 | 예: 수신자 미지정 | Budgets 설정 화면 | 지정 | 알림 수신자 지정, 실습 자원 종료 |

1. **관찰:** 표의 `현재 관찰 결과`에는 화면에서 실제 확인한 사실만 적습니다. 권한 부족과 서비스 비활성화는 구분합니다.
2. **우선순위:** 외부 노출·장기 미사용 권한·비용 급증 중 영향이 큰 항목 하나를 고릅니다.
3. **변경안:** 설정 변경 전 예상 보안 효과, 월간 비용 영향, 되돌리는 방법을 적습니다.
4. **재검증:** 변경 후 같은 화면·기간 기준으로 상태를 비교하고, 정상 서비스가 유지되는지 확인합니다.

### 변경 전후에 같은 기준으로 비교하기

이미 Cost Explorer가 켜진 계정이라면, 예를 들어 **직전 완료된 14일**과 **그 앞의 완료된 14일**을 같은 계정·리전·서비스 범위로 비교합니다. 먼저 [`Group by: Service`](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-modify.html)로 증가한 서비스를 찾고, 해당 서비스에서 [`Usage type` 필터](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-filtering.html)로 사용 시간·처리량 등 원인을 좁힙니다. 보안 Finding은 같은 기간의 **자원 수·심각도·처리 상태**로 확인합니다. 두 기간의 사용량이나 서비스 규모가 다르면 비용 차이를 변경 효과로 단정하지 않습니다. 변경 직후에는 Cost Explorer의 갱신 시차 때문에 며칠 뒤 다시 확인해야 합니다.

| 변경안 기록 예시 | 변경 전 근거 | 변경 후 확인할 값 | 중단·되돌림 조건 |
| :--- | :--- | :--- | :--- |
| S3 요청에 Gateway Endpoint 경로 검토 | NAT 처리량, S3 요청 경로, 월 비용 항목 | 실제 라우팅, NAT 처리량, S3 요청 성공률, 총 비용 | 요청 실패·접근 정책 오류 시 기존 경로 복구 |
| S3 데이터 이벤트 수집 범위 검토 | 조사에 필요한 이벤트와 현재 공백 | 대상 버킷·이벤트 수, 로그 저장량, 조사 가능성 | 예상보다 큰 로그량 또는 필수 이벤트 누락 시 선택자 재검토 |

> ✅ **완료 기준:** 담당자와 근거 위치가 없는 체크 표시 대신, 확인한 사실·미확인 이유·다음 조치가 채워진 운영표 한 장을 남깁니다.

## 6. 이번 주 체크리스트 ✅

- [ ] 2주차 아키텍처의 운영자·애플리케이션·데이터 접근 경로를 다시 표시했다.
- [ ] IAM·CloudTrail·Security Hub CSPM·Prowler·GuardDuty가 각각 무엇을 증명하고 무엇을 증명하지 못하는지 설명했다.
- [ ] 같은 S3 자원의 CSPM Control Finding과 Prowler 검사 결과를 계정·리전·시각 기준으로 대조했다.
- [ ] Inspector 취약점 Finding의 출처와 Config 변경 기록, CloudTrail 호출 주체를 구분해 조사 카드를 만들었다.
- [ ] 비용을 서비스·계정·태그와 기간으로 나눠 확인했다.
- [ ] Budgets 알림과 실제 지출 제한을 구분했다.
- [ ] 보안 변경의 효과·비용·가용성 영향을 같은 기록에 남겼다.
- [ ] CloudFormation Change Set 또는 Terraform plan에서 공개 접근·권한·태그·과금 자원을 검토했다.
- [ ] 실습용 자원의 종료 상태와 지속 과금 항목을 확인했다.

7기 3주차에는 [AWS 보안 서비스와 FinOps](https://twodragon.tistory.com/679)를, 8기 3주차에는 [FinOps 아키텍처와 보안 감사](https://twodragon.tistory.com/703)를 다뤘습니다. 이번 9기에는 두 주제를 **설정 → 근거 → 비용 → 재검증**이라는 하나의 운영 흐름으로 묶었습니다. 다음 시간에는 이 표에서 발견한 미확인 항목을 실제 개선 과제로 연결해 보겠습니다. 🙌
