# 오프라인 실습: 설정 변경과 객체 접근 증거 구분하기

같은 버킷에 대해 “설정을 바꾸는 API가 호출됐는가?”와 “객체를 읽었는가?”에 각각 답한다. [3주차 공개 강의](https://twodragon.tistory.com/714?category=1057789)의 증거 기록 방법을 [합성 로그](events.json)로 연습한다. 파일은 CloudTrail의 일부 필드만 본뜬 학습 자료이며, `coverage`는 실습용 수집 범위 표시다. 실습에는 `jq`와 로컬 파일이 필요하다.

## 1. 검토 대상 버킷의 관리 이벤트 찾기

이 문서의 디렉터리에서 실행한다.

```sh
jq -r '.Records[]
  | select(.eventCategory == "Management"
      and .eventSource == "s3.amazonaws.com"
      and .eventName == "PutBucketVersioning"
      and .requestParameters.bucketName == "demo-evidence-bucket")
  | [.eventTime, .awsRegion, .userIdentity.principalId, .eventName]
  | @tsv' events.json
```

예상 결과는 한 행이다. UTC 09:00에 서울 리전에서 `training-role-a`가 호출한 `PutBucketVersioning`을 기록한다. 09:10 행의 대상 버킷은 다르다. 이 행은 호출 기록이다. 호출이 성공했는지는 원본 이벤트의 오류 필드 등을 별도로 확인하고, 현재 버전 관리 설정은 별도의 설정 증거로 확인한다. 합성 로그에는 성공 여부를 판정하는 필드가 없다.

## 2. 객체 읽기 여부 기록하기

```sh
jq '.coverage.dataEventsIncluded' events.json
```

예상 출력은 `false`다. 이번 자료는 객체 데이터 이벤트를 수집하지 않았으므로 객체 읽기 여부는 **미확인**으로 기록한다.

| 질문 | 근거 | 기록할 결론 |
| --- | --- | --- |
| 버전 관리 변경 API가 호출됐는가? | 대상 버킷과 일치하는 관리 이벤트 한 행 | 시각·리전·주체·API 이름 기록 |
| 객체를 읽었는가? | 수집 범위에 데이터 이벤트가 없음 | 미확인. 해당 자원·기간의 데이터 이벤트가 추가로 필요 |
