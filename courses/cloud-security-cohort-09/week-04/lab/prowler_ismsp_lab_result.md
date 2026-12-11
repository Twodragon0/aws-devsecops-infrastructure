# 4주차 실습 기록: 실습 계정 Prowler ISMS-P 스캔

- 실행 시각: 2026-11-20 22:12 KST (스캔 약 7분)
- 도구: Prowler 5.50.0, `prowler aws --compliance kisa_isms_p_2023_korean_aws -f ap-northeast-2 -M csv html`
- 대상: 강의 실습 계정(SSO 프로필, 계정 ID는 기록하지 않음), 리전 필터 `ap-northeast-2`. IAM·CloudFront 같은 글로벌 서비스 결과는 `us-east-1`로 표기되어 함께 포함됨
- 방식: 읽기 전용 스캔. 아무 설정도 바꾸지 않았고, 원본 CSV·HTML은 저장소 밖(`/tmp/week4-prowler-local`, 소유자만 접근)에 있으며 보관 여부는 운영자가 결정한다(재부팅 시 사라질 수 있음)
- 요약 생성: `scripts/prowler_ismsp_to_tasks.py` (개선 과제는 검사 단위, 증적은 인증기준 단위)

## 숫자

| 항목 | 값 |
| :--- | ---: |
| 실행된 검사 | 555 |
| 결과를 낸 검사 | 164 |
| Finding 행 (PASS / FAIL / MANUAL) | 423 (279 / 140 / 4) |
| FAIL 심각도 | critical 2 · high 22 · medium 76 · low 40 |
| FAIL이 많은 서비스 | s3 49, iam 26, cloudwatch 18, cloudtrail 9, apigateway 7, cloudfront 6 |
| 개선 과제 후보 (FAIL 검사 단위) | 86 |
| 컴플라이언스 CSV의 인증기준 수 | 95 / 101 |
| 수동 증적 필요 (자동 검사 없음) | 74 |

## 강의에서 쓸 관찰

1. **FAIL 140행이 과제 86건으로 묶입니다.** 같은 검사가 여러 인증기준에 걸려 중복 계산되는 것을 검사 단위로 정리한 결과입니다. S3 관련 FAIL이 가장 많았고, 그다음이 IAM이었습니다.
2. **인증기준 101개 중 CSV에는 95개만 나타났습니다.** 자동 검사가 매핑된 27개 항목 가운데 6개(2.5.2, 2.6.3, 2.6.4, 2.6.6, 2.8.5, 2.10.9)는 연결된 검사가 이 계정·리전에서 결과를 내지 않아 행 자체가 없습니다. 결과가 없는 것은 PASS가 아니라 `점검 대상 없음` 또는 `범위 밖`으로 기록해야 합니다.
3. **PASS 279행이 있어도 `관리적 증적 별도 확인` 항목은 1개뿐입니다.** FAIL이 하나라도 있는 인증기준은 개선 과제 후보로 분류되기 때문입니다. 인증기준 단위로 보면 PASS 개수보다 남은 FAIL과 수동 증적이 먼저 보입니다.
4. **critical·high 과제는 대부분 IAM입니다.** 관리자 권한 정책, 루트·사용자 하드웨어 MFA, 역할의 confused deputy 방지 조건 등입니다. 보안 그룹·EC2는 이 리전에 자원이 없어 결과가 없었습니다(자산 스냅샷의 EC2 0대와 일치).

## 개선 과제 후보 상위 (critical·high)

| 과제ID | CheckId | 심각도 | 관련 인증기준 | 자원 수 |
| :--- | :--- | :--- | :--- | ---: |
| W4-001 | `iam_aws_attached_policy_no_administrative_privileges` | critical | 2.5.1, 2.5.5, 2.5.6, 2.10.2 | 1 |
| W4-002 | `iam_root_hardware_mfa_enabled` | critical | 2.5.3, 2.5.5, 2.10.2 | 1 |
| W4-003 | `iam_role_cross_service_confused_deputy_prevention` | high | 2.5.1, 2.5.6, 2.10.2 | 14 |
| W4-004 | `iam_role_administratoraccess_policy` | high | 2.5.1, 2.5.5, 2.5.6, 2.10.2 | 2 |
| W4-005 | `cloudfront_distributions_default_root_object` | high | 2.6.2, 2.10.2 | 1 |
| W4-006 | `guardduty_is_enabled` | high | 2.10.1, 2.10.2 | 1 |
| W4-007 | `iam_group_administrator_access_policy` | high | 2.5.1, 2.5.5, 2.5.6, 2.10.2 | 1 |
| W4-008 | `iam_user_hardware_mfa_enabled` | high | 2.5.3, 2.10.2 | 1 |

## FAIL 행이 많은 인증기준

| 인증기준 | FAIL 행 |
| :--- | ---: |
| 2.10.2 클라우드 보안 | 115 |
| 2.10.1 보안시스템 운영 | 33 |
| 2.11.3 이상행위 분석 및 모니터링 | 28 |
| 2.9.4 로그 및 접속기록 관리 | 24 |
| 2.5.1 사용자 계정 관리 | 22 |
| 2.5.6 접근권한 검토 | 22 |
| 2.12.1 재해·재난 대비 안전조치 | 15 |
| 2.9.3 백업 및 복구관리 | 14 |

## 해석의 한계

- 리전 필터 때문에 다른 리전의 리소스는 평가하지 않았다. 멀티 리전 계정이라면 `-f` 없이 다시 돌리거나 리전별로 나눠 실행한다.
- Prowler 검사 결과는 설정 상태의 신호다. 실제 악용 여부, 업무상 승인 여부, 보완 통제는 별도 근거로 확인한다.
- 이 기록은 강의용 요약이며 자원 식별자(ARN·버킷 이름·역할 이름)는 담지 않았다. 과제 카드를 만들 때는 원본 CSV의 `RESOURCE_UID`를 보되, 공유본에는 별칭을 쓴다.

## 다음 행동

- 원고 실습 B의 모의 데이터 흐름과 같은 명령으로 재현된다. 강의 데모에서는 이 요약의 숫자를 보여 주고, 원본 CSV는 화면에 띄우지 않는다.
- 상위 과제 가운데 하나(예: 루트 하드웨어 MFA)를 실습 D의 과제 카드 예시로 바꿔 쓸 수 있다. 처리 방식과 승인자를 반드시 적는다.
- 재점검은 같은 프로필·리전·프레임워크로 다시 실행해 `improvement_tasks.csv`의 과제ID가 사라지는지 본다.
