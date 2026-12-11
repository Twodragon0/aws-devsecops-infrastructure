# 클라우드 시큐리티 9기 4주차 패키지

- 주제: 자산 식별, 통합 취약점 점검(Prowler ISMS-P), 금융권 클라우드 평가·보고(CSP·CPC), ISMS-P 증적과 제도 변화, 위험 평가와 개선 과제, 제로트러스트, 통합 모니터링, CNAPP
- 상태: 2026-11-20 작성한 **게시 전 초안**. 모의 데이터 검증에 더해 `twodragon` SSO 계정의 서울 리전 읽기 전용 자산 조회와 Prowler ISMS-P 스캔을 실행했다. 공유 가능한 범위·집계는 `lab/aws_sso_live_practice.md`와 `lecture/week4_lecture_guide.md`에 기록했다. 실제 Finding 원본은 저장소 밖에 접근 제한으로 보관한다.
- 형식은 3주차 패키지와 같다: 원고 + draw.io/SVG/PNG 도식 + 실습 자료 + 조사 기록.

## 파일

| 경로 | 용도 |
| :--- | :--- |
| `post.md` | 원고 원본(제목·메타 포함) |
| `tistory_body.md` / `tistory_body.html` / `tistory_preview.html` | 티스토리 본문(제목·메타 제외) Markdown, HTML 모드용 HTML, 로컬 미리보기 |
| `images/01_*.png` ~ `07_*.png` | 게시용 도식 7장 (01–04·06은 1800×1013, 05는 1800×1125, 07은 1800×2283). `.svg`는 편집·확대용 |
| `diagrams/00_week4_all_in_one.drawio` + 개별 7개 | draw.io 편집 원본 |
| `scripts/build_diagrams.py` | 도식 재생성(SVG·PNG·draw.io). 글자 폭 추정으로 잘림을 검사하며 경고가 있으면 종료 코드 1 |
| `scripts/export_tistory.py` | 원고 → 티스토리 본문·HTML·미리보기 생성 |
| `scripts/week4-readonly-asset-inventory.sh` | 실습 A 읽기 전용 자산 스냅샷 |
| `scripts/prowler_ismsp_to_tasks.py` + `scripts/tests/` | 실습 B Prowler ISMS-P CSV → 요약·개선 과제 후보표 변환기와 단위 테스트(모의 데이터 포함) |
| `lab/week4_lab_worksheet.md` | 실습 A~E 워크시트, 제출 과제 |
| `lab/aws_sso_live_practice.md` | AWS SSO 실계정에서 외부 SSH 노출 후보를 읽기 전용으로 조사하는 보충 실습 계획·기록 양식 |
| [AWS DevSecOps 4주차 Security Hub·Prowler 실습 PR](https://github.com/Twodragon0/aws-devsecops-infrastructure/pull/196) | 내일 선택적으로 실행할 CloudFormation 템플릿과 Prowler 연동 절차. 현재 초안 PR이며 배포 전 검증만 완료 |
| `lab/asset_inventory_template.csv` | 자산 목록 양식(예시 3행) |
| `lab/guardduty_high_pattern.json`, `lab/sample_guardduty_event_*.json` | 실습 E EventBridge 패턴과 샘플 이벤트(심각도 8.0 / 5.0) |
| `lecture/build_slides.py` → `week4_slides.html`, `week4_slides.pdf` | 강의 슬라이드 37장(발표 노트 포함)과 PDF |
| `lecture/week4_lecture_guide.md` | 2시간 진행안, 준비 체크리스트, 예상 질문 |
| `research/week4_references.md` | 자료 조사 결과와 출처 등급 |

## 재생성

```bash
# 저장소 루트에서
python3 courses/cloud-security-cohort-09/week-04/scripts/build_diagrams.py
python3 courses/cloud-security-cohort-09/week-04/scripts/export_tistory.py
python3 courses/cloud-security-cohort-09/week-04/lecture/build_slides.py
python3 -m unittest discover -s courses/cloud-security-cohort-09/week-04/scripts/tests
```

PDF는 Chrome 헤드리스로 만들었다.

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer \
  --print-to-pdf="$PWD/courses/cloud-security-cohort-09/week-04/lecture/week4_slides.pdf" \
  "file://$PWD/courses/cloud-security-cohort-09/week-04/lecture/week4_slides.html"
```

## 티스토리 반영 순서 (HTML 모드)

1. 글쓰기 화면에서 모드를 **HTML**로 바꾸고 `tistory_body.html` 내용을 붙여 넣는다. 제목은 원고 첫 줄, 카테고리는 `보안 강의 (Course)`, 태그는 원고 상단 목록을 쓴다.
2. 본문의 `<img src="./images/0N_*.png">` 일곱 곳에 같은 이름의 PNG를 편집기에서 업로드하고 상대 경로를 업로드된 URL로 바꾼다. 상대 경로를 남기면 이미지가 보이지 않는다. 순서: 01 흐름도(도입부) → 02 자산 식별(1절) → 07 금융권 클라우드 도입(2절) → 03 자동 점검 범위(2절) → 04 개선 과제(4절) → 05 제로트러스트(5절) → 06 통합 모니터링(6절).
3. **임시저장** 후 미리보기에서 표 14개, 코드 블록, 체크리스트(`□`로 변환됨), 이미지 7장을 확인한다. 기본 모드로 전환하면 표 서식이 바뀔 수 있으니 HTML 모드에서 저장한다.
4. 발행 전에 아래 "게시 전 확인"을 끝낸다.

## 게시 전 확인

- [x] 강의 시간은 운영자 확인(2026-11-20)에 따라 이전 기수와 같은 10:00–12:00을 유지한다. 요일은 글에 쓰지 않는다.
- [x] 2026-11-20 22:00 재확인. KISA 공지에는 11-17 「ISMS-P 누리집 서비스 임시 중단 및 인증 현황 안내」(3799) 이후 ISMS-P 관련 새 공지가 없고, `isms.kisa.or.kr`은 여전히 응답하지 않는다. 금융위 보도자료 최신은 11-18 전자금융기반시설 취약점 평가 개선 예고(88162)와 금융보안원 침해사고 조사 지시(88152)로 원고와 같다. 발행일이 늦어지면 같은 항목을 다시 본다(`research/week4_references.md`).
- [ ] 실제 리소스가 있는 허가된 실습 계정에서 보안 그룹 변경·승인 증적 대조를 완료한다. 현재 연결된 계정에는 외부 SSH 후보가 없으며, 본문에 제시한 결과 예시는 **모의 데이터**다.
- [x] 2026-11-20 22:00 AWS Price List API(`AWSSecurityHub`, ap-northeast-2, publicationDate 2026-11-19)에서 `APN2-MonitoredEC2` $0.0056944/instance-hr 확인. 원고의 "시간당 약 $0.0057, 월 약 $4.10"은 그대로 둔다.
- [x] 다음 주 예고(Control Tower·SCP 거버넌스)는 운영자 확인(2026-11-20)으로 유지한다.

## 확인하지 못한 것

- AWS CLI 2.41.2에서 SSO 로그인, 읽기 전용 자산 조회 9개, Prowler ISMS-P 스캔을 실제 계정에서 확인했다. 다만 서울 리전에 EC2와 보안 그룹이 0건이라 노출 자산의 변경·승인 증적 대조는 실계정에서 검증하지 못했고, 본문의 Finding 예시는 모의 데이터로 유지했다(실계정 요약은 `lab/prowler_ismsp_lab_result.md`).
- CPC와 CSP 안전성 평가 통합지원시스템의 로그인 화면, 기관별 제출 메뉴와 실제 접수 경로는 확인 범위에 포함하지 않았다. 강의 자료에는 공개 원문과 절차 근거를 연결했다.
- KISA 제로트러스트 2.0 성숙도 단계 이름(기존·초기·향상·최적화)은 2차 출처 기준이다.
