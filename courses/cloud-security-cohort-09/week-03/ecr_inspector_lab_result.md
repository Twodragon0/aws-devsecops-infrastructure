# 3주차 실습 결과: ECR 이미지와 Amazon Inspector

- 확인 시각: 2026-11-06 23:42 KST
- 리전: `ap-northeast-2`
- 프라이빗 ECR 저장소: `week3-cloud-security/test`
- 이미지: `alpine:3.16.9`의 `linux/amd64` 이미지를
  `alpine-3.16.9-demo-20261106` 태그로 업로드
- ECR 이미지 digest: `sha256:0db9d004361b106932f8c7632ae54d56e92c18281e2dd203127d77405020abf6`
- ECR 스캔 설정: 해당 저장소에 한정한 강화 스캔 `SCAN_ON_PUSH`
- Inspector 활성 범위: ECR `ENABLED`; EC2·Lambda `DISABLED`

| 조회 항목 | 실제 결과 |
| --- | --- |
| ECR `describe-image-scan-findings` | `COMPLETE`, `CRITICAL` 1건 |
| Inspector `list-findings` | `ACTIVE` 1건, 유형 `PACKAGE_VULNERABILITY` |
| Finding 제목·ID | `Platform End Of Life`, `IN-DISCONTINUED-001` |
| 첫 탐지·마지막 관찰 | 2026-11-06 23:42:26 KST |

이 Finding은 Alpine 3.16 기반 운영체제의 **지원 종료**를 알립니다. Inspector의
설명상 이 Finding은 정보 제공 목적입니다. 특정 CVE의 악용이나 실제 침해를
입증하지 않으며, 이 이미지를 실행하는 서비스도 배포하지 않았습니다.
`SCAN_ON_PUSH`에서는 업로드 시 스캔이 완료되지만 지속 재검사는 하지 않습니다.

강의에서는 저장소·태그·digest를 고정해 ECR 스캔 완료 상태와 Inspector 원본
Finding을 대조하세요. 강의가 끝나면 이미지와 지속 과금 항목의 정리 여부를
검토하세요.

**강의 후 예정 작업(2026-11-07):** Inspector의 ECR 스캔 유형을 비활성화하고
상태가 `DISABLED`로 바뀌었는지 확인합니다. ECR 이미지·저장소 및 레지스트리
스캔 규칙의 정리는 별도로 결정합니다. 현재는 아무것도 비활성화하지 않았습니다.

## 2026-11-07 재생성 확인

- 리전과 저장소: `ap-northeast-2`, `week3-cloud-security/test`
- 새 이미지 태그: `alpine-3.16.9-demo-20261107`
- 새 이미지 digest: `sha256:0823d9361296a812639b997727a487d8487403250051db9856dca677af11024e`
- 기본 이미지: `alpine:3.16.9` (`linux/amd64`); 식별용 OCI 라벨만 추가해 빌드하고 ECR에 업로드. 이미지를 실행하지 않음
- ECR `describe-image-scan-findings`: `COMPLETE`, `CRITICAL` 1건
- Inspector `list-findings`: 새 digest에 대한 `ACTIVE` / `PACKAGE_VULNERABILITY` / `CRITICAL` Finding 1건, 제목 `Platform End Of Life`, 첫 탐지 2026-11-07 10:00:40 KST

기존 이미지와 Finding도 유지되어 있습니다. 재생성 확인 시점에 Inspector ECR은
`ENABLED`였고, 저장소의 강화 스캔 규칙은 `SCAN_ON_PUSH`였습니다. 위의
비활성화 계획은 아직 실행하지 않았습니다.

## 2026-11-07 지원 버전으로 재검사

- 재현용 Dockerfile: `scripts/inspector-remediated/Dockerfile`
- 기본 이미지: `alpine:3.24.4` (`linux/amd64`)
- 새 이미지 태그: `alpine-3.24.4-remediated-20261107`
- 새 이미지 digest: `sha256:7b3d8bb569b6da0a8265183934644eb84800a32cecfb0630b9f5c9c914619453`
- ECR 강화 스캔: 2026-11-07 10:39:51 KST `COMPLETE`; `imageScanFindings.findings`는 빈 배열
- Inspector `list-findings`: 같은 저장소의 기존 Alpine 3.16 이미지 두 건만 `ACTIVE`; 새 digest의 Finding은 없음

Alpine 3.24는 2026-11-07 확인 시점에 Alpine과 Inspector의 지원 대상입니다.
이 결과는 새 테스트 이미지의 스캔 결과이며, 기존 Alpine 3.16 이미지 두 개를
교체하거나 삭제하지는 않았습니다. 실행 중인 워크로드를 이 이미지로 전환하는
작업도 수행하지 않았습니다.

## 2026-11-07 Alpine 3.16 테스트 이미지 정리

- 사용 여부 점검: 두 이미지의 ECR `imageLastRecordedPullTime`은 비어 있었고,
  서울 리전의 ECS 클러스터·활성 작업 정의, EKS 클러스터, 이미지 기반 Lambda,
  활성 Batch 작업 정의가 없었습니다. 프로젝트 코드에서 이미지 태그·digest를
  참조한 곳은 이 실습 기록뿐이었습니다.
- 점검 범위: `lastRecordedPullTime` 공백만으로 사용 이력이 전혀 없었다고
  단정할 수 없습니다. 다른 리전·외부 계정 사용까지 전수 조사한 결과는 아닙니다.
- 조치: `alpine-3.16.9-demo-20261106` 및
  `alpine-3.16.9-demo-20261107` 이미지를 각각 digest로 ECR에서 삭제했습니다.
  `batch-delete-image` 응답의 `failures`는 빈 배열이었습니다.
- 검증: ECR 저장소에는 `alpine-3.24.4-remediated-20261107`만 남았고,
  삭제한 두 이미지의 Inspector Finding은 모두 `CLOSED`로 전환됐습니다.
