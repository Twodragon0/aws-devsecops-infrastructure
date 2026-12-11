# 클라우드 시큐리티 9기 8주차 패키지

- 주제: 보안 운영 자동화 기초부터 통합 설계까지. 앞부분은 기초와 실습(보안 운영 자동화와 이벤트 기반 대응의 네 칸, 세 등급, 내 노트북의 minikube + Calico + Falco로 탐지 → 라우팅 → 자동 증거 수집 → 사람 승인(제한 시간) → 격리 → 복구), 뒷부분은 1~7주차 산출물을 가상 주문·정산 서비스 하나의 통합 보안 설계서(여섯 층 × 통제·로그·담당·근거)로 모으고, 같은 흐름을 AWS(EventBridge의 GuardDuty 규칙, Security Hub CSPM과 Security Hub의 구분, Systems Manager Automation `aws:approve`, Step Functions 콜백)로 옮긴 뒤 탁상 훈련과 사후 개선(NIST SP 800-61 Rev. 3)으로 과정을 닫는다.
- 상태: 게시 전 초안 (2026-12-11 개편, 초판 2026-11-27). 원고는 이 폴더의 `post.md`가 원본이며(강사용 진행안은 비공개), 나머지는 그 원본에서 만든 게시·강의용 산출물이다. 블록 3~5의 조직·계정·역할·로그는 모두 가상 값이고 계정 ID는 문서용 `123456789012`만 썼다. 실습 A의 출력은 실측이다.
- 실습 키트: [`EKS/k8s/incident-response-lab`](../../../EKS/k8s/incident-response-lab/) — 원고의 실습을 Docker + minikube에서 그대로 실행하고 검증하는 `run-lab.sh`.
- 형식은 7주차 패키지와 같다: 도식(draw.io/SVG/PNG) + 티스토리 본문 내보내기 + 강의 슬라이드. 마지막 주라 다음 주 예고 대신 과정 마무리(감사 인사와 계속 연습할 것)로 끝난다.

## 파일

| 경로 | 용도 |
| :--- | :--- |
| [`post.md`](post.md) | 원고 원본(제목·태그 포함). 이 폴더에 복사본을 두지 않는다 |
| 강사용 진행안 (비공개, 이 저장소에는 없음) | 120분 강사용 진행안과 실습지(실습 A 로컬 대응 실측, 실습 B~E, 역할 카드, 주입 이벤트 I1–I10, 평가 기준) |
| `tistory_body.md` / `tistory_body.html` / `tistory_preview.html` | 티스토리 본문(제목·태그 제외) Markdown, HTML 모드용 HTML, 로컬 미리보기 |
| `images/00_*.png` ~ `09_*.png` | 게시용 도식 10장 (폭 1800). 07은 사고 대응 단계·질문·도구·실행 주체와 노트북·AWS 두 갈래 흐름을 한 장에 모은 지도, 08·09는 시퀀스 다이어그램. 02~06·08·09 위쪽에는 7주차와 같은 DevOps 8단계 색 띠를 깔고 다루는 단계만 색으로 남겼다(일프로 ‘데브옵스 한방정리’ 구성 참고). `.svg`는 편집·확대용 |
| [`EKS/k8s/incident-response-lab`](../../../EKS/k8s/incident-response-lab/) | 실습 A 키트(공개). 산출물은 키트 폴더의 `.out/`(git 제외) |
| `diagrams/00_week8_all_in_one.drawio` + 개별 10개 | draw.io 편집 원본 |
| `scripts/build_diagrams.py` | 도식 재생성(SVG·PNG·draw.io). 글자 폭 추정으로 잘림을 검사하며 경고가 있으면 종료 코드 1 |
| `scripts/export_tistory.py` | 원고 원본 → 티스토리 본문·HTML·미리보기 생성. 도식 삽입 위치의 기준 문장이 원고에서 정확히 한 번 나오지 않으면 종료 코드 1 |
| `lecture/build_slides.py` → `week8_slides.html`, `week8_slides.pdf` | 강의 슬라이드 29장(20분 × 5 블록, 발표 노트 포함)과 PDF. 발표 중 `N` 키로 노트 표시. 아웃트로는 텍스트만(사이트 주소, 채널 주소, 구독 문구) |

## 재생성

```bash
# 저장소 루트에서 (rsvg-convert, pandoc, Google Chrome 필요)
python3 courses/cloud-security-cohort-09/week-08/scripts/build_diagrams.py
python3 courses/cloud-security-cohort-09/week-08/scripts/export_tistory.py
python3 courses/cloud-security-cohort-09/week-08/lecture/build_slides.py
```

`build_slides.py`는 HTML을 쓴 뒤 Chrome 헤드리스로 PDF까지 만든다. Chrome이 없으면 PDF 단계만 건너뛴다. 직접 만들 때는 다음과 같다.

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer \
  --print-to-pdf="$PWD/courses/cloud-security-cohort-09/week-08/lecture/week8_slides.pdf" \
  "file://$PWD/courses/cloud-security-cohort-09/week-08/lecture/week8_slides.html"
```

원고를 고친 뒤에는 `export_tistory.py`만 다시 실행하면 된다. 도식 문구를 고쳤다면 `build_diagrams.py` → `build_slides.py` 순서로 실행한다(슬라이드에 PNG가 내장된다).

## 티스토리 반영 순서 (HTML 모드)

1. 글쓰기 화면에서 모드를 **HTML**로 바꾸고 `tistory_body.html` 내용을 붙여 넣는다. 제목은 원고 첫 줄, 카테고리는 `보안 강의 (Course)`, 태그는 원고 마지막 줄의 해시태그 10개(`클라우드시큐리티9기, 보안자동화, 사고대응, 탁상훈련, Falco, minikube, GuardDuty, EventBridge, SystemsManager, DevSecOps`)를 쓴다.
2. 본문의 `<img src="./images/NN_*.png">` 열 곳에 같은 이름의 PNG를 편집기에서 업로드하고 상대 경로를 업로드된 URL로 바꾼다. 상대 경로를 남기면 이미지가 보이지 않는다. 순서: 00 한눈에 보기(수업 시간 문단 뒤) → 01 1~8주차 통합 지도(지난 일곱 주 표 아래) → 07 보안 운영 자동화 지도(1절 세 등급 문단 뒤) → 08 실습 시퀀스(2절 recover 문단 뒤) → 02 통합 보안 설계서(3절 여섯 층 표 아래) → 03 자동화와 승인 경계(4절 세 등급 문장 뒤) → 09 AWS 승인 시퀀스(5절 “읽을 곳이 세 군데” 문단 뒤) → 04 탁상 훈련 타임라인(8절 주입 이벤트 표 아래) → 05 역할과 결정 권한(8절 역할 카드 문단 뒤) → 06 사후 개선 루프(9절 카드 문장 뒤). 티스토리 편집기는 `<thead>`를 표 밖 문단으로 떼어 내므로 붙여 넣기 전에 머리글 행을 굵은 첫 행(`<td><strong>`)으로 바꾼다.
3. **임시저장** 후 미리보기에서 표 7개, 코드 블록 6개(bash 1, JSON 2, YAML 1, 출력 2), 링크, 이미지 10장을 확인한다. 기본 모드로 전환하면 표 서식이 바뀔 수 있으니 HTML 모드에서 저장한다.
4. 발행 전에 아래 "게시 전 확인"을 끝낸다.

## 게시 전 확인

- [x] 5주차 글(티스토리 716), 6주차 글(티스토리 717), 7주차 글(티스토리 718)을 복습 표 행과 도식 01 칩에 반영했다.
- [ ] 상태에 민감한 사실을 발행 직전에 다시 대조한다: Incident Manager(2025-11-07부터 신규 고객 중단)와 CloudTrail Lake(2026-05-31부터 신규 고객 중단)의 가용성 변경 페이지, Security Hub CSPM과 Security Hub의 이벤트 `detail-type`, `aws:approve` 제한 시간(기본 7일·최대 30일), Detective 생성형 AI 요약 문구, Security Incident Response의 AI 조사 에이전트 범위, Incident Detection and Response의 대상 지원 플랜.
- [ ] 발행 직전에 docs.aws.amazon.com, csrc.nist.gov, nvlpubs.nist.gov, aws.amazon.com(Security Blog·What's New), tech 블로그 링크가 열리는지 다시 본다.
- [ ] 뉴스 문단(2026-11-26 tech 블로그 다이제스트가 인용한 AWS Security Blog의 EMA 글)은 발행 시점에 원문을 다시 열어 정정이나 내용 변경이 없는지 확인한다.
- [ ] 강의 날짜와 참석 플랫폼은 강사가 확정한 뒤 공지한다(원고·강의안에는 10:00–12:00만 적었다).
- [ ] 발행 후 `../README.md`의 8주차 행에 티스토리 글 번호를 넣고 상태를 "게시"로 바꾼다.

## 로컬 실습에서 확인한 것 (2026-12-11)

환경: macOS(Apple Silicon), Docker Desktop(Engine 29.9.2), minikube v1.39.0(`cs9-week8`, `--cni=calico`, Kubernetes v1.37.0), Falco 0.45.2(차트 9.2.2, modern_ebpf, JSON 출력), Python 3.12. `clean` 뒤 `preflight up inject respond status` 약 3분 6초.

- `respond`: settlement 셸(`sh -c id; cat /etc/hostname`)은 수업용 규칙 `Shell In Settlement Worker`(Warning)로 잡혀 증거 4종·어노테이션·티켓이 자동으로 남고 승인 요청(제한 300초)이 생겼다. default 파드의 tty 셸은 기본 규칙 `Terminal shell in container`(Notice)로 잡혔고, 라우팅 규칙이 없어 `unrouted.jsonl`에만 남았다. tty 없는 `kubectl exec ... sh -c`는 기본 규칙에 걸리지 않았다.
- `event.json`에는 `container.image.digest`(`sha256:0c79…`), `proc.cmdline`, `proc.pname`(`containerd-shim`), `k8s.pod.name`이 들어 있었다.
- `approve` 뒤 `verify` 8항목 PASS(격리 파드 남음, Deployment 2/2, 정상 파드 HTTP 응답, 격리 파드 새 연결 차단 포함). `timeout-demo`는 제한 5초 요청을 7초 뒤 승인하자 `expired`로 끝났고 실행하지 않았다. `recover` 뒤 `verify` 7항목 PASS.
- 같은 파드에 대기 중인 승인 요청이 있으면 새 요청을 만들지 않는다(파드당 하나).

## 확인하지 못한 것

- 실습 키트는 macOS(Apple Silicon)·Docker 드라이버에서만 실행했다. Intel Mac, Windows(WSL2), Linux는 시험하지 않았다.

- 실제 AWS 계정에서 EventBridge 규칙, Automation 런북, Step Functions 상태 머신을 만들거나 실행하지 않았다. 원고·강의안의 JSON·YAML은 문법 파싱과 공식 문서(이벤트 형식, 액션 입력, JSONata 필드) 대조까지만 했다.
- EventBridge 숫자 비교에서 `>=` 표기는 문서 예시에 나오지 않아 쓰지 않았다. GuardDuty 문서 예시처럼 심각도가 0.1 단위라는 전제로 `> 6.9`를 썼다.
- `aws:approve` 단계가 거절되면 자동화가 어떤 상태로 끝나는지는 문서에 명시되어 있지 않다. 원고는 문서 예시처럼 `onFailure: Abort`를 지정하고, 시간 초과 후의 대리 승인자 호출은 Automation 실행 상태 변경 이벤트(`EC2 Automation Execution Status-change Notification`)를 EventBridge로 받아 하도록 적었다. 이 이벤트로 호출하는 구성은 시연하지 않았다.
- 문서에 “Security Hub를 Security Hub CSPM으로 이름을 바꿨다”는 문장은 따로 없다. 기존 서비스 페이지의 표기와 새 Security Hub의 정식 출시 공지(2025-12-02)를 근거로 썼다.
- `AWSSupport-ContainEC2Instance` 문서는 파라미터 표에서 `Action` 허용 값을 `Contain|Restore`로 적지만 설명 문단에는 “Release”라는 표현이 남아 있다. 원고는 파라미터 표(`Restore`)를 따랐다.
- Amazon Detective의 가용성 변경 공지는 찾지 못했다(없다는 확인이 아니라 찾지 못했다는 뜻).
- 슬라이드와 도식의 기록은 모두 강의안의 가상 시나리오(주문·정산 서비스, I1–I10)다. 통지·신고의 법적 기준은 다루지 않았다.
