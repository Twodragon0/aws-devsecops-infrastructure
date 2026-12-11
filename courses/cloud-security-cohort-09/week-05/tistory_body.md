안녕하세요, Twodragon입니다.

지난주 개선 과제 중 `W4-002`를 다시 꺼내 보겠습니다. 중요 S3 버킷에서 누가 객체를 읽었는지 조사하려는데, 정작 그 읽기 기록이 남지 않는다는 발견이었죠. 이번에는 운영 계정이 두 개라고 가정해 봅시다. 한 계정에서 로그 중지 요청이 거부됐다는 알림이 왔습니다. 이 알림만 보고 “두 계정 모두 중요한 파일의 열람 기록을 남기고 있다”고 말할 수 있을까요?

답을 내려면 세 가지를 확인해야 합니다. **정책이 어느 계정에 적용되는지, 각 버킷의 읽기 작업을 기록하도록 설정했는지, 그 기록이 조사 담당자에게 실제로 도착했는지**입니다. 이번 수업에서는 이 세 가지 근거를 지난주의 개선 과제 카드 한 장에 담습니다. [9기 4주차 과제와 다음 시간 예고](https://twodragon.tistory.com/715)

온라인 수업은 10시부터 12시까지 진행합니다. 20분씩 다섯 번 집중하고 사이에 5분씩 쉽니다. 처음에는 지난주 카드를 펼치고, 마지막에는 동료가 내 증적을 보고 같은 판정을 내릴 수 있는지 확인합니다.

![5주차 한눈에 보기: 이번 주 질문, 거버넌스 지도·계정 구조·로그 수집·SIEM 탐지·대응·ISMS-P 증적의 여섯 단계, 수업 목표 네 가지와 결과물 W5-001 카드를 정리한 개요도](./images/00_week5_overview.png)

## 지난 네 주가 이번 실습에 어떻게 쓰일까요?

| 가져올 자료 | 이번에 할 일 |
| --- | --- |
| [1주차 네트워크와 신뢰 경계](https://twodragon.tistory.com/712) | 서비스 운영자와 감사 로그 보관 담당자의 경계를 그립니다. |
| [2주차 AWS 아키텍처](https://twodragon.tistory.com/713) | 요청을 보낸 역할, S3 버킷, 로그 목적지를 계정별로 표시합니다. |
| [3주차 보안·FinOps 운영표](https://twodragon.tistory.com/714) | 데이터 이벤트 수집량과 보존 기간을 검토할 담당자를 찾습니다. |
| [4주차 개선 과제와 증적](https://twodragon.tistory.com/715) | 같은 점검 항목도 계정별로 결과가 다를 때 무엇을 완료 처리할지 결정합니다. |

![1주차 네트워크 신뢰 경계, 2주차 AWS 아키텍처, 3주차 보안·FinOps 운영표, 4주차 개선 과제 W4-002가 5주차 Control Tower·SCP 실습에서 각각 어떻게 쓰이는지 보여 주는 흐름도](./images/01_week1_to_5_progression.png)

## 거버넌스 큰 그림: 이번 주는 지도의 어디일까요?

클라우드 보안 거버넌스는 세 질문에 답하는 운영 방식입니다. **누가 기준을 정하고 예외를 승인하는가, 어떤 가드레일로 강제하는가, 지켜지는지 무엇으로 확인하는가.**

[6기](https://twodragon.tistory.com/643)·[7기 5주차](https://twodragon.tistory.com/683)에서는 Okta와 AWS SSO(현 IAM Identity Center)를 제로트러스트 접근(ZTNA)의 출발점으로, [8기 5주차](https://twodragon.tistory.com/706)에서는 Datadog Cloud SIEM을 관제의 축으로 다뤘습니다. 이번에는 그 조각을 한 장의 지도로 묶습니다. 1주차에도 소개한 [QueryPie가 공개한 Zero Trust Framework V4 구성도](https://github.com/querypie/resources/tree/main/QueryPie_Zero_Trust_Framework_V4)를 참고해 층만 남겨 다시 그렸습니다. 제품명은 예시일 뿐 추천이 아닙니다.

![QueryPie Zero Trust Framework V4 구성도를 참고해 단순화한 제로트러스트 거버넌스 지도. 신원, 기기 신뢰, 네트워크 접근, 클라우드 계정 가드레일(이번 주), 자원 접근 통제, 클라우드 보안 상태, SaaS, 엣지, 개발 파이프라인과 이를 증명하는 로그·SIEM 층](./images/08_zero_trust_governance_map.png)

이번 주는 지도의 **클라우드 계정 가드레일** 층입니다. Identity Center가 누가 들어오는지 정한다면, SCP는 관리자 권한으로도 넘을 수 없는 상한을, RCP는 우리 리소스에 접근할 수 있는 범위를 조직 단위로 정합니다. 그 선이 지켜졌는지는 로그·SIEM 층이 증명합니다. NIST SP 800-207의 원칙으로는 7번(상태 정보를 수집해 개선에 사용)이 로그·SIEM 층입니다. 1~2절이 가드레일과 수집 설정, 3절이 계정별 판정, 4~5절이 탐지와 대응입니다. [Okta와 IAM Identity Center 연동](https://docs.aws.amazon.com/singlesignon/latest/userguide/gs-okta.html) · [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final)

## 1. 계정 지도를 먼저 그립니다

주문 서비스와 정산 서비스가 각각 운영 계정 하나를 사용한다고 해 보겠습니다. 두 팀 모두 자기 서비스의 장애를 처리해야 합니다. 다만 사고가 난 뒤에도 보안 담당자가 같은 시각의 감사 기록을 열어볼 수 있어야 합니다. 그래서 두 운영 계정을 같은 조직 단위(OU)로 묶고, 로그 사본은 별도 로그 아카이브 계정에 보관하는 구조를 그립니다. 운영 계정의 권한과 보관 계정의 열람·삭제 권한은 각각 검토합니다.

![멀티 계정 감사 로그 구성도. 외부 IdP와 IAM Identity Center 연동, 관리 계정에서 OU로 SCP·RCP 부착, 조직 추적과 운영 계정 자체 추적이 로그 아카이브 S3로 모이고, S3에서 SNS·SQS를 거쳐 Splunk로, 또 Datadog으로 수집되어 보안 당번에게 경보가 가는 흐름을 번호로 표시](./images/10_multi_account_reference_architecture.png)

AWS Organizations의 OU는 공통 정책을 적용할 계정을 묶습니다. Control Tower는 이 구조 위에 랜딩 존을 구성하고 계정 등록과 통제 적용 상태를 관리합니다. 계정 지도를 볼 때는 OU 이름만 읽지 마세요. **대상 계정이 실제로 어느 OU에 속하는지, Control Tower 관리 범위에 들어 있는지, 원하는 통제가 활성화돼 있는지**까지 표시해 보세요. 새 정산 계정이 누락되면 좋은 정책을 작성해도 그 계정에는 기대한 보호가 닿지 않습니다. [AWS Control Tower 개요](https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html) · [Control Tower 통제](https://docs.aws.amazon.com/controltower/latest/controlreference/controls.html)

![AWS Organizations 루트 아래 관리 계정, 로그 아카이브·감사 계정이 있는 Security OU, 주문·정산 계정이 있는 운영 OU와 SCP 부착 지점, 로그 사본 전달 경로, 계정마다 확인할 항목을 표시한 계정 지도](./images/02_ou_account_map.png)

여기서 통제의 종류를 고르는 기준은 **언제 개입할 것인가**입니다. 운영 역할의 로그 중지 요청을 그 자리에서 거부하려면 예방 통제를 검토합니다. 이미 배포된 자원의 설정이 달라졌는지 찾아내려면 탐지 통제가 맞습니다. 지원되는 자원을 CloudFormation으로 배포하기 전에 속성을 검사하려면 사전 예방 통제(proactive)를 검토합니다. 수업에서 설계하는 SCP는 예방 통제의 원리를 읽기 위한 예시입니다. 실제 도입 시에는 기존 Control Tower 통제와의 중복, 시험 OU의 정상 작업, 문제가 생겼을 때 정책을 되돌릴 담당자부터 확인합니다. [AWS Control Tower 통제 유형](https://docs.aws.amazon.com/controltower/latest/userguide/how-controls-work.html)

![배포 전 사전 예방(CloudFormation Hooks), API 요청 시점 예방(SCP·RCP 등 조직 정책), 배포 후 탐지(AWS Config 규칙) 통제를 개입 시점과 확인할 근거로 비교한 그림](./images/03_control_types_timing.png)

## 2. “추적 변경이 거부된다”와 “읽기 기록이 남는다”를 따로 확인합니다

운영 OU의 일반 관리자 역할이 자기 계정에서 관리하는 추적(trail)에 대해 `cloudtrail:StopLogging`을 호출하는 상황을 생각해 봅시다. 적용되는 서비스 제어 정책(SCP)이 이 작업을 명시적으로 거부하면, 그 역할에 관리자 권한이 있어도 해당 요청은 거부됩니다. 다만 중지만 막으면 추적 삭제(`DeleteTrail`), 목적지 변경(`UpdateTrail`), 이벤트 선택자 변경(`PutEventSelectors`)으로 같은 결과를 낼 수 있습니다. 그래서 수업 예제 정책은 이 네 가지 작업을 함께 거부하고, Control Tower 실행 역할과 비상 접근 역할만 조건으로 예외 처리합니다.

다음은 수업에서 읽는 예제입니다. Control Tower의 필수 통제도 같은 네 작업을 같은 예외 조건으로 막지만 대상은 Control Tower가 만든 `aws-controltower-*` 추적뿐이라(랜딩 존 4.0부터는 이 통제를 새로 배포하지 않습니다), 멤버 계정이 따로 운영하는 추적에는 이런 정책이 별도로 필요합니다. [Control Tower 필수 통제](https://docs.aws.amazon.com/controltower/latest/controlreference/mandatory-controls.html)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyMemberAccountTrailTampering",
      "Effect": "Deny",
      "Action": [
        "cloudtrail:StopLogging",
        "cloudtrail:DeleteTrail",
        "cloudtrail:UpdateTrail",
        "cloudtrail:PutEventSelectors"
      ],
      "Resource": "*",
      "Condition": {
        "ArnNotLike": {
          "aws:PrincipalArn": [
            "arn:aws:iam::*:role/AWSControlTowerExecution",
            "arn:aws:iam::*:role/ExampleSecurityBreakGlass"
          ]
        }
      }
    }
  ]
}
```

로그 버킷 정책과 KMS 키 권한은 별도로 검토합니다. SCP는 멤버 계정 주체가 사용할 수 있는 권한의 상한을 정합니다. 실제 접근 권한은 IAM 정책 등에서 부여합니다. 조직 관리 계정의 주체와 서비스 연결 역할은 이 SCP의 제한을 받지 않습니다. 참고로 관리 계정이 만든 조직 추적(organization trail)은 멤버 계정에서 조회만 할 수 있고 수정·중지할 수 없습니다. [AWS Organizations의 SCP 적용 범위](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)

이제 똑같은 정책이 걸린 두 계정에서 객체를 읽어 봤다고 가정합시다. 한쪽 추적에만 중요 버킷의 S3 객체 데이터 이벤트 선택자가 있다면, 두 계정의 수집 결과는 달라집니다. CloudTrail 추적은 기본값에서 객체 단위 데이터 이벤트를 기록하지 않습니다. 따라서 변경 거부 한 건은 그 요청의 결과를 설명할 뿐입니다. 읽기 기록이 남는다는 것을 입증하려면 대상 버킷과 읽기 작업을 포함한 선택자, 시험 시각, 목적지에 도착한 `GetObject` 기록을 대조해야 합니다. [CloudTrail 데이터 이벤트와 선택자](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html)

![SCP가 거부하는 StopLogging·DeleteTrail·UpdateTrail·PutEventSelectors와 예외 역할, 적용 밖 주체를 왼쪽에, SCP로 증명되지 않는 S3 GetObject 읽기 기록과 선택자·시험 읽기·도착 기록 세 가지 근거를 오른쪽에 둔 비교도](./images/04_scp_blocks_vs_evidence.png)

권한을 검토하다 보면 RCP도 만납니다. SCP를 볼 때는 “어느 멤버 계정의 역할이 요청했나?”, 리소스 제어 정책(RCP)을 볼 때는 “어느 멤버 계정의 지원 리소스에 접근하나?”라고 물어보세요. 가령 외부 주체가 우리 버킷에 접근하는 문제라면 버킷 정책과 함께 리소스 측 제한을 검토해야 합니다. [AWS Organizations의 RCP 적용 범위](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_rcps.html)

![운영 OU의 주문·정산 계정을 예로 SCP는 멤버 계정 IAM 주체의 작업을, RCP는 지원 대상 리소스에 대한 접근을 제한한다는 점을 비교한 그림](./images/07_scp_rcp_scope.png)

## 3. 미니 실습 | 어느 계정의 카드를 닫을 수 있을까요?

다음은 두 운영 계정의 서울 리전에서 얻었다고 가정한 **가상 점검 기록**입니다. 계정마다 중요 버킷과 멤버 계정 소유의 추적이 하나씩 있습니다. 완료 기준은 ‘지정된 중요 버킷의 시험 읽기 한 건을 중앙 보관 위치에서 다시 찾을 수 있다’입니다. 자격 증명 없이 아래 표만으로 판정해 보세요.

| 점검 항목 | 주문 계정 | 정산 계정 |
| --- | --- | --- |
| 운영 역할의 추적 중지·삭제·선택자 변경 요청 | 명시적 SCP 거부 확인 | 명시적 SCP 거부 확인 |
| 중요 버킷 객체 읽기 선택자 | 주문 버킷 포함 | 정산 버킷 누락 |
| 승인된 시험 읽기 | 10:00 KST 성공 | 10:02 KST 성공 |
| 중앙 보관 위치에서 재조회 | 같은 버킷·역할·시험 시각의 GetObject 확인 | 시험 이벤트 미확인 |

**주문 계정만 이번 기준을 충족합니다.** 정산 계정에서도 파일 읽기 자체는 성공했습니다. 확인된 결함은 수집 범위에서 버킷이 빠졌다는 점입니다. 정산팀은 대상 버킷·읽기 작업·예상 이벤트 수를 적어 변경 검토를 요청하고, 승인·반영 후 새 시험 읽기로 전달 여부를 확인합니다. 선택자를 나중에 추가해도 이미 지난 시험의 기록이 소급 생성되지는 않습니다. 두 계정을 한 카드로 관리한다면 정산 계정의 재점검까지 카드를 열어 둡니다.

![운영 계정 추적에서 로그 아카이브 계정, 관제(SIEM), 보안 당번으로 이어지는 로그 흐름과 주문·정산 계정의 가상 점검 기록, 주문 계정 기준 충족과 정산 계정 카드 유지 판정을 정리한 그림](./images/05_log_flow_account_verdict.png)

3주차 운영표도 여기서 쓰입니다. 예를 들어 정산 버킷에서 수집 대상 읽기 작업이 하루 2만 건이라면 30일 추정치는 60만 건입니다. S3로 전달되는 데이터 이벤트 요금이 10만 건당 0.10달러이므로 추적 하나 기준 월 약 0.6달러이고, 리전별 요율은 요금 페이지에서 다시 확인합니다. 중앙 저장소의 보존 비용과 SIEM 전송·분석 비용은 따로 적습니다. 변경 후에는 실제 수집량과 비교합니다. [CloudTrail 요금](https://aws.amazon.com/cloudtrail/pricing/)

## 4. Datadog·Splunk로 같은 경보 만들기

로그가 쌓였다고 누군가 보고 있는 것은 아닙니다. 8기에서 다룬 Datadog Cloud SIEM에 Splunk를 더해, **같은 탐지를 두 도구로 쓰고 같은 판정이 나오는지** 확인합니다. 제품 비교가 아니라 탐지 조건을 글로 고정하는 연습입니다.

Datadog Cloud SIEM은 수집된 CloudTrail 로그에 기본 제공 탐지 규칙을 적용합니다. [Datadog CloudTrail 연동](https://docs.datadoghq.com/integrations/amazon-cloudtrail/) · [Cloud SIEM AWS 설정 가이드](https://docs.datadoghq.com/security/cloud_siem/guide/aws-config-guide-for-cloud-siem/) Splunk Add-on for AWS 문서는 CloudTrail 전용 입력보다 장애에 강하고 성능이 높은 대안으로 SQS-Based S3 입력을 안내합니다. sourcetype은 `aws:cloudtrail`입니다. [CloudTrail 입력](https://splunk.github.io/splunk-add-on-for-amazon-web-services/CloudTrail/) · [SQS-Based S3 입력](https://splunk.github.io/splunk-add-on-for-amazon-web-services/SQS-basedS3/)

![CloudTrail에서 로그 아카이브 S3를 거쳐 Datadog Cloud SIEM과 Splunk Add-on for AWS로 가는 수집 경로, 두 도구의 기본 제공 탐지와 같은 조건을 쓴 Datadog 로그 질의·SPL 예시, 모의 기록 E1로 판정을 맞춰 보는 표](./images/09_siem_same_detection.png)

| 항목 | Datadog Cloud SIEM | Splunk (Add-on for AWS) |
| --- | --- | --- |
| 수집 경로 | 자동 로그 구독, S3 트리거 Forwarder Lambda, 또는 CloudWatch Logs 경유 Data Firehose | S3 알림 → SNS → SQS → SQS-Based S3 입력 |
| 탐지 규칙 형태 | 로그 질의 기반 탐지 규칙 → 보안 신호 | 예약 실행 SPL 검색(ES의 탐지) → finding |
| 질의 언어 | 로그 검색 구문(`@속성:값`) | SPL |

아래는 추적 변경 네 가지 호출을 찾는 수업용 예시입니다. Datadog에서는 API 이름을 `@evt.name`, 오류 코드를 `@error.kind`로 검색합니다(기본 규칙 설명에 쓰인 속성 이름). 첫 줄은 모든 시도, 둘째 줄은 거부된 시도입니다. [Datadog 검색 구문](https://docs.datadoghq.com/logs/explorer/search_syntax/) · [`@error.kind` 사용 예](https://docs.datadoghq.com/security/default_rules/def-000-48e/)

```text
source:cloudtrail @evt.name:(StopLogging OR DeleteTrail OR UpdateTrail OR PutEventSelectors)
source:cloudtrail @evt.name:(StopLogging OR DeleteTrail OR UpdateTrail OR PutEventSelectors) @error.kind:AccessDenied
```

Splunk에서는 CloudTrail 원본 필드(`eventSource`, `eventName`, `errorCode`)를 그대로 씁니다. 원본 JSON에는 성공 시 `errorCode`가 없고, Add-on은 이를 `success`로 채우는 것으로 보입니다(공개 탐지가 `errorCode=success`로 거름). 두 경우를 모두 처리하도록 결과 열을 만듭니다. 인덱스 조건(`index=...`)은 환경에 맞게 붙입니다.

```text
sourcetype=aws:cloudtrail eventSource=cloudtrail.amazonaws.com eventName IN ("StopLogging", "DeleteTrail", "UpdateTrail", "PutEventSelectors")
| eval outcome=if(isnull(errorCode) OR errorCode="success", "success", errorCode)
| stats count min(_time) as firstTime max(_time) as lastTime by recipientAccountId, userIdentity.arn, eventName, outcome
```

Datadog에는 `StopLogging`·`DeleteTrail`·`UpdateTrail`을 보는 **AWS CloudTrail configuration modified**와 `PutEventSelectors`를 보는 **AWS Disable Cloudtrail with event selectors** 규칙이 있습니다. [Datadog 기본 규칙](https://docs.datadoghq.com/security/default_rules/cf4-844-4a0/) Splunk 공개 탐지 모음의 **AWS Defense Evasion Stop Logging Cloudtrail**(Delete·Update 탐지도 같은 구조)은 `errorCode = success`인 성공 호출만 찾으므로(콘솔에서 한 호출도 제외) SCP에 막힌 E1은 걸리지 않고, `PutEventSelectors`용 공개 탐지는 없습니다. [Splunk Security Content](https://research.splunk.com/cloud/8a2f3ca2-4eb5-4389-a549-14063882e537/)

E1은 두 질의 모두에서 '거부된 시도'로 나와야 합니다. 반면 원본 `GetObject`(E6)가 관제에 도착했는지(E7) 보는 일은 수집 경로 점검이고, 도착을 확인하지 못한 '0건'은 '공격 없음'이 아닙니다. 데이터 이벤트를 넓게 켜면 SIEM 분석량도 늘어납니다. Datadog Cloud SIEM은 분석한 로그 용량(GB) 기준으로 과금하므로, 선택자와 SIEM에 보낼 범위를 함께 좁혀 카드에 적습니다. [Datadog Cloud SIEM 요금](https://www.datadoghq.com/pricing/?product=cloud-siem)

## 5. 알림을 받은 사람이 처음 15분에 할 일

1. **보안 당번**은 CloudTrail 관리 이벤트에서 계정·역할·대상 추적·시각·오류를 찾습니다. Datadog Cloud SIEM으로 수집한 환경이라면 탐지 규칙이 어떤 원본 이벤트에서 신호를 만들었는지도 확인합니다. “중지 요청 거부”와 “중지 성공”은 대응 우선순위가 다릅니다. [Datadog 탐지 규칙과 보안 신호](https://docs.datadoghq.com/security/cloud_siem/detect_and_monitor/)
2. **서비스 담당자**는 승인된 작업이었는지 변경 티켓을 대조하고, 중요 버킷의 시험 이벤트가 중앙에 도착했는지 확인합니다. 지연이 의심되면 조회 시간대, 전달 상태, 재조회 시각을 카드에 남깁니다.
3. **엣지 담당자**는 같은 시각의 Cloudflare WAF 차단을 별도 관측으로 기록합니다. WAF 이벤트는 엣지에서 어떤 요청을 처리했는지 보여 줍니다. 같은 시각에 발생했다는 사실만으로 AWS 역할과 동일 행위자라고 묶을 수는 없습니다. 요청 경로와 애플리케이션 추적 기록 등 연결 근거가 있을 때 조사 범위를 좁힙니다. [Cloudflare Security Events](https://developers.cloudflare.com/waf/analytics/security-events/)

![StopLogging 거부 알림을 받은 보안 당번, 서비스 담당자, 엣지 담당자가 처음 15분에 확인할 항목과 미승인 시도·승인된 시험일 때의 다음 행동을 정리한 런북](./images/06_first_15_minutes_runbook.png)

### 모의 관제 기록으로 런북 연습하기

다음 다섯 건은 수업 실습 C의 가상 기록 E1~E7 중 런북 연습에 쓰는 것만 골랐습니다(E2·E4는 수업 실습지에서 다룹니다). 위 주문·정산 표와는 별개인 실습 환경이며, 시간대는 KST, `learning-dev`(Sandbox OU)와 `learning-prod`(Workloads OU)는 실습용 계정 별칭입니다.

| 증적 | 시각 | 관찰 내용 |
| --- | --- | --- |
| E1 | 11:16 | CloudTrail에서 `learning-dev`의 `StopLogging` 요청이 `AccessDenied`를 반환 |
| E3 | 11:18 | Cloudflare가 `course.example/login` 요청을 차단. Ray ID `ray-demo-01` |
| E5 | 11:20 | 승인 T-005에 따라 `learning-prod` 중요 버킷의 읽기 이벤트 선택자를 재점검해 수집 설정 확인 |
| E6 | 11:22 | 승인된 시험 읽기의 CloudTrail `GetObject` 원본 기록. ID `event-demo-06` |
| E7 | 11:24 | 관제 시스템에서 같은 이벤트 ID 확인. 도착까지 2분 |

보안 당번은 **E1의 호출 역할, 세션, 변경 티켓, 추적의 현재 상태**부터 확인합니다. 기록상 중지 요청은 거부됐고, 현재 로깅 상태와 호출 의도는 추가 확인이 필요합니다. 미승인 시도라면 사고 대응 담당자에게 넘기고, 승인된 시험이었다면 승인 ID와 결과를 연결합니다. E3의 차단은 별도로 조사합니다. E5~E7은 `learning-prod`에서 선택자 설정, 시험 읽기 원본, 관제 도착을 차례로 확인한 기록이므로 이 계정의 시험 경로는 위 완료 기준을 충족합니다. E1이 발생한 `learning-dev`의 로깅 상태는 이 기록으로 판정할 수 없으니 그 계정의 추적 상태를 따로 확인합니다.

## 거버넌스를 ISMS-P 증적으로 연결하기

이번 주 통제가 ISMS-P 인증기준의 어느 항목 증적이 되는지도 적어 둡니다. 번호와 이름은 [ISMS-P 인증기준 안내서(2023.11)](https://www.pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=D010030000&nttId=9862) 기준이고, 표는 항목 충족이 아니라 증적을 모을 위치를 뜻합니다.

| 이번 주 통제 | ISMS-P 인증기준 항목 | 남길 증적 예 |
| --- | --- | --- |
| Control Tower·SCP 가드레일 | 2.10.2 클라우드 보안, 2.5.5 특수 계정 및 권한 관리 | 대상 OU, 정책 버전, 예외 역할, 거부 이벤트 |
| IAM Identity Center·IdP 접근(이번 주 실습 범위 밖) | 2.5.1 사용자 계정 관리, 2.5.3 사용자 인증, 2.5.6 접근권한 검토 | 권한 세트 할당표, 정기 검토 기록 |
| 조직 추적 + S3 데이터 이벤트, 중앙 로그 아카이브 | 2.9.4 로그 및 접속기록 관리 | 선택자 설정, 시험 읽기 원본, 보존 기간·접근 권한 |
| SIEM 탐지와 경보 대응 | 2.9.5 로그 및 접속기록 점검, 2.11.3 이상행위 분석 및 모니터링, 2.11.5 사고 대응 및 복구 | 탐지 규칙, 경보 처리 기록, 런북 |

실습 도구는 4주차에 이어 [aws-devsecops-infrastructure 저장소의 ISMS 폴더](https://github.com/Twodragon0/aws-devsecops-infrastructure/tree/main/ISMS)를 씁니다. 이번 주 표의 증적은 같은 폴더의 [`governance_audit.py`](https://github.com/Twodragon0/aws-devsecops-infrastructure/blob/main/ISMS/isms-p-cloud-audit/governance_audit.py)로 모을 수 있습니다. 읽기 전용으로 SCP 상속 범위, 조직 추적 상태, S3 데이터 이벤트 수집 여부를 확인해 ISMS-P 항목별 PASS·FAIL·UNKNOWN으로 정리하고, `--mask-account-ids`로 계정 ID를 가린 공유본을 만듭니다.

## 이번 주 제출물

4주차 개선 카드 한 장을 골라(수업 예시는 `W5-001`, 연결 과제 `W4-002`) **대상 OU와 계정, 막으려는 작업, 계속 가능해야 할 정상 작업, 수집할 증적, 담당자와 재점검 기한**을 채워 주세요. 계정마다 판정이 다르면 행을 나누고, 아직 확인할 수 없는 칸에는 다음 확인 방법을 적습니다. 공유본에서는 실제 계정 ID와 버킷 이름을 별칭으로 바꿔 주세요.

수업에서는 카드와 함께 OU 구성도, 정책 판단표, 알림을 받았을 때의 런북도 제출합니다. 카드에서 각 자료의 해당 행이나 증적 ID를 가리키면 검토자가 판단을 따라갈 수 있습니다.

마지막으로 동료에게 카드를 건네 보세요. 그 사람이 카드만 보고 “어느 계정에서 어떤 읽기 기록을 다시 찾으면 이 과제가 끝나는지” 설명할 수 있다면 이번 주 목표를 달성한 것입니다.

이전 기수에서 다룬 거버넌스와 통합 관제 사례도 함께 참고할 수 있습니다. [8기 5주차 강의](https://twodragon.tistory.com/706)

다음 시간에는 이렇게 정리한 계정·로그 기준을 컨테이너와 Kubernetes 런타임으로 옮겨, 빌드·배포·실행 단계마다 어떤 통제와 탐지·격리·복구 흐름이 필요한지 다루겠습니다. 🙌
