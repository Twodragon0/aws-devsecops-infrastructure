# 9기 4주차 자료 조사 결과 (2026-11-20 기준)

출처 표기: **1차**는 정부·KISA·AWS·도구 공식 문서, **2차**는 언론·법무법인·블로그 정리입니다. `미확인`은 1차 출처로 확인하지 못한 내용입니다. 강의나 글에서 2차 출처 내용을 인용할 때는 표현을 한 단계 낮춰 씁니다.

## 1. 이전 기수 4주차 글

| 기수 | 글 | 게시일 | 구성 요약 |
| :--- | :--- | :--- | :--- |
| 5기 4회차 | [AWS 취약점 점검 및 ISMS 대응 가이드](https://twodragon.tistory.com/630) | 2024-05-01 | ISMS-P, ChatGPT 활용 점검, 보안 모니터링, 다음 주 Control Tower 준비 |
| 6기 4주차 | [AWS 자산식별 및 ISMS-P 대응 가이드](https://twodragon.tistory.com/642) | 2024-11-01 | 자산 식별(with ChatGPT), 금융보안원 클라우드 참고서, 보안 모니터링 |
| 7기 4주차 | [AWS 취약점 점검 및 ISMS 대응 가이드](https://twodragon.tistory.com/682) | 2025-05-09 | 위 구성 + CNAPP(CSPM·CWPP·CIEM), CloudTrail → Config → SNS/Lambda → Security Hub 흐름 |
| 8기 4주차 | [통합 보안 취약점 점검 및 ISMS-P 인증 대응 실무](https://twodragon.tistory.com/705) | 2025-12-19 | 통합 점검·자동화, Zero-Trust, 통합 모니터링, CNAPP, Datadog SIEM |
| 9기 3주차 | [AWS 보안 점검과 FinOps를 한 장의 운영표로](https://twodragon.tistory.com/714) | 2026-11-06 | 다음 시간 예고: 운영표의 미확인 항목을 개선 과제로 연결 |

공통점: 네 기수 모두 10:00–12:00, "근황·과제 피드백 → 점검·자산 식별·ISMS-P → 모니터링 → 실습 정리" 순서였고, **명령어나 단계별 실습은 없었다.** 9기 4주차는 이 공백을 실습 스크립트와 모의 데이터로 채웠다.

## 2. 국내 제도와 가이드

| 항목 | 내용 | 상태 | 출처 |
| :--- | :--- | :--- | :--- |
| 정보통신망법·시행령 개정 | ISMS 강화인증, 서면·현장 병행 심사, 기술심사, 인증취소 사유 확대, 침해사고 24시간 신고, 직권조사 | 2026-10-01 시행 | 2차: [법률신문](https://www.lawtimes.co.kr/news/articleView.html?idxno=219835), [태평양](https://www.bkl.co.kr/law/insight/newsletter/6793) |
| 개인정보 보호법 개정 | 징벌적 과징금(전체 매출 10% 이내, 요건 있음), CPO 이사회 의결, 유출 가능성 통지 | 2026-09-11 시행 | 1차: [국가법령정보센터 개정문](https://www.law.go.kr/lsRvsDocListP.do?lsId=011357) |
| ISMS-P 의무 인증 조항 | 대상 기준은 대통령령으로 위임 | 2027-07-01 시행 예정, 대상 기준 미확정 | 2차: 법률신문(광장) 2026-09-17 |
| 인증제 실효성 강화방안 | 3단계 인증, 강화기준 20개, 예비심사·기술심사, 중대결함 100일 | 2026-04-10 발표안 | 1차: [정책브리핑](https://www.korea.kr/news/policyNewsView.do?newsId=148962457) |
| 인증 고시 | 2024-07-24 일부개정이 현행, 인증기준 101개 | 현행 | 1차: [국가법령정보센터](https://www.law.go.kr/행정규칙/정보보호및개인정보보호관리체계인증등에관한고시) |
| ISMS-P 누리집 | 2026-11-17부터 임시 중단, 안내서는 공공데이터포털 | 진행 중 | 1차: [KISA 공지](https://www.kisa.or.kr/401/form?postSeq=3799) |
| 제로트러스트 가이드라인 | 2.0(2024-12-03)이 최신. 6개 핵심 요소, 4단계 성숙도 | 현행 | 1차: [KISA](https://www.kisa.or.kr/2060204/form?postSeq=18&page=1). 단계 이름은 2차 출처 기준이므로 PDF 원문 대조 권장 |
| 제로트러스트 후속 문서 | 성숙도 모델 해설서(2025-12-18), OT 안내서(2025-12-22), 에이전틱 AI 안내서(2026-11-06) | 현행 | 1차: [해설서](https://www.kisa.or.kr/2060204/form?postSeq=21&page=1), [에이전틱 AI](https://www.kisa.or.kr/2060204/form?postSeq=25&page=1) |
| 2026 주통 상세가이드 | 클라우드 CA-01~19(상 7, 중 12), 웹 서비스 WEB-01~26 신설. CSP 중립. 교육 자료 배포는 권장하지 않음 | 2025-12-24 게시 | 1차: [KISA](https://www.kisa.or.kr/2060204/form?postSeq=22&page=1) |
| 금융보안원 상용 클라우드컴퓨팅서비스 보안 안내서 | 기존 보안 관리 참고서의 개정판. CSP 9곳, 8개 분야 47개 기준 | 2026-08-28 게시 | [금융보안원](https://www.fsec.or.kr/bbs/detail?bbsNo=12056&menuNo=222) |
| KISA 클라우드 취약점 점검 가이드 | 진단항목 39종(2024-06 개정), 구성요소 기준 | 현행 | 원 게시처 isms.kisa.or.kr은 누리집 중단으로 접속 불가 |

**ISMS-P 인증기준 항목 정의·증적·결함 사례**는 KISA 인증기준 안내서 내용을 담은 Prowler 5.50.0 매핑 파일(`kisa_isms_p_2023_korean_aws.json`)의 `AuditChecklist`, `AuditEvidence`, `NonComplianceCases` 필드에서 인용했다.

### 금융권 클라우드 도입·감독 근거

| 항목 | 확인한 근거 | 공식 출처 |
| :--- | :--- | :--- |
| 이용 절차 및 사후보고 | 제14조의2와 별표 2의2~2의4. 중요도 평가, CSP 평가, 업무연속성 및 안전조치, 위원회 심의·의결. 제4항 보고 사유 발생일부터 3개월 이내, 시행세칙 제2조의4 및 별지 제6호서식 | [전자금융감독규정](https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq=2100000282622), [제14조의2 조문](https://www.law.go.kr/LSW/admRulSideInfoP.do?admRulSeq=2100000254312&chrClsCd=010201&docCls=jo&joBrNo=02&joNo=0014&urlMode=admRulScJoRltInfoR), [시행세칙](https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq=2200000108629) |
| 금융보안원 이용 가이드 | 2025-05-22 개정. 레그테크와 CSP 안전성 평가 통합지원시스템을 안내 | [금융보안원 이용 가이드](https://www.fsec.or.kr/bbs/detail?bbsNo=11691&menuNo=222) |
| 금융감독원 CPC | Central Point of Contact. 감독·검사 자료요구 담당 창구를 단일화한 제도 | [금융감독원 제도 도입 안내](https://www.fsc.go.kr/no010101/68624) |
| 내부 업무망 SaaS 망분리 예외 | 2026-04-20 시행. 처리 정보 제한, 침해사고대응기관 평가, 단말 보호 및 반기별 이행 평가 등 적용 | [금융위원회·금융감독원 시행 안내](https://www.fsc.go.kr/no010101/86745) |
| CSP 대표평가 고도화 | 2026-11-06 발표. 시범평가 후 사전협의한 제공자 대상으로 2027년부터 기술점검 범위 확대 계획 | [금융보안원 보도자료](https://www.fsec.or.kr/bbs/detail?bbsNo=12136&menuNo=69) |
| 전자금융기반시설 취약점 분석·평가 | 2026년 금융보안원 기준에 클라우드 관리체계 신설. 금융위의 자산 식별·관리 및 평가 주기·범위 개정안은 2026-11-18 예고, 2027년 1분기 시행 목표 | [금융보안원 평가 기준 개정](https://www.fsec.or.kr/bbs/detail?bbsNo=11848&menuNo=69), [금융위 규정변경예고](https://fsc.go.kr/po040301/view?noticeId=4189), [금융위 시행 계획](https://fsc.go.kr/no010101/88162) |

2026-11-20 기준 공개 게시물과 규정의 조문을 확인했다. CPC의 기관별 제출 메뉴와 CSP 안전성 평가 통합지원시스템의 로그인 영역은 확인 범위 밖이다.

## 3. 보호나라 보안공지와 사건 (2026-10-15 ~ 11-20)

| 날짜 | 내용 | 출처 |
| :--- | :--- | :--- |
| 10-03 | 최근 사이버공격 대비 기업 보안강화 권고(SSRF로 클라우드 인증정보 경로 접근 차단, 임시 인증정보, 로그 시간 동기화) | [보호나라 72207](https://www.boho.or.kr/kr/bbs/view.do?bbsId=B0000133&menuNo=205020&nttId=72207) |
| 10-22 | PHP2Shell 기업 대응 수칙(CVE-2026-109618·109619) | [보호나라 72230](https://www.boho.or.kr/kr/bbs/view.do?bbsId=B0000133&menuNo=205020&nttId=72230) |
| 11-07 | OpenSSH 보안 업데이트(CVE-2026-123158, musl·PAM 미사용 환경) | [보호나라 72288](https://www.boho.or.kr/kr/bbs/view.do?bbsId=B0000133&menuNo=205020&nttId=72288) |
| 11-09 | 금융보안원 정보보호 상시평가 시스템에서 비정상 접근과 일부 행정서식 등 유출 확인 | 1차: [금융보안원 11월 10일 발표](https://www.fsec.or.kr/bbs/detail?bbsNo=12144&menuNo=69) |
| 기타 | React 서버 컴포넌트(CVE-2026-126187), NGINX, Redis, VMware, Fortinet, Synology NAS 랜섬웨어, Next.js(CVE-2026-96889, 10-20) | [보호나라 목록](https://www.boho.or.kr/kr/bbs/list.do?menuNo=205020&bbsId=B0000133) |

오프닝용 숫자: 2025년 침해사고 신고 2,383건(전년 대비 +26.3%, 과기정통부·KISA 2026-01-27 발표, 2차 보도 기준). 2026 상반기 1,236건(+19.5%). ISMS 계열 인증기업 침해사고 531건 대비 인증 취소 0건(2021~2026 상반기, 의원실 자료 2차 보도)은 출처가 약해 슬라이드에서는 쓰지 않았다.

## 4. AWS·도구 변화 (2025~2026)

| 항목 | 내용 | 시점 | 출처 |
| :--- | :--- | :--- | :--- |
| 새 Security Hub | GA, OCSF·노출 상관분석, 리소스 단위 과금. 기존은 Security Hub CSPM으로 계속 단독 사용 | 2025-12-02 | [what's new](https://aws.amazon.com/about-aws/whats-new/2025/12/security-hub-near-real-time-risk-analytics), [요금](https://aws.amazon.com/security-hub/pricing/) |
| Security Hub 서울 단가 | MonitoredEC2 시간당 $0.0056944(720시간 환산 약 $4.10) | Price List 2026-11-19 | AWS Price List API |
| Security Hub EventBridge | CSPM `Security Hub Findings - Imported`, 새 Security Hub `Findings Imported V2` | 현행 | [문서](https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-v2-cwe-event-rules.html) |
| Control Tower | 랜딩 존 4.0: Config·CloudTrail 통합 선택, 버킷 분리, Security OU 선택 / 기존 S3 버킷 로그 전달 | 2025-11-17 / 2026-11-18 | [2025 릴리스](https://docs.aws.amazon.com/controltower/latest/userguide/2025-all.html), [what's new](https://aws.amazon.com/about-aws/whats-new/2026/11/control-tower-existing-s3-log-bucket/) |
| GuardDuty Extended Threat Detection | IAM·S3(2024-12) → EKS(2025-06) → EC2·ECS(2025-12), 추가 비용 없음 | 현행 | [문서](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-extended-threat-detection.html) |
| GuardDuty 심각도 | Low 1.0–3.9, Medium 4.0–6.9, High 7.0–8.9, Critical 9.0–10.0 | 현행 | [문서](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings-severity.html) |
| Audit Manager | 2026-04-30부터 신규 고객 불가, 한국 프레임워크 없음 | 유지보수 모드 | [공지](https://docs.aws.amazon.com/audit-manager/latest/userguide/audit-manager-availability-change.html) |
| CloudTrail Lake | 2026-05-31부터 신규 고객 불가 | 현행 | [공지](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-lake-service-availability-change.html) |
| Resource Explorer | 검색·뷰 무료, 조직 단위 검색, `tag:none`, 쿼리당 최대 1,000건 | 현행 | [문법](https://docs.aws.amazon.com/resource-explorer/latest/userguide/using-search-query-syntax.html) |
| AWS Config K-ISMS 적합성 팩 | Config 규칙 115개를 K-ISMS 통제에 매핑 | 현행 | [문서](https://docs.aws.amazon.com/config/latest/developerguide/operational-best-practices-for-k-isms.html) |
| AWS Chatbot | Amazon Q Developer in chat applications로 이름 변경 | 2025-02 | [문서](https://docs.aws.amazon.com/chatbot/latest/adminguide/service-rename.html) |
| re:Invent 2026 | 11/30–12/4 라스베이거스, re:Inforce는 별도 개최 없이 통합(보안 집중일 12/3) | 예정 | [FAQ](https://aws.amazon.com/events/reinvent/faqs/) |
| Prowler | 5.51.0(2026-11-19). AWS 검사 662개, ISMS-P 프레임워크 4.4.0부터 | 현행 | [릴리스](https://github.com/prowler-cloud/prowler/releases/tag/5.51.0) |
| Trivy 공급망 침해 | v0.69.4 악성 배포, trivy-action·setup-trivy 태그 탈취 | 2026-03 | [OSV GHSA-69fq-xp46-6x23](https://osv.dev/vulnerability/GHSA-69fq-xp46-6x23) |

## 5. 로컬에서 직접 확인한 것

- Prowler 5.50.0 매핑 집계: 101개(16/64/21), 자동 검사 연결 한글판 27개·영문판 26개, 고유 검사 562개 중 461개가 2.10.2, 한글판 `2.4.5` ID 끝 공백(데이터 오류).
- Prowler 컴플라이언스 CSV: `<출력>/compliance/<파일명>_<프레임워크>.csv`, 구분자 `;`, 대문자 헤더, 자동 검사 없는 기준은 `STATUS=MANUAL`·`CHECKID=manual`.
- `--compliance`는 해당 프레임워크에 매핑된 검사만 실행(`checks_loader.py`).
- 스크립트가 쓰는 AWS API와 응답 필드는 botocore 1.40.61 서비스 모델로 확인. 실제 AWS 호출은 하지 않았다.
- 글의 외부 링크 41개 중 39개 HTTP 200. `isms.kisa.or.kr`(누리집 중단, DNS 미응답)은 개인정보 포털 링크로 교체, `fsec.or.kr`은 연결 재설정(원격 조회로는 존재 확인).
