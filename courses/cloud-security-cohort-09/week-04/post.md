# 클라우드 시큐리티 9기 4주차: 자산 목록에서 ISMS-P 증적까지, 점검 결과를 개선 과제로 닫기

> **작성자:** Twodragon<br>
> **카테고리:** 클라우드 시큐리티 / DevSecOps<br>
> **태그:** `#클라우드시큐리티9기` `#ISMS-P` `#취약점점검` `#자산식별` `#Prowler` `#SecurityHub` `#제로트러스트` `#통합모니터링` `#CNAPP` `#AWS보안` `#금융클라우드` `#CSP안전성평가`

안녕하세요, **Twodragon**입니다.

3주차에는 보안과 비용 점검표를 한 장의 운영표로 묶었습니다. 4주차에는 그 표의 `미설정`, `미실행`, `미확인` 항목을 개선 과제로 바꿉니다. 먼저 어떤 계정·리전·리소스를 점검했는지 확인하고, 발견한 위험마다 담당자와 기한, 조치가 끝났음을 보여 줄 증적을 정합니다.

금융권 사례에서는 이 질문을 클라우드 도입에 적용합니다. CSP 대표평가 결과가 우리 서비스 범위를 포함하는지, 금융회사 자체 통제의 증적은 무엇인지, 금감원에 어떤 사유로 보고해야 하는지 살펴봅니다.

실습은 **읽기 전용 조회**가 기본입니다. Prowler 스캔은 허가받은 실습 계정에서만 실행하고, Resource Explorer 인덱스나 Config 기록, Security Hub처럼 새로 켜야 하는 서비스는 범위와 요금을 먼저 확인합니다. 결과가 없으면 `미설정`, `미실행`, `권한 부족`, `범위 밖`을 구분해 적습니다.

## 이번 주의 결과물

1. **자산 목록:** 계정·리전·리소스·소유자를 한 표로 정리하고 점검 도구별 커버리지를 표시한다.
2. **ISMS-P 점검 요약:** Prowler ISMS-P 결과를 인증기준별 FAIL·PASS·MANUAL로 나누고 수동 증적 목록을 만든다.
3. **개선 과제 카드 3건:** 위험도, 처리 방식, 담당자, 기한, 재점검 기준, 증적 위치를 적는다.
4. **알림 흐름도:** 탐지 → 알림 → 담당자 → 런북까지 이어지는 모니터링 설계 한 장을 그린다.

바로가기 · [자산 식별](#1-자산-식별-점검-범위는-자산-목록이-정한다) · [금융권 클라우드 평가·보고](#금융권-클라우드-도입과-csp-안전성-평가) · [Prowler 실습](#실습-b-결과를-인증기준별로-요약하기) · [개선 과제](#4-위험-평가와-개선-과제-finding을-과제로-닫기) · [제출 항목](#8-실습-정리와-과제)

### 온라인 강의 학습 흐름 (2시간)

| 시간 | 주제 | 화면에서 확인할 결과 |
| :--- | :--- | :--- |
| 10:00–10:20 | 근황, 3주차 운영표 피드백, 이번 주 보안 이슈 | 미확인 항목 목록 |
| 10:25–10:50 | 자산 식별, 금융권 클라우드 평가·보고, 통합 취약점 점검 | 자산 목록, Prowler ISMS-P 요약 |
| 11:00–11:30 | ISMS-P 증적, 위험 평가와 개선 과제, 제로트러스트 | 증적 매핑표, 개선 과제 카드 |
| 11:40–12:00 | 통합 모니터링과 CNAPP, 실습 정리 | 알림 흐름도, 과제 안내 |

![3주차 운영표의 미설정·미실행·미기록·미확인 항목이 자산 목록, 통합 점검, 위험 평가, 개선 과제, 재점검·증적의 다섯 단계를 거쳐 다시 다음 점검 주기로 돌아가는 4주차 흐름도](./images/01_week4_overview_flow.png)

## 0. 이번 주 보안 이슈: 외부 접점 자산과 권한 승인

과기정통부와 KISA가 [2026년 1월에 발표한 자료](https://eiec.kdi.re.kr/policy/materialView.do?num=276297&pg=&pp=&topic=O)를 보면 2025년 침해사고 신고는 2,383건으로 전년보다 26.3% 늘었습니다. 2026년 10~11월의 공지와 사건도 이번 주 주제인 **외부 접점 자산, 패치, 권한 승인**에 몰려 있습니다. 버전별 상세 조치는 [보호나라 보안공지](https://www.boho.or.kr/kr/bbs/list.do?menuNo=205020&bbsId=B0000133)에서 확인하세요.

| 날짜 | 이슈 | 클라우드 점검 포인트 |
| :--- | :--- | :--- |
| 2026-10-03 | [KISA 기업 보안강화 권고](https://www.boho.or.kr/kr/bbs/view.do?bbsId=B0000133&menuNo=205020&nttId=72207): SSRF로 클라우드 인증정보 제공 경로에 접근하는 공격 차단, 유효기간이 짧은 임시 인증정보 사용, 로그 시간 동기화 | EC2 IMDSv2 강제(`ec2_instance_imdsv2_enabled`), 장기 액세스 키 정리 |
| 2026-10-22 | [PHP2Shell 기업 대응 수칙](https://www.boho.or.kr/kr/bbs/view.do?bbsId=B0000133&menuNo=205020&nttId=72230): CVE-2026-109618·CVE-2026-109619, 인증 없는 원격 명령 실행 | 외부 접점의 PHP 자산 식별, 컨테이너 이미지 재빌드, DB 비밀번호·API 키 교체 |
| 2026-11-07 | [OpenSSH 보안 업데이트 권고](https://www.boho.or.kr/kr/bbs/view.do?bbsId=B0000133&menuNo=205020&nttId=72288): CVE-2026-123158, musl libc를 쓰고 PAM을 쓰지 않는 환경(Alpine 등)의 비밀번호 인증 우회 | Alpine 기반 이미지 목록 확인. 3주차 ECR·Inspector 실습의 이미지 기록과 연결 |
| 2026-11-09 | 금융보안원 정보보호 상시평가 시스템에서 비정상 접근과 행정서식, 일부 개인정보·시스템 이용자 정보 유출 확인. [금융보안원 11월 10일 발표](https://www.fsec.or.kr/bbs/detail?bbsNo=12144&menuNo=69) | 강의 적용 예시: 계정 생성·권한 부여의 승인 기록(ISMS-P 2.5.1), 새 권한 계정의 대량 조회 탐지(2.11.3) |

> **강의 연결:** 네 건 모두 대응 범위를 정하려면 "무엇이 외부와 연결돼 있고, 누가 어떤 권한을 받았는가"라는 목록이 먼저 있어야 합니다. 1절의 자산 목록과 4절의 개선 과제가 그 목록입니다.

## 1. 자산 식별: 점검 범위는 자산 목록이 정한다

자산 목록은 이번 점검의 분모입니다. 먼저 점검 대상 계정·리전·리소스를 정하고, 도구별 실제 조회 범위를 자산 목록에 표시합니다. 그래야 `기록 범위 밖`이 수집 설정 문제인지, 점검 대상에서 승인받아 제외한 경우인지 확인할 수 있습니다. ISMS-P의 **1.1.4 범위 설정**, **1.2.1 정보자산 식별**, **2.1.3 정보자산 관리**를 이 순서에 적용합니다.

KISA 인증기준 안내서의 1.2.1 결함 사례에는 이런 문장이 있습니다. *"온프레미스 자산에 대해서는 식별이 이루어졌으나, 외부에 위탁한 IT 서비스(웹호스팅, 서버호스팅, 클라우드 등)에 대한 자산 식별이 누락된 경우"*. 클라우드 자산은 콘솔에서 몇 번 클릭하면 생기고 사라지기 때문에, 엑셀 대장만으로는 이 결함을 피하기 어렵습니다.

![계정·리전 범위, 클라우드 리소스, 워크로드 내부의 세 계층으로 자산을 식별하고 자산 목록에 남길 필드와 ISMS-P 1.2.1 결함 사례를 정리한 그림](./images/02_asset_inventory_layers.png)

| 확인할 층 | AWS에서 볼 곳 | 남길 근거 | 주의할 점 |
| :--- | :--- | :--- | :--- |
| 계정·리전 | Organizations 계정·OU 목록, 활성 리전 목록 | 계정 ID, OU, 활성 리전, 점검 제외 사유와 승인 | 점검 도구가 기본 리전만 보고 있지 않은지 확인한다. |
| 클라우드 리소스 | Resource Explorer, AWS Config 리소스 인벤토리·고급 쿼리 | 리소스 ARN, 유형, 태그, 조회 시각 | Resource Explorer 검색은 쿼리당 최대 1,000건이다. Config 고급 쿼리는 **기록 대상으로 설정된 리소스만** 조회한다. |
| 워크로드 내부 | SSM Inventory, Inspector 패키지·이미지 정보 | 설치 소프트웨어, 패키지 버전, 이미지 digest | SSM 관리 노드가 아닌 서버에는 Inventory 근거가 없다. |
| 소유·분류 | 태그(`Owner`, `Environment`, `DataClass`), 태그 정책 | 소유자, 환경, 데이터 등급 | 태그 키 표기와 필수 태그를 정책으로 정하지 않으면 목록이 금방 흐트러진다. |

[Resource Explorer](https://docs.aws.amazon.com/resource-explorer/latest/userguide/welcome.html)는 검색과 뷰 사용에 추가 요금이 없고, Organizations와 연결하면 여러 계정을 한 번에 검색할 수 있습니다. [검색 문법](https://docs.aws.amazon.com/resource-explorer/latest/userguide/using-search-query-syntax.html)의 `tag:none` 필터는 사용자가 붙인 태그가 하나도 없는 리소스를 찾습니다. 다만 검색에 쓰는 뷰가 태그 속성을 포함해야 하고, 포함하지 않으면 검증 오류가 납니다. AWS가 자동으로 붙인 태그만 있는 리소스는 결과에 그대로 나옵니다.

[AWS Config 고급 쿼리](https://docs.aws.amazon.com/config/latest/developerguide/querying-AWS-resources.html)는 SQL `SELECT`의 일부 문법으로 기록된 리소스를 조회하고, aggregator를 쓰면 여러 계정·리전을 한 번에 봅니다. 증적용 기준 대장은 구성 이력이 함께 남는 Config가, 빠른 검색은 Resource Explorer가 맡는 식으로 역할을 나누면 편합니다. 서버 안의 소프트웨어 목록은 [SSM Inventory](https://aws.amazon.com/systems-manager/pricing/)로 보완합니다. Inventory 자체는 추가 요금이 없지만, 관리 노드로 등록되지 않은 서버는 여기서도 빠집니다.

### 실습 A: 읽기 전용 자산 스냅샷

강의 저장소의 `week4-readonly-asset-inventory.sh`는 프로필·리전·예상 계정 ID가 모두 맞아야 실행되며, 아무것도 생성하거나 활성화하지 않습니다. 핵심 조회만 떼어 보면 다음과 같습니다.

```bash
# 사용자 태그가 없는 리소스 (뷰가 태그 속성을 포함해야 함)
aws resource-explorer-2 search --query-string "tag:none" --max-results 100

# Config에 기록된 리소스 유형별 개수 (기록 대상 밖의 리소스는 나오지 않음)
aws configservice select-resource-config \
  --expression "SELECT resourceType, COUNT(*) GROUP BY resourceType"

# SSM 관리 노드와 실행 중인 EC2를 비교할 재료
aws ssm describe-instance-information --query "InstanceInformationList[].InstanceId"
aws ec2 describe-instances --filters Name=instance-state-name,Values=running \
  --query "Reservations[].Instances[].InstanceId"
```

같은 계정·리전에서 실행 중인 EC2와 SSM 관리 노드를 **인스턴스 ID로 대조**합니다. 실행 중인 EC2 5대 중 SSM 목록과 일치하는 ID가 3개라면, 나머지 2대를 추려 관리 노드 등록 여부를 확인합니다. 조회 실패는 `SKIP`으로 표시하고 미설정·권한 부족·범위 밖 등 원인을 적습니다. 조회에 성공한 빈 결과는 0건으로 기록합니다.

> **생성형 AI로 표를 만들 때** 승인된 도구에 공유 가능한 데이터만 넣습니다. 계정 ID·ARN·내부 IP를 가린 뒤, 표의 행 수를 원본 JSON과 대조합니다. 소유자와 데이터 등급은 담당자가 확인할 때까지 `추정`으로 표시합니다.

## 2. 통합 취약점 점검: 자동 점검과 수동 증적을 나눠 읽기

자산 목록에 자동 검사 결과를 연결하고, 운영 정책과 승인 기록은 수동 증적으로 붙입니다. Prowler·Security Hub CSPM·Config·Inspector의 결과가 다르면 먼저 계정, 리전, 리소스, 검사 조건, 관찰 시각이 같은지 확인합니다. 차이가 남으면 각 도구가 수집한 근거와 확인이 필요한 항목을 자산 목록에 기록합니다.

### 점검 가이드: 2026 주통 상세가이드에 클라우드 분야가 생겼다

국내 점검 기준도 바뀌었습니다. KISA가 2025년 12월 게시한 [2026 주요정보통신기반시설 기술적 취약점 분석·평가 방법 상세가이드](https://www.kisa.or.kr/2060204/form?postSeq=22&page=1)에 **클라우드(CA-01~CA-19)** 분야와 **웹 서비스(WEB-01~WEB-26)** 분야가 새로 들어갔습니다. 클라우드 19개 항목은 특정 CSP에 묶이지 않은 공통 기준이라, AWS에서 무엇을 확인할지는 직접 연결해야 합니다. 아래 표는 강의용으로 만든 대응 예시입니다. 가이드 원문은 교육 자료로 배포하는 것을 권장하지 않으므로 항목 이름과 링크로만 인용합니다.

| 분야 (가이드 항목) | AWS에서 확인할 곳 | Prowler 검사 예시 |
| :--- | :--- | :--- |
| 계정 관리 (CA-01~04: 계정, 정책, MFA, 비밀번호 정책) | IAM 사용자·Identity Center, 자격 증명 보고서 | `iam_root_mfa_enabled`, `iam_user_mfa_enabled_console_access`, `iam_user_accesskey_unused`, `iam_password_policy_minimum_length_14` |
| 권한 관리 (CA-05~06: 인스턴스·네트워크 서비스 정책) | EC2 인스턴스 프로파일, 인스턴스 메타데이터 설정 | `ec2_instance_profile_attached`, `ec2_instance_imdsv2_enabled` |
| 가상 리소스 관리 (CA-07~10: 서브넷, 네트워크 리소스, 접근 제어, 스토리지 공개) | VPC 서브넷·NACL·보안 그룹, S3 Block Public Access | `vpc_subnet_no_public_ip_by_default`, `ec2_networkacl_allow_ingress_any_port`, `ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_22`, `s3_account_level_public_access_blocks` |
| 운영 관리 (CA-11~19: 암호화, 로깅, 보관 기간, 백업, 이상징후 알림) | RDS 암호화·TLS, CloudTrail·S3 로깅, CloudWatch Logs 보존 기간, AWS Backup, GuardDuty | `rds_instance_storage_encrypted`, `s3_bucket_secure_transport_policy`, `cloudtrail_multi_region_enabled`, `s3_bucket_server_access_logging_enabled`, `cloudwatch_log_group_retention_policy_specific_days_enabled`, `backup_plans_exist`, `guardduty_is_enabled` |

컨테이너·가상화 같은 구성요소 단위 점검은 KISA 「클라우드 취약점 점검 가이드」(2024-06 개정, 39종)가 다룹니다.

### 금융권 클라우드 도입과 CSP 안전성 평가

금융회사와 전자금융업자가 클라우드를 도입할 때는 **이용업무 중요도 평가**부터 시작합니다. 서비스 중단과 고객 피해 가능성, 특정 사업자에 대한 종속 위험 등을 봅니다. 이어 CSP(클라우드 서비스 제공자)의 건전성·안전성을 평가하고, 업무연속성 계획과 안전성 확보조치를 마련해 정보보호위원회 심의·의결을 거칩니다. 비중요업무로 분류되면 별표 2의2~2의4의 필수 항목으로 평가·조치 범위를 줄일 수 있습니다. [전자금융감독규정 제14조의2 및 별표](https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq=2100000282622) · [금융보안원 이용 가이드(2025년 개정)](https://www.fsec.or.kr/bbs/detail?bbsNo=11691&menuNo=222)

![금융권 클라우드 이용 전 중요도 평가, CSP 평가, 연속성 계획·안전조치, 정보보호위원회 심의·의결 순서와 사유 발생일부터 3개월 이내의 금융감독원장 보고 및 별도 CPC 자료제출 흐름](./images/07_financial_cloud_workflow.png)

- **금융보안원 CSP 안전성 대표평가.** 금융회사 등은 CSP를 직접 평가하거나 규정상 침해사고대응기관의 평가 결과를 활용할 수 있습니다. 대표평가를 활용할 때는 도입하려는 서비스와 리전이 평가 범위에 포함되는지 확인하고, 회사가 맡은 통제의 증적을 확보합니다. [금융보안원 이용 가이드 및 통합지원시스템 안내](https://www.fsec.or.kr/bbs/detail?bbsNo=11691&menuNo=222)
- **금융감독원 클라우드 이용 사후보고.** 신규 계약 체결, 기존 계약을 통한 신규 업무 처리, CSP의 합병·재위탁 등 중대한 변경, 중요 계약사항 불이행, 평가·연속성 계획·안전성 확보조치의 중대한 변경이 보고 사유입니다. 해당 사유가 발생한 날부터 **3개월 이내** 금융감독원장에게 보고하고, 관련 서류를 최신 상태로 유지합니다. 보고에는 시행세칙 제2조의4 **별지 제6호서식**을 사용합니다. [전자금융감독규정 제14조의2 및 별표](https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq=2100000282622) · [전자금융감독규정시행세칙](https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq=2200000108629)
- **금융감독원 CPC 자료제출.** CPC(Central Point of Contact)는 감독·검사를 위한 자료요구·제출 창구입니다. CPC 요청을 받으면 해당 요청의 범위, 기한, 제출본과 접수 이력을 기록합니다. 클라우드 이용 보고의 첨부서류와 접수 경로는 시행세칙과 담당 부서 안내에서 확인합니다. [CPC 제도 안내](https://www.fsc.go.kr/no010101/68624)

**사례 · 기존 AWS 계약에 신규 배치 업무를 추가한다면**

가상의 금융회사가 기존 계약을 통해 신규 배치 업무를 처리하려 한다고 가정합니다. 담당자는 업무 중요도를 평가하고, 활용할 대표평가 결과가 배치에 쓰는 서비스와 리전을 포함하는지 확인합니다. 회사가 직접 운영하는 로그 통제는 CloudTrail 설정과 변경 이력에 로그 보존 정책, 열람 권한 검토 기록, 변경 승인 티켓을 연결해 증명합니다. 심의·의결 후 실제 신규 업무 처리일을 기록해 사후보고 기한을 관리하고, 별도 CPC 요청을 받으면 그 요청의 기한과 제출 이력을 관리합니다. [전자금융감독규정 제14조의2](https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq=2100000282622)

이 사례처럼 기술 설정과 운영 증적을 연결할 때 2026년 8월 28일 개정된 <strong>「금융분야 상용 클라우드컴퓨팅서비스 보안 안내서」</strong>를 참고할 수 있습니다. 금융보안원이 CSP 9곳과 함께 만든 8개 분야 47개 보안관리 기준을 담고 있습니다. [금융보안원 보안 안내서(2026년 개정판)](https://www.fsec.or.kr/bbs/detail?bbsNo=12056&menuNo=222)

**2026년 11월 20일 기준 제도 동향**

- **내부 업무망 SaaS 망분리 예외**는 2026년 4월 20일부터 시행 중입니다. 이용자의 고유식별정보·개인신용정보를 처리하지 않는 SaaS에 대해 보안통제를 충족하면 적용할 수 있습니다. 금융보안원 등 침해사고대응기관이 평가한 SaaS를 이용하고, 접속 단말을 보호하며, 통제 이행을 반기마다 평가해 정보보호위원회에 보고합니다. [금융위원회·금융감독원 시행 안내](https://www.fsc.go.kr/no010101/86745)
- **CSP 대표평가**는 2026년 시범평가를 거쳤습니다. 금융보안원은 2027년부터 사전협의한 CSP의 외부 노출 운영·개발·테스트 자산까지 기술점검 범위를 확대할 계획입니다. [금융보안원 11월 6일 발표](https://www.fsec.or.kr/bbs/detail?bbsNo=12136&menuNo=69)
- **전자금융기반시설 취약점 분석·평가**는 금융회사 등의 시스템을 보는 별도 제도입니다. 금융위원회는 IT 자산 식별·관리 의무, 대형 금융회사 평가 주기 연 2회, 직·간접 연결 시스템으로의 평가 범위 확대 등을 11월 18일에 예고했습니다. 개정안은 2027년 1분기 시행 목표이며, 평가 주기와 범위 관련 두 과제는 행정지도로 우선 추진할 계획입니다. [금융위원회 11월 18일 발표](https://fsc.go.kr/no010101/88162)

### Prowler의 ISMS-P 프레임워크

Prowler에는 KISA ISMS-P 2023 기준을 AWS 검사에 매핑한 프레임워크가 두 개 있습니다. 영문판 `kisa_isms_p_2023_aws`와 한글판 `kisa_isms_p_2023_korean_aws`입니다. [`--compliance`](https://docs.prowler.com/user-guide/cli/tutorials/compliance)를 지정하면 해당 프레임워크에 매핑된 검사만 실행하고, 결과는 출력 디렉터리의 `compliance/` 폴더에 인증기준별 CSV로 따로 저장됩니다.

```bash
prowler aws --list-compliance | grep -i isms
prowler aws --list-compliance-requirements kisa_isms_p_2023_korean_aws | head -40

# 허가된 실습 계정에서만 실행
prowler aws --profile "$PROFILE" --region ap-northeast-2 \
  --compliance kisa_isms_p_2023_korean_aws \
  --output-formats csv html --output-directory ./week4-prowler
```

스캔 전에 매핑 파일부터 열어 보면 이번 주의 핵심이 숫자로 보입니다. Prowler 5.50.0의 한글판 매핑을 직접 집계했고, 2026-11-19에 나온 [5.51.0](https://github.com/prowler-cloud/prowler/releases/tag/5.51.0)도 같은 값입니다.

![ISMS-P 101개 인증기준 중 Prowler 자동 검사가 연결된 항목은 27개이고 74개는 수동 증적이 필요하며, 관리체계와 개인정보 처리 단계 영역은 자동 검사가 0개임을 보여주는 가로 누적 막대 그래프](./images/03_ismsp_automation_coverage.png)

| 영역 | 인증기준 수 | 자동 검사 연결 | 수동 증적 필요 |
| :--- | ---: | ---: | ---: |
| 1. 관리체계 수립 및 운영 | 16 | 0 | 16 |
| 2. 보호대책 요구사항 | 64 | 27 | 37 |
| 3. 개인정보 처리 단계별 요구사항 | 21 | 0 | 21 |
| **합계** | **101** | **27** | **74** |

연결된 고유 검사는 562개인데, 그중 461개가 `2.10.2 클라우드 보안` 한 항목에 몰려 있습니다. 반대로 `1.2.1 정보자산 식별`, `1.2.3 위험 평가`, `2.9.1 변경관리`, `2.9.5 로그 및 접속기록 점검`, `2.11.5 사고 대응 및 복구`에는 자동 검사가 하나도 없습니다. 영문판은 자동 연결 항목이 26개라서 판별로 숫자가 조금 다릅니다. 자동 검사가 없는 인증기준은 결과 CSV에 `STATUS=MANUAL`, `CHECKID=manual` 행으로 나옵니다. 이번 매핑에서 자동 검사가 연결되지 않은 74개 기준은 수동 검토 대상으로 남습니다. 나머지 27개 기준도 정책·승인·운영 기록이 필요한 항목을 확인합니다.

| 결과 | 뜻 | 다음 행동 |
| :--- | :--- | :--- |
| `FAIL` | 자동 검사가 설정 위험을 찾았다. | 검사(원인) 단위로 개선 과제 후보에 올린다. |
| `PASS` | 해당 자동 검사를 통과했다. | 그 인증기준의 정책·절차·검토 기록은 따로 확인한다. |
| `MANUAL` | 자동 검사가 연결되지 않은 인증기준이다. | 수동 증적 목록으로 넘긴다. |
| 예외(MUTED) | mutelist로 제외한 결과다. | 승인자·사유·기한이 있는 예외인지 확인한다. |

AWS 쪽에도 비슷한 매핑이 있습니다. AWS Config의 [K-ISMS 운영 모범 사례 적합성 팩](https://docs.aws.amazon.com/config/latest/developerguide/operational-best-practices-for-k-isms.html)은 Config 규칙 115개를 K-ISMS 통제에 연결합니다. Prowler 결과와 나란히 비교하면 도구마다 같은 통제를 어떻게 다르게 해석하는지 보이지만, 규칙 평가 건수만큼 [Config 요금](https://aws.amazon.com/config/pricing/)이 나오므로 배포 전에 범위를 정합니다.

### 실습 B: 결과를 인증기준별로 요약하기

Prowler 결과 CSV는 한 검사가 여러 인증기준에 걸리면 같은 내용이 여러 행으로 나옵니다. 예를 들어 `ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_22` 하나가 2.6.1·2.6.2·2.6.6·2.10.2 네 항목에 매핑되어 있어서, 보안 그룹 두 개가 실패하면 FAIL이 8행 생깁니다. 이 8행을 개선 과제 8개로 만들면 같은 원인을 여러 사람이 따로 고치게 됩니다.

그래서 강의 저장소의 `prowler_ismsp_to_tasks.py`는 **개선 과제는 검사(원인) 단위로 묶고, 증적은 인증기준 단위로 정리**합니다. AWS를 호출하지 않고 CSV만 읽습니다.

**실제 스캔 결과를 사용할 때** 같은 실행에서 생성된 인증기준별 CSV와 기본 Finding CSV의 경로를 각각 지정합니다. 파일이 여러 개라면 이름에 포함된 계정과 실행 시각을 대조합니다.

```bash
python3 courses/cloud-security-cohort-09/week-04/scripts/prowler_ismsp_to_tasks.py \
  "$COMPLIANCE_CSV" --findings-csv "$FINDINGS_CSV" --out-dir ./week4-ismsp
```

**AWS 계정 없이 실습할 때** 저장소 루트에서 모의 CSV 두 개로 같은 변환을 실행합니다.

```bash
WEEK4_DIR=courses/cloud-security-cohort-09/week-04
python3 "$WEEK4_DIR/scripts/prowler_ismsp_to_tasks.py" \
  "$WEEK4_DIR/scripts/tests/fixtures/sample_kisa_isms_p_2023_korean_aws.csv" \
  --findings-csv "$WEEK4_DIR/scripts/tests/fixtures/sample_findings.csv" \
  --out-dir ./week4-ismsp-demo
```

모의 데이터로 돌린 결과는 다음과 같습니다.

```text
인증기준 16개 | 수동 증적 필요 5개 | 개선 과제 후보 3건

| 과제ID | CheckId                                                       | 심각도 | 관련 항목                    | 자원 수 |
| W4-001 | ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_22 | high   | 2.6.1, 2.6.2, 2.6.6, 2.10.2 | 2      |
| W4-002 | cloudtrail_s3_dataevents_read_enabled                         | low    | 2.9.4, 2.10.1, 2.10.2, 2.11.3 | 1    |
| W4-003 | organizations_tags_policies_enabled_and_attached              | low    | 2.1.3                        | 1      |
```

FAIL 13행이 과제 3건으로 줄었고, 승인된 예외(정적 웹사이트 버킷)는 과제가 아니라 예외 목록으로 빠졌습니다. 심각도는 Prowler 기본 CSV의 `SEVERITY` 값을 붙인 것입니다. 실제 위험도는 다음 절에서 우리 환경 기준으로 다시 매깁니다.

같은 명령을 2026년 11월 20일 실습 계정(서울 리전 필터)에서 실제로 돌려 보니 555개 검사 중 164개가 결과를 냈고, FAIL 140행이 **개선 과제 후보 86건**으로 묶였습니다. critical·high 과제는 대부분 IAM(관리자 권한 정책, 루트·사용자 하드웨어 MFA)이었고, 이 리전에 EC2가 없어 보안 그룹 관련 결과는 아예 없었습니다. 눈여겨볼 점은 컴플라이언스 CSV에 인증기준이 101개가 아니라 **95개**만 나타난 것입니다. 자동 검사가 매핑된 항목이라도 점검할 자원이 없으면 행이 생기지 않습니다. 결과가 없는 항목은 PASS가 아니라 `점검 대상 없음`이나 `범위 밖`으로 적어야 자산 목록과 점검 결과가 맞아떨어집니다.

## 3. ISMS-P 인증 대응: 인증기준, 증적, 결함 사례로 읽기

### 2025~2026 제도 변화: 시행 중인 것과 발표만 된 것

2025년의 대형 사고 이후 대책이 잇따라 나왔습니다. 강의나 보고서에서 인용할 때는 **이미 시행 중인 것**과 **발표만 된 것**을 나눠야 합니다. 아래는 2026-11-20 기준입니다.

| 구분 | 내용 | 시점 |
| :--- | :--- | :--- |
| 시행 중 | 정보통신망법·시행령 개정: ISMS 강화인증(매출 1조 원 이상 주요정보통신서비스 제공자·IDC 등), 서면·현장 병행 심사, 강화인증 대상·사고 기업의 기술심사(취약점 점검), 인증취소 사유 확대, 침해사고 24시간 내 신고 | 2026-10-01 |
| 시행 중 | 개인정보 보호법 개정: 반복·대규모 유출에 대한 징벌적 과징금, 유출 가능성 통지 | 2026-09-11 |
| 시행 예정 | ISMS-P 의무 인증 조항. 의무 대상 기준은 대통령령으로 정하며 아직 확정되지 않았다. | 2027-07-01 |
| 발표안 | [인증제 실효성 강화방안](https://www.korea.kr/news/policyNewsView.do?newsId=148962457): 강화·표준·간편 3단계 인증, 강화기준 20개, 예비심사, 기술심사, 중대결함을 100일 안에 보완하지 않으면 취소 절차 | 2026-04-10 발표, 2027년 목표 |
| 그대로 | 인증기준 101개(관리체계 16, 보호대책 64, 개인정보 처리 단계 21) | 2023-10 개정 체계 |

시행 내용은 법무법인과 언론의 정리([법률신문](https://www.lawtimes.co.kr/news/articleView.html?idxno=219835) 등)를 참고했으니, 실제 대응에는 [국가법령정보센터](https://www.law.go.kr/)의 현행 조문을 확인하세요. 강화방안의 예비심사 핵심항목에는 **외부 접점 자산 식별**과 **취약점·패치**가 들어 있고, 인터넷에 연결된 디지털 자산은 인증 범위에 반드시 넣는 방향입니다. 이번 주 실습 A와 B가 바로 그 근거를 만드는 작업입니다. 참고로 KISA ISMS-P 누리집은 2026-11-17부터 임시 중단 중이며, 인증기준 안내서는 공공데이터포털에서 받도록 [안내](https://www.kisa.or.kr/401/form?postSeq=3799)하고 있습니다.

인증 심사는 "설정이 맞는가"만 보지 않습니다. 정책이 있고, 그 정책대로 운영한 기록이 있고, 주기적으로 검토하고 개선한 흔적이 있는지를 함께 봅니다. 그래서 클라우드 점검 결과를 인증기준에 연결할 때는 **AWS가 만들어 주는 근거**와 **사람이 만들어야 하는 증적**을 나란히 적어 두는 것이 좋습니다. 아래 결함 사례는 KISA 인증기준 안내서에서 가져왔습니다.

| 인증기준 | AWS에서 나오는 근거 | 사람이 만드는 증적 | 안내서 결함 사례(요약) |
| :--- | :--- | :--- | :--- |
| 1.2.1 정보자산 식별 | Resource Explorer, Config 인벤토리 | 자산 분류 기준, 보안등급, 자산 실사 내역 | 클라우드 등 외부 위탁 IT 서비스의 자산 식별 누락 |
| 1.2.3 위험 평가 | Prowler·Inspector 결과(위협·취약점 입력) | 위험관리 계획서, 위험평가 결과, 경영진 승인 | 자산 변경이 없다는 이유로 금년도 위험 평가 미수행 |
| 2.5.6 접근권한 검토 | IAM Access Analyzer 미사용 접근, IAM 자격 증명 보고서 | 검토 기준·이력, 후속 조치 | 6개월 이상 미접속 계정이 활성 상태로 남아 있음 |
| 2.9.4 로그 및 접속기록 관리 | CloudTrail 추적, Session Manager 로깅 | 로그관리 절차, 보존 기간 기준 | 로그 기록 대상·보존기간·검토 주기 기준 미수립 |
| 2.10.2 클라우드 보안 | Config·Security Hub CSPM·Prowler, CloudTrail 변경 이력 | 보안 설정 기준, 변경 승인 기록, 책임 분담 계약 | 보안책임자 승인 없이 등록·변경된 접근제어 룰 다수 |
| 2.11.2 취약점 점검 및 조치 | Inspector, ECR 이미지 스캔 | 점검 계획서, 결과 보고서, 조치계획, 점검 이력 | 단기간 조치가 어려운 취약점의 타당성 검토·승인 이력 없음 |
| 2.11.3 이상행위 분석 및 모니터링 | GuardDuty, Security Hub, CloudWatch 경보 | 판단 기준·임계치, 대응 증거 | 외부 관제 위탁 보고서를 검토한 이력 없음 |

**W4-001을 2.10.2 증적에 연결해 보겠습니다.** Config 타임라인에서 변경 전후 보안 그룹 규칙을 확인합니다. CloudTrail에서는 변경 주체와 시각을 찾고, 같은 보안 그룹 ID를 변경 티켓과 대조해 승인 여부를 확인합니다. 이 기록을 과제 카드의 증적 위치에 남기면 검토자가 같은 변경을 다시 확인할 수 있습니다.

> **ISMS-P 연결:** Prowler·Config 적합성 팩·Security Hub의 결과는 기술 점검 근거의 일부입니다. [ISMS-P 인증](https://www.privacy.go.kr/front/contents/cntntsView.do?contsNo=59)은 관리체계 운영 전체를 심사하므로, 도구의 PASS나 매핑 결과를 인증 충족으로 표현하지 않습니다. AWS 서울 리전의 K-ISMS 인증서는 AWS 책임 영역의 근거이고, 우리 계정의 설정과 운영은 우리 책임입니다.

## 4. 위험 평가와 개선 과제: Finding을 과제로 닫기

인증기준 1.2.3은 위험 평가를 **연 1회 이상** 하고, 수용할 수 있는 위험은 경영진 승인을 받으라고 요구합니다. 1.2.4는 위험을 처리할 보호대책의 **우선순위와 일정·담당자·예산을 담은 이행계획**을 세워 승인받으라고 합니다. 개선 과제 카드는 이 두 항목을 운영 단위로 쪼갠 것입니다.

![검사 단위로 결과를 묶고, 영향도와 가능성을 곱한 3×3 위험 평가를 거쳐 담당자·기한·재점검 기준·증적 위치가 있는 개선 과제 카드로 만드는 흐름](./images/04_finding_to_improvement_task.png)

이번 실습에서는 `영향도(1~3) × 가능성(1~3)`을 위험도 예시로 사용합니다. 6 이상은 높음, 3~4는 중간, 1~2는 낮음입니다. 처리 방식은 **조치·수용·이전·회피** 중 하나를 고르고, 수용을 택하면 목표 위험수준과 승인자를 반드시 적습니다.

| 과제 | Prowler 심각도 | 우리 환경 기준 판단 | 위험도 | 처리 방식 |
| :--- | :--- | :--- | :--- | :--- |
| W4-001 인터넷에서 SSH(22) 허용 | high | 운영 서버 원격 접속 경로가 인터넷에 노출된다. | 3 × 2 = **6 높음** | 조치: 인바운드 제거, 2주차의 Session Manager 접속으로 전환 |
| W4-002 S3 데이터 읽기 이벤트 미기록 | low | 개인정보·로그 버킷이라면 유출 여부를 조사할 근거가 없다. | 3 × 1 = **3 중간** | 조치 범위 축소: 중요 버킷만 데이터 이벤트 수집(3주차 비용 계산 활용) |
| W4-003 태그 정책 미적용 | low | 소유자를 모르는 자산이 늘어 1.2.1·2.1.3 결함으로 이어진다. | 2 × 2 = **4 중간** | 조치: `Owner`·`Environment` 필수 태그 정책 |

W4-002가 좋은 예입니다. Prowler는 이 검사를 low로 분류하지만, 대상 버킷에 개인정보가 있다면 우리 환경의 영향도는 높습니다. 반대로 공개 웹사이트용 버킷이라면 수용이 맞을 수도 있습니다. **도구의 심각도는 출발점이고, 위험도는 자산 맥락으로 다시 매깁니다.** 다만 모든 버킷의 데이터 이벤트를 켜면 비용이 크게 늘 수 있으니, 3주차에 했던 것처럼 예상 이벤트 수와 보존 기간부터 계산합니다.

```text
과제ID: W4-001
CheckId: ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_22
관련 ISMS-P 항목: 2.6.1, 2.6.2, 2.6.6, 2.10.2
자원 / 소유자 / 노출 경로: 보안 그룹 2개 / platform-team / 인터넷 → SSH(22)
위험도 / 처리 방식: 6(높음) / 조치
담당자 / 승인자 / 기한: 플랫폼 담당 / 보안 책임자 / 7일 이내
재점검 기준: 같은 계정·리전에서 같은 Prowler 검사 PASS, Session Manager 접속 정상
증적 위치: 변경 티켓, 보안 그룹 변경 CloudTrail 이벤트, 재점검 보고서
상태: 계획 → 조치 → 재점검
```

바로 조치할 수 없는 과제도 있습니다. 레거시 서버라서 패치를 다음 분기에야 할 수 있다면, 숨기지 말고 `처리 방식: 수용`으로 적은 뒤 **사유, 보완 통제, 재검토 기한, 승인자**를 남깁니다. 2.11.2 결함 사례가 정확히 이 기록이 없는 경우입니다.

> **완료 기준:** `CLOSED`나 `PASS` 표시만으로 과제를 닫지 않습니다. 재점검 결과, 증적 위치, 승인 기록 세 가지가 채워졌을 때 닫습니다.

## 5. 제로트러스트: 원칙을 점검 항목으로 바꾸기

KISA [제로트러스트 가이드라인 2.0](https://www.kisa.or.kr/2060204/form?postSeq=18&page=1)(2024-12)은 식별자·신원, 기기 및 엔드포인트, 네트워크, 시스템, 애플리케이션 및 워크로드, 데이터의 6개 핵심 요소와 **기존 → 초기 → 향상 → 최적화**의 4단계 성숙도를 제시합니다. 2025년 12월에는 성숙도 체크리스트를 실무에 적용하는 [해설서](https://www.kisa.or.kr/2060204/form?postSeq=21&page=1)가, 2026년 11월 6일에는 AI 에이전트의 입력 처리·도구 호출·작업 위임·외부 통신을 검증 지점으로 보는 [에이전틱 AI 제로트러스트 안내서](https://www.kisa.or.kr/2060204/form?postSeq=25&page=1)가 나왔습니다. OT에서 다룬 AI 에이전트 위협이 제로트러스트 문서 안으로 들어온 셈입니다.

1주차에 "Never Trust, Always Verify"를 개념으로 다뤘다면, 4주차에는 이 원칙을 **무엇을 근거로 계속 검증하는가**로 바꿔 봅니다. 핵심 요소마다 지금까지 만든 AWS 구성과 점검 도구를 붙여 보면, 우리가 이미 가진 근거와 비어 있는 근거가 함께 보입니다.

![KISA 제로트러스트 가이드라인 2.0의 여섯 핵심 요소별로 AWS에서 확인할 통제, 점검 근거와 도구, 대응하는 CNAPP 기능을 정리한 표 형식 그림](./images/05_zero_trust_cnapp_map.png)

| 핵심 요소 | 1~4주차에 만든 근거 | 비어 있기 쉬운 근거 |
| :--- | :--- | :--- |
| 식별자·신원 | IAM 역할, MFA(2주차), Access Analyzer(3주차) | 장기 미사용 권한의 정기 검토 기록 |
| 기기 및 엔드포인트 | 없음(클라우드 콘솔 밖 영역) | 관리 단말 여부, 단말 보안 상태 |
| 네트워크 | 보안 그룹·VPC 엔드포인트(2주차) | 세그먼트 간 허용 규칙의 근거 문서 |
| 시스템 | Session Manager 접속(2주차) | SSM 관리 밖 서버, 패치 기한 |
| 애플리케이션 및 워크로드 | Inspector·ECR 스캔(3주차) | 런타임 위협 탐지, 이미지 공급망 |
| 데이터 | S3 공개 차단·버전 관리(2주차) | 데이터 이벤트 기록 범위, 데이터 등급 |

AWS에서도 이 방향의 기능이 계속 나오고 있습니다. [Verified Access](https://aws.amazon.com/about-aws/whats-new/2025/02/aws-verified-access-zero-trust-resources-non-https-protocols)는 2025년 2월부터 HTTP(S)가 아닌 TCP·SSH·RDP 접근도 신원·기기 정보로 통제할 수 있고, IAM Identity Center는 2026년 11월 [VPC 엔드포인트와 네트워크 접근 제어](https://aws.amazon.com/about-aws/whats-new/2026/11/iam-identity-center-vpc-endpoints/)를 지원합니다. 기능을 다 켜는 것보다, 요소별로 **현재 단계와 판단 근거, 다음 단계로 가기 위한 과제 하나**를 적는 것이 이번 주의 실습입니다.

## 6. 통합 보안 모니터링: 탐지에서 담당자까지

W4-001에서 외부 SSH 접근을 제거해도, 이후 보안 그룹 규칙이 다시 열리면 대응이 필요합니다. 구성 변경이나 위협 탐지가 들어왔을 때 누가 알림을 받고, 어떤 근거로 정상 변경과 미승인 변경을 판단하는지 정합니다.

![워크로드 계정의 CloudTrail·Config·GuardDuty·Inspector·Security Hub 결과가 보안 도구 계정과 로그 보관 계정으로 모이고, EventBridge 규칙과 알림·티켓을 거쳐 담당자와 런북으로 이어지는 멀티 계정 모니터링 구조](./images/06_integrated_monitoring_architecture.png)

| 구성 | 역할 | 2025~2026 변화 |
| :--- | :--- | :--- |
| 로그 보관 계정 | 조직 CloudTrail·Config 기록을 S3에 모으고 접근을 최소화한다. | Control Tower 랜딩 존 4.0(2025-11)부터 Config·CloudTrail 통합을 선택적으로 구성하고 버킷을 분리한다. 2026-11부터 기존 S3 버킷으로도 로그를 보낼 수 있다. |
| 보안 도구 계정 | GuardDuty·Inspector 위임 관리자, Security Hub 통합 보기, Config aggregator | 새 Security Hub가 2025-12 GA. 기존 서비스는 Security Hub CSPM이라는 이름으로 계속 단독 사용할 수 있다. |
| 탐지 | GuardDuty, Inspector, Security Hub CSPM | GuardDuty Extended Threat Detection이 IAM·S3에서 EKS(2025-06), EC2·ECS(2025-12)까지 공격 시퀀스를 묶는다. 기능 자체는 기본 활성화되고 추가 요금이 없지만, 탐지 범위는 활성화한 보호 플랜에 따라 달라지며 해당 플랜 요금은 별도다. |
| 알림 | EventBridge → SNS·채팅·티켓 | AWS Chatbot의 이름이 Amazon Q Developer in chat applications로 바뀌었다(2025-02). |
| 장기 분석 | Security Lake(OCSF), SIEM | CloudTrail Lake는 2026-05-31부터 신규 고객을 받지 않는다. Audit Manager도 2026-04-30부터 신규 설정이 막혔다. |

[새 Security Hub](https://docs.aws.amazon.com/securityhub/latest/userguide/what-is-securityhub-v2.html)는 GuardDuty·Inspector·Macie·Security Hub CSPM의 신호를 OCSF 형식으로 모아 **노출(exposure)** 단위로 상관분석합니다. 과금도 [리소스 단위](https://aws.amazon.com/security-hub/pricing/)로 바뀌어, Essentials 플랜은 EC2 1대를 1단위로 계산합니다. 비용은 해당 리전의 현재 단가 × 리소스 단위 × 사용 시간으로 추산하고, Essentials 외 기능의 별도 요금도 확인합니다. 계정·리전별 30일 무료 체험이 있지만, 실습 계정에서 켤 때는 대상 리소스 수부터 확인합니다. 3주차에 쓴 [Security Hub CSPM 단독 요금](https://aws.amazon.com/security-hub/cspm/pricing/)은 지금도 검사 건수 기준입니다.

이전 기수 자료를 다시 볼 때 주의할 점도 있습니다. 6기·7기 4주차에 소개한 Audit Manager는 신규 계정·리전 설정이 제한되고, CloudTrail Lake는 신규 고객 가입이 중단됐습니다. 기존 조직 구성에서 추가 계정을 지원하는 범위는 각 공지를 확인합니다([Audit Manager 공지](https://docs.aws.amazon.com/audit-manager/latest/userguide/audit-manager-availability-change.html), [CloudTrail Lake 공지](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-lake-service-availability-change.html)). Audit Manager에는 원래 ISMS-P 프레임워크가 없었기 때문에, ISMS-P 증적은 Config 적합성 팩·Security Hub CSPM·Prowler 결과와 사람의 기록을 조합하는 방식이 현실적입니다.

### 실습 E: 알림 규칙을 만들기 전에 패턴부터 시험하기

[GuardDuty 심각도](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings-severity.html)는 Low 1.0–3.9, Medium 4.0–6.9, High 7.0–8.9, Critical 9.0–10.0입니다. 아래 패턴은 High 이상만 고릅니다. EventBridge의 [숫자 비교 연산](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-create-pattern-operators.html)을 썼습니다.

```json
{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": { "severity": [{ "numeric": [">=", 7] }] }
}
```

규칙을 바로 만들지 말고, [`test-event-pattern`](https://docs.aws.amazon.com/cli/latest/reference/events/test-event-pattern.html)으로 샘플 이벤트가 걸리는지 먼저 봅니다. 이 명령은 아무것도 만들지 않고 `true`나 `false`만 돌려줍니다. 강의 자료에는 심각도 8.0과 5.0짜리 샘플 이벤트를 하나씩 넣어 두었습니다.

```bash
aws events test-event-pattern \
  --event-pattern file://guardduty_high_pattern.json \
  --event file://sample_guardduty_event_high.json
```

[GuardDuty → EventBridge 문서](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings_eventbridge.html)에서 운영에 바로 영향을 주는 두 가지도 확인해 둡니다. 억제 규칙으로 자동 보관된 Finding은 EventBridge로 **전송되지 않습니다**. 그래서 억제 규칙도 예외 승인 대상입니다. 같은 Finding이 반복되면 기본 6시간 단위로 묶어 보내고, 관리자 계정에서 15분이나 1시간으로 바꿀 수 있습니다. 새 Security Hub의 결과를 EventBridge로 받을 때는 detail-type이 CSPM의 `Security Hub Findings - Imported`와 다른 [`Findings Imported V2`](https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-v2-cwe-event-rules.html)라는 점도 기억합니다.

| 알림 | 판단 기준 | 받는 사람 | 1차 행동(15분 안) | 에스컬레이션 |
| :--- | :--- | :--- | :--- | :--- |
| GuardDuty High 이상 | 샘플 여부, 영향 자원 소유자 | 보안 당번 | 관련 CloudTrail 이벤트와 자원 상태 확인 | 격리 필요 시 보안 책임자 승인 |
| Security Hub 노출 Finding | 인터넷 도달성, 자산 중요도 | 자원 소유자 | 노출 경로와 취약점 버전 확인 | 개선 과제 등록, 기한 지정 |
| Config 보안 그룹 변경 | 승인 티켓 존재 여부 | 변경 승인자 | 티켓과 CloudTrail 주체 대조 | 미승인 변경이면 사고 대응 절차 |

국내 사례로는 이전 기수에도 소개한 [11번가의 AWS 보안 모니터링 환경 구성](https://11st-tech.github.io/2021/10/01/aws-security1/)과 [우아한형제들의 Security Group 모니터링](https://techblog.woowahan.com/2665/)이 여전히 좋은 참고 자료입니다. 서비스 이름과 기능은 그 뒤로 많이 바뀌었으니 구조와 운영 방식 위주로 읽으세요.

> **운영·비용 경계:** 알림 규칙과 SNS 구독을 만드는 실습은 실습 계정에서만 합니다. 데이터 이벤트, Security Hub Essentials, GuardDuty 보호 플랜을 새로 켜면 사용량에 따라 요금이 생깁니다. 켜기 전에 대상 리소스 수와 기간을 정하고, 강의가 끝나면 지속 과금 항목을 다시 확인합니다.

## 7. CNAPP: 4주 동안 다룬 통제를 한 장의 지도로

CNAPP(Cloud-Native Application Protection Platform)는 클라우드 설정, 권한, 워크로드 보안 기능을 통합하는 플랫폼입니다. 데이터 보안(DSPM)과 코드·IaC 점검까지 포함하는 경우도 있습니다. 도입 범위를 검토할 때는 아래 기능을 같은 자산 목록에 연결해 어떤 증적을 확보할 수 있는지 확인합니다. [CSA의 클라우드 보안 용어 정리](https://cloudsecurityalliance.org/blog/2022/05/20/know-your-cloud-security-acronyms-cwpp-cspm-ciem-and-cnapp/)

| 기능 | 답하는 질문 | AWS 네이티브 | 오픈소스 예시 (2026-11 기준 최신 버전) |
| :--- | :--- | :--- | :--- |
| CSPM | 설정이 기준을 벗어났나? | Security Hub CSPM, AWS Config | Prowler 5.51.0, Steampipe v2.5.1 |
| CIEM | 권한이 과하거나 쓰이지 않나? | IAM Access Analyzer | Cloudsplaining 0.9.1 |
| CWPP | 워크로드에 취약점·위협이 있나? | Inspector, GuardDuty Runtime Monitoring | Falco 0.45.2, Trivy v0.76.2 |
| DSPM | 민감 데이터가 어디 있고 누가 접근하나? | Macie | 널리 쓰이는 오픈소스는 드묾 |
| 코드·IaC | 배포 전에 위험을 막았나? | Inspector Code Security | Checkov 3.4.6 |

> **보안 도구도 공급망 자산입니다:** 2026년 3월에는 Trivy v0.69.4가 악성 버전으로 배포되고 `trivy-action`·`setup-trivy`의 태그가 탈취됐습니다([Aqua Security 공식 보안 권고](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)). 점검 도구의 버전도 자산 목록에 올리고, GitHub Actions는 검증된 전체 커밋 SHA로 고정합니다. 호출하는 하위 Action과 내려받는 바이너리의 버전·서명도 확인하고, 도구 업데이트에 변경관리 절차를 적용합니다.

> **도입 질문:** CNAPP 제품을 검토할 때 "무엇을 대체하는가"보다 "어떤 근거를 자동으로, 같은 자산 목록 위에서 보여주는가"를 먼저 묻습니다. 자산 목록이 다르면 같은 대시보드 안에서도 숫자가 맞지 않습니다.

## 8. 실습 정리와 과제

| 실습 | 시간 | 결과물 |
| :--- | :--- | :--- |
| A. 자산 스냅샷 | 15분 | 자산 목록 5행 이상, SSM 관리 밖 서버 목록 |
| B. Prowler ISMS-P 요약 | 20분 | `ismsp_summary.md`(모의 데이터 가능) |
| C. ISMS-P 증적 매핑표 | 15분 | 7개 인증기준의 자동 근거·수동 증적·담당자 |
| D. 개선 과제 카드 | 15분 | 과제 3건(위험도·처리 방식·기한·재점검 기준) |
| E. 알림 흐름도 | 10분 | 패턴 시험 결과와 런북 1개 |

**과제:** 다음 주차 전까지 위 결과물 네 가지(자산 목록, ISMS-P 요약과 MANUAL 항목 5개의 증적 계획, 개선 과제 카드 3건, 알림 흐름도와 런북)를 제출합니다. 공유 전에 계정 ID·ARN·내부 IP는 마스킹합니다.

## 9. 이번 주 체크리스트

- □ 점검 대상 계정·리전 목록과 제외 사유를 적었다.
- □ Resource Explorer·Config·SSM 중 어디서 자산이 빠지는지 비교했다.
- □ Prowler ISMS-P 결과를 FAIL·PASS·MANUAL·예외로 나눠 읽었다.
- □ 금융권 예시에서 CSP 평가 범위, 금융회사 자체 통제 증적, 사후보고 기산일을 확인했다.
- □ PASS가 인증기준 충족을 뜻하지 않는 이유를 설명할 수 있다.
- □ 개선 과제를 검사(원인) 단위로 묶고 관련 인증기준을 모두 적었다.
- □ 도구의 심각도와 우리 환경의 위험도를 구분해 매겼다.
- □ 수용한 위험에 사유·보완 통제·기한·승인자를 남겼다.
- □ 제로트러스트 핵심 요소별로 현재 근거와 비어 있는 근거를 적었다.
- □ 알림마다 받는 사람, 판단 기준, 1차 행동을 정했다.
- □ 실습 중 켠 서비스와 지속 과금 항목을 정리했다.

5기부터 8기까지 4주차는 취약점 점검, 자산 식별, ISMS-P, 보안 모니터링이라는 같은 뼈대를 유지했습니다([7기 4주차](https://twodragon.tistory.com/682), [8기 4주차](https://twodragon.tistory.com/705)). 이번 9기에는 자산 목록, 점검 결과, 개선 과제, 재점검 증적을 같은 리소스와 변경 티켓으로 연결합니다. 다음 시간에는 이 기준을 여러 AWS 계정에 적용하는 Control Tower와 SCP 기반 거버넌스를 다룹니다.
