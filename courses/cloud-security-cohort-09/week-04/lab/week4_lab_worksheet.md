# 클라우드 시큐리티 9기 4주차 실습 워크시트

> **원칙:** 모든 실습은 **읽기 전용 조회**가 기본입니다. 서비스를 새로 켜거나 설정을 바꾸지 않습니다. 결과가 없으면 `미설정`, `미실행`, `권한 부족`, `범위 밖`을 구분해 적고, 실제 계정이 없으면 `모의 데이터`로 표시한 뒤 제공된 샘플로 진행합니다.

명령은 모두 `aws-devsecops-infrastructure` 저장소 루트에서 실행합니다. `PROFILE`, `ACCOUNT_ID`는 각자의 실습 값으로 바꿉니다.

## 실습 A. 자산 목록 만들기 (15분)

```bash
bash courses/cloud-security-cohort-09/week-04/scripts/week4-readonly-asset-inventory.sh \
  --profile "$PROFILE" --region ap-northeast-2 --expect-account "$ACCOUNT_ID" \
  --out-dir ./week4-inventory
```

- 결과: `./week4-inventory/*.json`과 `inventory_summary.md`
- `asset_inventory_template.csv`에 **최소 5행**을 채웁니다. `예:` 행은 형식 참고용이며 실제 결과로 교체합니다.
- `SKIP`이 나온 항목은 원인(미설정·권한 부족·범위 밖)을 비고에 적습니다. SKIP은 자원이 없다는 증거가 아닙니다.
- 조회가 성공했지만 리소스가 0건이면 **실계정 결과 0건**으로 제출하고, 5행 작성 연습은 모의 데이터임을 표시해 별도 작성합니다. 실제 자산이 있는 것처럼 채우지 않습니다.

**확인 질문**

1. 점검 도구가 보는 리전과 실제 활성 리전이 같은가?
2. Config 기록 범위 밖의 리소스 유형이 있는가? (고급 쿼리는 기록된 리소스만 조회)
3. 실행 중인 EC2 중 SSM 관리 노드가 아닌 것은? 그 서버의 패치·소프트웨어 근거는 어디서 얻는가?

## 실습 B. Prowler ISMS-P 점검과 결과 요약 (20분)

```bash
prowler --version
prowler aws --list-compliance | grep -i isms
prowler aws --list-compliance-requirements kisa_isms_p_2023_korean_aws | head -40

# 허가된 실습 계정에서만 실행. --compliance는 해당 프레임워크에 매핑된 검사만 실행합니다.
prowler aws --profile "$PROFILE" --region ap-northeast-2 \
  --compliance kisa_isms_p_2023_korean_aws \
  --output-formats csv html --output-directory ./week4-prowler
```

- 기본 결과: `./week4-prowler/prowler-output-<계정>-<시각>.csv`
- 컴플라이언스 결과: `./week4-prowler/compliance/prowler-output-<계정>-<시각>_kisa_isms_p_2023_korean_aws.csv`

```bash
python3 courses/cloud-security-cohort-09/week-04/scripts/prowler_ismsp_to_tasks.py \
  ./week4-prowler/compliance/prowler-output-*_kisa_isms_p_2023_korean_aws.csv \
  --findings-csv "$(ls ./week4-prowler/prowler-output-*.csv | head -1)" \
  --out-dir ./week4-ismsp
```

스캔을 실행할 수 없으면 모의 데이터로 같은 흐름을 연습합니다.

```bash
python3 courses/cloud-security-cohort-09/week-04/scripts/prowler_ismsp_to_tasks.py \
  courses/cloud-security-cohort-09/week-04/scripts/tests/fixtures/sample_kisa_isms_p_2023_korean_aws.csv \
  --findings-csv courses/cloud-security-cohort-09/week-04/scripts/tests/fixtures/sample_findings.csv \
  --out-dir ./week4-ismsp-sample
```

| 상태 | 뜻 | 다음 행동 |
| :--- | :--- | :--- |
| `FAIL` | 자동 검사가 설정 위험을 찾음 | 검사(원인) 단위로 개선 과제 후보에 올림 |
| `PASS` | 해당 자동 검사를 통과 | 인증기준의 나머지 요구(정책·절차·검토 기록)는 별도 확인 |
| `MANUAL` | 자동 검사가 연결되지 않은 인증기준 | 실습 C의 수동 증적 목록으로 넘김 |
| 예외(MUTED) | mutelist로 제외한 결과 | 승인자·사유·기한이 있는 예외인지 확인 |

실계정 스캔을 제출할 때는 프로필·리전·Prowler 버전·실행 시각·출력된 고유 인증기준 수를 함께 기록합니다. 인증기준 101개 중 출력에 나타난 기준만 집계하며, 나오지 않은 기준은 PASS로 간주하지 않습니다. 실제 Finding CSV에는 계정·자원 식별자가 있으므로 공유본은 마스킹하고 원본은 접근을 제한해 보관합니다.

## 실습 C. ISMS-P 증적 매핑표 (15분)

| 인증기준 | 자동 근거 (도구·검사) | 사람이 만드는 증적 | 담당자 | 보관 위치 | 확인 주기 | 상태 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1.2.1 정보자산 식별 | Resource Explorer·Config 인벤토리 (Prowler 자동 검사 0개) | 자산 분류 기준, 보안등급, 자산 실사 내역 | | | | |
| 1.2.3 위험 평가 | Prowler·Inspector 결과 (위협·취약점 입력값) | 위험관리 계획서, 위험평가 결과, 경영진 승인 | | | 연 1회 이상 | |
| 2.5.6 접근권한 검토 | Access Analyzer 미사용 접근, IAM 자격 증명 보고서 | 검토 기준·이력, 후속 조치 내역 | | | | |
| 2.9.4 로그 및 접속기록 관리 | CloudTrail 추적·Session Manager 로깅 검사 | 로그관리 절차, 보존 기간 기준 | | | | |
| 2.10.2 클라우드 보안 | Prowler·Security Hub CSPM·Config 규칙 | 보안 설정 기준, 변경 승인 기록, 계약서(책임 분담) | | | | |
| 2.11.2 취약점 점검 및 조치 | Inspector·ECR 스캔 검사 | 점검 계획서, 결과 보고서, 조치계획·이력, 미조치 승인 | | | | |
| 2.11.3 이상행위 분석 및 모니터링 | GuardDuty·CloudWatch 경보 검사 | 판단 기준·임계치, 대응 증거 | | | | |

## 실습 D. 개선 과제 카드 3건 (15분)

위험도는 `영향도(1~3) × 가능성(1~3)`으로 계산합니다. 6 이상은 높음, 3~4는 중간, 1~2는 낮음입니다.

```text
과제ID: W4-001
CheckId: ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_22
관련 ISMS-P 항목: 2.6.1, 2.6.2, 2.6.6, 2.10.2
자원: sg-0aaa1111example, sg-0bbb2222example (모의 데이터)
소유자 / 노출 경로: platform-team / 인터넷 → SSH(22)
위험도: 영향도 3 × 가능성 2 = 6 (높음)
처리 방식: 조치 — SSH 인바운드 제거, Session Manager로 접속 전환 (2주차 구성)
담당자 / 승인자 / 기한: 플랫폼 담당 / 보안 책임자 / 7일 이내
재점검 기준: 같은 계정·리전에서 같은 Prowler 검사가 PASS, Session Manager 접속 정상
증적 위치: 변경 티켓, SG 변경 CloudTrail 이벤트, 재점검 보고서
상태: 계획
```

바로 조치할 수 없는 과제는 `처리 방식: 수용`으로 적고 **사유, 보완 통제, 재검토 기한, 승인자**를 함께 남깁니다.

## 실습 E. 알림 흐름도와 런북 (10분)

GuardDuty 심각도 구간은 Low 1.0–3.9, Medium 4.0–6.9, High 7.0–8.9, Critical 9.0–10.0입니다. 아래 패턴은 High 이상을 고릅니다.

```json
{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": { "severity": [{ "numeric": [">=", 7] }] }
}
```

규칙을 만들지 않고 패턴만 시험할 때는 `test-event-pattern`을 씁니다. 결과가 `true`면 매칭입니다.

```bash
aws events test-event-pattern --profile "$PROFILE" --region ap-northeast-2 \
  --event-pattern file://courses/cloud-security-cohort-09/week-04/lab/guardduty_high_pattern.json \
  --event file://courses/cloud-security-cohort-09/week-04/lab/sample_guardduty_event_high.json
```

- 억제 규칙으로 자동 보관된 Finding은 EventBridge로 전송되지 않습니다. 억제 규칙도 예외 승인 대상입니다.
- 같은 Finding의 후속 발생은 기본 6시간 단위로 묶여 전송됩니다(15분·1시간으로 변경 가능, 관리자 계정).

**런북 템플릿**

| 항목 | 작성 내용 |
| :--- | :--- |
| 알림 이름 / 조건 | 예: GuardDuty High 이상 |
| 수신자 / 채널 | |
| 1차 판단 기준 (15분 내) | 샘플 여부, 영향 자원 소유자, 관련 CloudTrail 이벤트 |
| 조치 / 격리 승인 조건 | |
| 에스컬레이션 | |
| 종결 기준 / 기록 위치 | |

## 제출 과제

1. 자산 목록 CSV (5행 이상, `미확인`·`범위 밖` 표기 포함)
2. Prowler ISMS-P 요약 (`ismsp_summary.md`, 모의 데이터 가능)과 MANUAL 항목 5개의 증적 계획
3. 개선 과제 카드 3건
4. 알림 흐름도 1장과 런북 1개

**보충 실습:** [AWS SSO 실계정의 외부 SSH 노출·변경 증적 조사](./aws_sso_live_practice.md)를 할 수 있습니다. 노출 후보가 없으면 `0건` 조회 증거와 범위를 제출하고, 변경·승인 증적 및 과제 카드는 모의 W4-001로 작성합니다. 보충 실습의 제출 기준은 계정·리전·시각, 조회 성공/실패, 규칙 근거, 승인 기록 확인 여부, 재점검 기준입니다.

결과물에 계정 ID, ARN, 내부 IP 같은 식별 정보가 있으면 공유 전에 마스킹합니다. 생성형 AI로 정리할 때도 마찬가지입니다.
