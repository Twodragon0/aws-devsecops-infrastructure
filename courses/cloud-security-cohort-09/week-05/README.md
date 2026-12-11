# 클라우드 시큐리티 9기 5주차 패키지

- 주제: AWS Control Tower와 SCP로 여러 계정의 감사 로그 지키기. OU·계정 지도, Control Tower 통제 유형, 추적 변경(`StopLogging`·`DeleteTrail`·`UpdateTrail`·`PutEventSelectors`)을 거부하고 `aws:PrincipalArn`으로 예외를 두는 SCP, S3 데이터 이벤트로 읽기 기록 입증, 알림 후 15분 런북. 2026-11-27 보강: 제로트러스트 거버넌스 지도(QueryPie Zero Trust Framework V4 참고 재구성, NIST SP 800-207 원칙 연결)와 ISMS-P 인증기준 증적 위치, 같은 탐지를 Datadog 로그 질의와 Splunk SPL로 쓰는 SIEM 절, 개요도와 멀티 계정 감사 로그 구성도. 4주차 개선 과제 W4-002의 후속이다.
- 상태: 발행 완료 (2026-11-27, https://twodragon.tistory.com/716). 원고는 검토·사실 확인을 마친 이 폴더의 `post.md`가 원본이며(강사용 진행안은 비공개), 나머지는 그 원본에서 만든 게시·강의용 산출물이다. 실습 자료는 모두 가상 값이고 실제 계정 ID·버킷 이름은 쓰지 않았다.
- 형식은 4주차 패키지와 같다: 도식(draw.io/SVG/PNG) + 티스토리 본문 내보내기 + 강의 슬라이드.

## 파일

| 경로 | 용도 |
| :--- | :--- |
| [`post.md`](post.md) | 원고 원본(제목·태그 포함). 이 폴더에 복사본을 두지 않는다 |
| 강사용 진행안 (비공개, 이 저장소에는 없음) | 120분 강사용 진행안과 실습지(실습 A~D, 평가 기준) |
| `tistory_body.md` / `tistory_body.html` / `tistory_preview.html` | 티스토리 본문(제목·태그 제외) Markdown, HTML 모드용 HTML, 로컬 미리보기 |
| `images/00_*.png` ~ `10_*.png` | 게시용 도식 11장 (05·09·10은 1800×1125, 07은 1800×1494, 나머지는 1800×1013). `.svg`는 편집·확대용. 00 개요도, 08 제로트러스트 거버넌스 지도, 09 Datadog·Splunk 같은 탐지, 10 멀티 계정 감사 로그 구성도가 2026-11-27 추가분 |
| `diagrams/00_week5_all_in_one.drawio` + 개별 11개 | draw.io 편집 원본 (`00_week5_all_in_one`은 전체 묶음, `00_week5_overview`는 개요도 한 장) |
| `lab/mock_monitoring_events.json` · `lab/monitoring_runbook.md` | 강의안 실습 C와 일치하는 모의 이벤트 E1~E7, 실습 C2의 Datadog 질의·SPL 예시(`siem_examples`), 15분 런북 예시 |
| `scripts/build_diagrams.py` | 도식 재생성(SVG·PNG·draw.io). 글자 폭 추정으로 잘림을 검사하며 경고가 있으면 종료 코드 1 |
| `scripts/export_tistory.py` | 원고 원본 → 티스토리 본문·HTML·미리보기 생성. 도식 삽입 위치의 기준 문장이 원고에서 정확히 한 번 나오지 않으면 종료 코드 1 |
| `lecture/build_slides.py` → `week5_slides.html`, `week5_slides.pdf` | 강의 슬라이드 25장(개요도로 시작, 도식 번호를 붙인 진행표, 20분 × 5 블록, 발표 노트 포함)과 PDF. 구성도(10)는 화살표 ①~⑦을 발표 노트에서 순서대로 설명한다. 발표 중 `N` 키로 노트 표시 |

## 재생성

```bash
# 저장소 루트에서 (rsvg-convert, pandoc, Google Chrome 필요)
python3 courses/cloud-security-cohort-09/week-05/scripts/build_diagrams.py
python3 courses/cloud-security-cohort-09/week-05/scripts/export_tistory.py
python3 courses/cloud-security-cohort-09/week-05/lecture/build_slides.py
```

`build_slides.py`는 HTML을 쓴 뒤 Chrome 헤드리스로 PDF까지 만든다. Chrome이 없으면 PDF 단계만 건너뛴다. 직접 만들 때는 다음과 같다.

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer \
  --print-to-pdf="$PWD/courses/cloud-security-cohort-09/week-05/lecture/week5_slides.pdf" \
  "file://$PWD/courses/cloud-security-cohort-09/week-05/lecture/week5_slides.html"
```

원고를 고친 뒤에는 `export_tistory.py`만 다시 실행하면 된다. 도식 문구를 고쳤다면 `build_diagrams.py` → `build_slides.py` 순서로 실행한다(슬라이드에 PNG가 내장된다).

## 티스토리 반영 순서 (HTML 모드)

1. 글쓰기 화면에서 모드를 **HTML**로 바꾸고 `tistory_body.html` 내용을 붙여 넣는다. 제목은 원고 첫 줄, 카테고리는 `보안 강의 (Course)`, 태그는 원고 마지막 줄의 해시태그 10개(`클라우드시큐리티9기, AWSControlTower, AWSOrganizations, SCP, RCP, CloudTrail, S3데이터이벤트, SIEM, 제로트러스트, DevSecOps`)를 쓴다.
2. 본문의 `<img src="./images/*.png">` 열한 곳에 같은 이름의 PNG를 편집기에서 업로드하고 상대 경로를 업로드된 URL로 바꾼다. 상대 경로를 남기면 이미지가 보이지 않는다. 순서: 00 5주차 한눈에 보기(인사·수업 안내 아래) → 01 1~5주차 흐름(지난 네 주 표 아래) → 08 제로트러스트 거버넌스 지도(거버넌스 큰 그림) → 10 멀티 계정 감사 로그 구성도(1절 첫 문단) → 02 계정 지도(1절 둘째 문단) → 03 통제 유형(1절 끝) → 04 SCP가 막는 것과 입증할 것(2절) → 07 SCP·RCP 적용 범위(2절 끝) → 05 로그 흐름과 계정별 판정(3절) → 09 Datadog·Splunk 같은 탐지(4절) → 06 처음 15분 런북(5절). 10은 전체 참조 구성도이고 02는 계정마다 확인할 항목에 집중한 그림이라 둘 다 둔다.
3. **임시저장** 후 미리보기에서 표 5개, 코드 블록 3개, 링크, 이미지 11장을 확인한다. 기본 모드로 전환하면 표 서식이 바뀔 수 있으니 HTML 모드에서 저장한다.
4. 발행 전에 아래 "게시 전 확인"을 끝낸다.

## 게시 전 확인

- [ ] 발행 직전에 원고의 AWS·Datadog·Splunk·Cloudflare·NIST·PIPC·GitHub 링크가 열리는지 다시 본다.
- [ ] 강의 날짜와 참석 플랫폼은 강사가 확정한 뒤 공지한다(원고·강의안에는 10:00–12:00만 적었다).
- [x] 발행 후 `../README.md`의 5주차 행에 티스토리 글 번호(716)를 넣고 상태를 "게시"로 바꿨다.

## 확인하지 못한 것

- 실제 AWS 계정에서 SCP 부착, 거부 이벤트 발생, S3 데이터 이벤트 수집과 Datadog 도착을 시연하지 않았다. 슬라이드와 도식의 기록은 모두 강의안의 가상 시나리오(E1~E7, 주문·정산 계정)다.
- Datadog 질의와 SPL은 문서의 필드 이름(`@evt.name`, `@error.kind`, `eventName`, `errorCode`)으로 쓴 예시이며, 실제 Datadog 조직이나 Splunk 인스턴스에서 실행해 보지 않았다. Datadog 기본 규칙의 정확한 질의 조건은 공개 문서에 없어 확인하지 못했다.
- Splunk Add-on for AWS 문서는 Splunk가 운영하는 GitHub Pages(`splunk.github.io`)를 링크했다. `docs.splunk.com` 해당 페이지는 자동 확인에서 403을 반환했다. Splunk 무료 교육 페이지도 자동 확인에서 403이 나와 강의안에 링크하지 않았다.
- ISMS-P 항목 번호·이름은 PIPC가 게시한 인증기준 안내서(2023.11.23) 기준이다. 작성일 현재 ISMS-P 누리집은 임시 중단 상태라 그곳에서는 확인하지 못했다.
- 데이터 이벤트 요금은 S3 전달 기준 10만 건당 0.10달러(CloudTrail 요금 페이지, 2026-11-27 확인)만 적었고, 리전별 요율은 발행 전에 다시 확인하도록 안내한다.
