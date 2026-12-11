# GuardDuty 샘플 Finding 생성 결과

- 확인 날짜: 2026-11-07 KST
- 계정·리전: `6175****6252` (마스킹), `ap-northeast-2`
- GuardDuty 탐지기: 활성 상태
- 생성 방법: AWS CLI `guardduty create-sample-findings` 공식 샘플 기능
- Finding 유형: `Backdoor:EC2/DenialOfService.Tcp`
- Finding ID: `11c09f2520ac48fa89aee85d4a576227`
- 생성 시각: 2026-11-07 09:59:54 KST
- 심각도: `8.0`
- 검증: `guardduty get-findings`에서 `Service.AdditionalInfo.Value`가 `{"sample":true}`임을 확인

이 결과는 GuardDuty가 만든 **모의 Finding**입니다. 실제 EC2 인스턴스나
서비스 거부 공격의 증거가 아닙니다. GuardDuty S3 Protection은 이 확인 시점에
`DISABLED`였으며, 이번 샘플 유형은 S3 탐지를 검증하지 않습니다.

## 재조회

```bash
aws guardduty get-findings \
  --region ap-northeast-2 \
  --detector-id 0ebf86b8f44a63b04adfc724991bc3c6 \
  --finding-ids 11c09f2520ac48fa89aee85d4a576227 \
  --query 'Findings[].{Type:Type,Sample:Service.AdditionalInfo.Value,Severity:Severity}'
```

공식 안내: https://docs.aws.amazon.com/guardduty/latest/ug/sample_findings.html
