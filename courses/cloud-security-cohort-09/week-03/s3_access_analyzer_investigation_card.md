# 3주차 실습 조사 카드: 기존 S3 버킷의 외부 공유 가능성

- 조회 시각: 2026-11-06 23:42 KST
- 계정·리전: 강의 실습 계정, `ap-northeast-2`
- 대상: 기존 S3 버킷 `twodragon`
- 분석기: 활성 `ACCOUNT` 외부 접근 분석기 `account-external-access`
- 변경 여부: 읽기 전용 조회만 수행

| 근거 | 확인 결과 | 해석 범위 |
| --- | --- | --- |
| Access Analyzer `list-findings`에서 대상 버킷 ARN으로 필터 | Finding 0건 | 현재 분석기가 보고한 외부 접근 Finding이 없음. 실제 객체 접근 여부의 증거는 아님 |
| S3 Public Access Block | 네 설정 모두 `true` | 공개 ACL·정책의 허용을 차단하는 설정 |
| S3 `get-bucket-policy-status` | `IsPublic=false` | 현재 버킷 정책의 AWS 공개 판정 |
| 버킷 정책 | 허용 주체는 AWS 청구 보고서·CloudTrail·CloudFront 서비스. 조건이 있는 문장은 계정 또는 배포 ARN으로 제한됨 | 서비스 주체에 대한 허용을 인터넷 전체 공개와 혼동하지 않음 |
| 버전 관리 | `Enabled` | 객체 복구에 도움을 주지만 공개 접근 판정과는 별개 |
| CloudTrail Event history, 서울 리전 | 대상 버킷 이름으로 조회 시 `PutBucketLifecycle` 1건. `PutBucketPolicy` 이벤트는 조회되지 않음 | 최근 90일 관리 이벤트의 조회 범위에 한정. S3 객체 읽기·쓰기는 별도 데이터 이벤트 확인 필요 |

**판정:** 조회 시점에 이 버킷의 공개 정책 또는 Access Analyzer 외부 공유
Finding은 확인되지 않았습니다. 이는 객체 접근이 한 번도 없었다는 뜻이 아닙니다.
업무상 공유 허용 여부와 실제 객체 사용 이력은 담당자의 정책 검토 및 기존 S3
데이터 이벤트 수집 범위를 확인한 뒤 별도로 판단해야 합니다.

**재현 명령:** 아래 명령은 조회만 수행합니다. `PROFILE`과 `REGION`은 실습
환경에 맞게 지정합니다.

```bash
aws s3api get-public-access-block --bucket twodragon --profile "$PROFILE"
aws s3api get-bucket-policy-status --bucket twodragon --profile "$PROFILE"
aws s3api get-bucket-versioning --bucket twodragon --profile "$PROFILE"
aws accessanalyzer list-analyzers --type ACCOUNT --profile "$PROFILE" --region "$REGION"
aws accessanalyzer list-findings --analyzer-arn "$ANALYZER_ARN" \
  --filter '{"resource":{"eq":["arn:aws:s3:::twodragon"]}}' \
  --profile "$PROFILE" --region "$REGION"
aws cloudtrail lookup-events --lookup-attributes AttributeKey=ResourceName,AttributeValue=twodragon \
  --profile "$PROFILE" --region "$REGION"
```
