# 클라우드 시큐리티 9기 7주차 패키지

- 주제: CI/CD와 공급망 보안 기초부터 DevSecOps 파이프라인까지. 앞부분은 기초와 실습(CI/CD와 DevOps 8단계, 소프트웨어 공급망과 실제 사고 두 건, GitHub Actions 워크플로 읽기, 내 노트북의 minikube + 로컬 레지스트리로 빌드 → Trivy 검사 게이트 → digest·SBOM → digest 배포 → 태그 바꿔치기 재현 → 공개 이미지 keyless 검증), 뒷부분은 숫자로 적은 실패 중단 조건(fail closed), 서명·출처 증명(cosign keyless, GitHub artifact attestations, SLSA v1.2), 배포 전 검증 두 곳(배포 작업, Sigstore policy-controller), 파이프라인 자격 증명(OIDC와 `sub` 조건, GITHUB_TOKEN 최소 권한, 액션 SHA 고정, 보호된 환경), 승인·예외·롤백 기준, 의존성 침해 15분 런북. 6주차 W6-001의 후속(W7-001)이다.
- 상태: 발행 완료 (2026-12-11, https://twodragon.tistory.com/718). 2026-12-10 개편, 초판 2026-11-27. 원고는 이 폴더의 `post.md`가 원본이며(강사용 진행안은 비공개), 나머지는 그 원본에서 만든 게시·강의용 산출물이다. 블록 3~5의 조직·저장소(`learning-org/settlement-worker` 등), 서드파티 액션(`example-org/notify-action`), 패키지(`fastcsv-utils`), 발견 항목(`EXAMPLE-0001`)은 가상이고 계정 ID는 문서용 `123456789012`만 썼다. 실습 A의 로컬 이미지와 공개 시험 이미지는 실제다.
- 실습 키트: [`EKS/k8s/supply-chain-lab`](../../../EKS/k8s/supply-chain-lab/) — 원고의 실습을 Docker + minikube에서 그대로 실행하고 검증하는 `run-lab.sh`. 실제 AWS(OIDC·ECR) 시나리오는 [`aws/`](../../../EKS/k8s/supply-chain-lab/aws/).
- 형식은 6주차 패키지와 같다: 도식(draw.io/SVG/PNG) + 티스토리 본문 내보내기 + 강의 슬라이드.

## 파일

| 경로 | 용도 |
| :--- | :--- |
| [`post.md`](post.md) | 원고 원본(제목·태그 포함). 이 폴더에 복사본을 두지 않는다 |
| 강사용 진행안 (비공개, 이 저장소에는 없음) | 120분 강사용 진행안과 실습지(실습 A 로컬 파이프라인 실측, 실습 B~E, 모의 이벤트 E1~E8, 평가 기준) |
| `tistory_body.md` / `tistory_body.html` / `tistory_preview.html` | 티스토리 본문(제목·태그 제외) Markdown, HTML 모드용 HTML, 로컬 미리보기 |
| `images/00_*.png` ~ `11_*.png` | 게시용 도식 12장 (폭 1800, 높이 1013 또는 단계 띠가 있는 도식 1058). 03·09·10은 시퀀스 다이어그램. 07은 8단계·보안 질문·도구·멈춤 자리와 환경 지도를 한 장에 모은 지도. 02~06·08~10 위쪽에는 같은 DevOps 8단계 색 띠를 깔고 그 도식이 다루는 단계만 색으로 남겼다(구성은 인프런 일프로 ‘데브옵스 한방정리’의 단계 띠와 환경 지도를 참고, 로고 대신 텍스트). `.svg`는 편집·확대용 |
| `diagrams/00_week7_all_in_one.drawio` + 개별 12개 | draw.io 편집 원본 |
| [`EKS/k8s/supply-chain-lab`](../../../EKS/k8s/supply-chain-lab/) | 실습 A 키트(공개). 산출물은 키트 폴더의 `.out/`(git 제외) |
| `scripts/build_diagrams.py` | 도식 재생성(SVG·PNG·draw.io). 글자 폭 추정으로 잘림을 검사하며 경고가 있으면 종료 코드 1 |
| `scripts/export_tistory.py` | 원고 원본 → 티스토리 본문·HTML·미리보기 생성. 도식 삽입 위치의 기준 문장이 원고에서 정확히 한 번 나오지 않으면 종료 코드 1 |
| `lecture/build_slides.py` → `week7_slides.html`, `week7_slides.pdf` | 강의 슬라이드 32장(20분 × 5 블록, 발표 노트 포함)과 PDF. 발표 중 `N` 키로 노트 표시. 아웃트로는 텍스트만 |

## 재생성

```bash
# 저장소 루트에서 (rsvg-convert, pandoc, Google Chrome 필요)
python3 courses/cloud-security-cohort-09/week-07/scripts/build_diagrams.py
python3 courses/cloud-security-cohort-09/week-07/scripts/export_tistory.py
python3 courses/cloud-security-cohort-09/week-07/lecture/build_slides.py
```

`build_slides.py`는 HTML을 쓴 뒤 Chrome 헤드리스로 PDF까지 만든다. Chrome이 없으면 PDF 단계만 건너뛴다. 직접 만들 때는 다음과 같다.

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer \
  --print-to-pdf="$PWD/courses/cloud-security-cohort-09/week-07/lecture/week7_slides.pdf" \
  "file://$PWD/courses/cloud-security-cohort-09/week-07/lecture/week7_slides.html"
```

원고를 고친 뒤에는 `export_tistory.py`만 다시 실행하면 된다. 도식 문구를 고쳤다면 `build_diagrams.py` → `build_slides.py` 순서로 실행한다(슬라이드에 PNG가 내장된다).

## 티스토리 반영 순서 (HTML 모드)

1. 글쓰기 화면에서 모드를 **HTML**로 바꾸고 `tistory_body.html` 내용을 붙여 넣는다. 제목은 원고 첫 줄, 카테고리는 `보안 강의 (Course)`, 태그는 원고 마지막 줄의 해시태그 10개(`클라우드시큐리티9기, DevSecOps, CICD보안, 공급망보안, GitHubActions, AmazonECR, OIDC, Sigstore, SLSA, minikube`)를 쓴다.
2. 본문의 `<img src="./images/NN_*.png">` 열두 곳에 같은 이름의 PNG를 편집기에서 업로드하고 상대 경로를 업로드된 URL로 바꾼다. 상대 경로를 남기면 이미지가 보이지 않는다. 순서: 00 한눈에 보기(수업 시간 문단 뒤) → 01 1~7주차 흐름(지난 여섯 주 표 아래) → 07 DevOps 8단계(1절 둘째 문단 뒤) → 08 Actions 구조(3절 '보안 관점' 문단 뒤) → 09 실습 시퀀스(4절 `W6-001` 문단 뒤) → 02 게이트 지도(5절 첫 문단 뒤) → 03 서명·검증 시퀀스(7절 '클러스터 입구' 문단 뒤) → 04 자격 증명(8절 첫 문단 뒤) → 10 OIDC 시퀀스(8절 OIDC 문단 뒤) → 11 AWS 실측 시나리오(9절 둘째 문단 뒤) → 05 판정(11절 첫 문단 뒤) → 06 15분 런북(12절 번호 목록 뒤).
3. 티스토리 편집기는 `<thead>`를 표 밖 문단으로 떼어 내므로, 붙여 넣기 전에 머리글 행을 굵은 첫 행(`<td><strong>`)으로 바꾼다. **임시저장** 후 미리보기에서 표 4개, 코드 블록 10개(YAML 4, bash 2, 출력 3, JSON 1), 링크, 이미지 12장을 확인한다. 기본 모드로 전환하면 표 서식이 바뀔 수 있으니 HTML 모드에서 저장한다.
4. 발행 전에 아래 "게시 전 확인"을 끝낸다.

## 게시 전 확인

- [x] 5주차 글(티스토리 716)과 6주차 글(티스토리 717)을 원고의 복습 표 행과 도식 01 칩에 반영하고 `build_diagrams.py` → `build_slides.py` → `export_tistory.py`를 다시 실행했다.
- [ ] 원고의 액션 커밋 SHA와 버전 주석(2026-11-27 기준 최신 릴리스)을 발행 직전에 다시 대조한다. `actions/attest`는 문서 기준 v4다.
- [ ] 발행 직전에 docs.github.com, slsa.dev, docs.sigstore.dev, docs.aws.amazon.com, CycloneDX·SPDX, Scorecard 링크와 tech 블로그 링크가 열리는지 다시 본다. The Hacker News 원문은 자동 수집을 차단(HTTP 403)하므로 브라우저로 직접 연다.
- [ ] 뉴스 문단(2026-11-27 tech 블로그 다이제스트의 PolinRider 보도)은 발행 시점에 원문을 다시 열어 후속 정정이나 수치 변경이 없는지 확인한다.
- [ ] 강의 날짜와 참석 플랫폼은 강사가 확정한 뒤 공지한다(원고·강의안에는 10:00–12:00만 적었다).
- [x] 발행 후 `../README.md`의 7주차 행에 티스토리 글 번호(718)를 넣고 상태를 "게시"로 바꿨다.

## 로컬 실습에서 확인한 것 (2026-12-10)

환경: macOS(Apple Silicon), Docker Desktop(Engine 29.9.2), minikube v1.39.0(`cs9-week7`, Kubernetes v1.37.0, containerd 2.3.4), `registry:3`, Trivy 0.69.3(DB 2026-12-10), cosign v3.1.6, gh 2.105.0. `./run-lab.sh clean` 뒤 `preflight up build gate sbom deploy drift verify restore verify-public sbom-query verify` 한 번에 약 1분 37초, 마지막 `verify` 8항목 PASS.

- 게이트: 기준 nginx(`1.29-alpine@sha256:0c79…`) 종료 코드 1(CRITICAL 1, HIGH 70), 빌드 이미지(alpine 3.23.4) 0건·종료 코드 0, 없는 이미지 종료 코드 1, `--exit-code` 없이 기준 nginx 종료 코드 0.
- 레지스트리: 승인 digest `sha256:b6d9895cf057…`(빌드마다 바뀜), SBOM CycloneDX 1.6 구성 요소 71개. Docker 빌드가 `mode=min` 출처 증명(서명 없음)을 붙여 레지스트리 digest가 인덱스를 가리켰고, 그 안에 기준 이미지 digest가 기록돼 있었다. 그래서 Trivy 원격 조회에 `--platform`이 필요했다(없으면 `no child with platform linux/amd64 in index`).
- 드리프트: 같은 `:release` 태그로 패치 안 한 이미지를 올리자 태그가 `sha256:11f07ca10fa7…`로 옮겨졌고, digest 고정 파드는 그대로, 태그 재검사는 71건으로 중단, `kubectl set image …:release` 뒤 새 파드의 `imageID`는 `11f0…`. `restore`는 승인 digest 재검사 통과 후 복귀.
- 공개 이미지 검증: 기대 신원으로 `cosign verify` 종료 코드 0, `attacker-org` 신원은 `no matching CertificateIdentity found`로 1. `gh attestation verify --format json`은 커밋 `394fe76a8f02…`, 실행 45980276115를 돌려줬고 `-R attacker-org/…`는 HTTP 404.
- 동작하지 않은 방법: minikube registry 애드온 + `kubectl port-forward`는 Docker Desktop에서 `docker push`가 VM 안의 localhost로 가서 실패했다. kind 문서 방식(레지스트리 컨테이너를 minikube 네트워크에 연결 + 노드 containerd `hosts.toml`)으로 바꿨다.
- 로컬 cosign 키 쌍 생성·서명은 실측 환경에서 개인 키 생성 명령이 자동화 도구의 권한 설정으로 차단돼 실행하지 못했다. 그래서 키트에 키 서명 단계를 넣지 않고 공개 이미지의 keyless 검증으로 대신했다.

## GitHub·kind 시험에서 확인한 것 (2026-11-27)

공개 시험 저장소 [Twodragon0/cs9-supply-chain-lab](https://github.com/Twodragon0/cs9-supply-chain-lab)([실행 45978364770](https://github.com/Twodragon0/cs9-supply-chain-lab/actions/runs/45978364770), [실행 45980276115](https://github.com/Twodragon0/cs9-supply-chain-lab/actions/runs/45980276115))와 kind v0.33.0(Kubernetes v1.37.0) + Sigstore policy-controller 0.13.1에서 시험했다. 이미지는 `ghcr.io/twodragon0/cs9-supply-chain-lab@sha256:83e469910d59f5746c15e49fb15fcc0244b02d17e3006b9941901a0378d9a972`, cosign은 CI v3.1.5·로컬 v3.1.6, actionlint는 1.7.12다. 강의안 블록 3의 "실측 메모"와 "(실측)" 표시가 이 결과다.

- 서명과 증명 생성: CI에서 `cosign sign`(번들 형식)과 `actions/attest` v4.2.2의 `push-to-registry`. GHCR에서는 이미지 푸시와 `push-to-registry` 모두 `packages: write`가 필요했고, 없으면 증명은 GitHub에 생기지만 레지스트리 업로드가 403으로 실패했다.
- 배포 작업 쪽 검증: `cosign verify`는 기대 신원·발급자로 통과, 신원이 다르면 실패. `gh attestation verify`는 공개 이미지라도 `GH_TOKEN`(`attestations: read`)이 필요하고, 터미널이 아닌 곳에서는 성공해도 출력이 없어 `--format json`으로 증적을 남긴다.
- 클러스터 입구: `actions/attest` 출처 증명을 요구하는 정책(authority 안의 `signatureFormat: bundle` + `attestations`)은 통과, 증명 없는 이미지는 거부. `mode` 없이 적용하면 Deployment 생성 자체가 거부됐다. `mode: warn`이면 `no valid bundles exist in registry` 경고 후 허용, 정책과 맞지 않는 busybox는 `no matching policies`로 거부, `no-match-policy: warn`이면 경고 후 허용. `spec.signatureFormat`(최상위)은 `strict decoding error`로 거부됐다.
- policy-controller 0.13.1은 cosign v3 번들 서명을 검증하지 못했다. 서명만 요구하는 정책은 `bundle support for image signatures is not yet implemented`, `signatureFormat`을 빼면 `no signatures found`로 거부됐다. 그래서 원고는 클러스터 입구를 출처 증명 검증으로, `cosign verify`를 배포 작업으로 나눴다.
- actionlint 1.7.12는 원고의 워크플로 두 블록과 강의안의 결함 예제 모두 0건이었다. `pull_request_target` 위험, 태그 참조, `permissions` 누락은 잡지 않으므로 보안 검토를 대신하지 않는다. 원고의 액션 SHA 8개는 2026-11-27에 최신 릴리스 태그와 일치했다.
- `actions/attest` v4.2.2 README에서 `artifact-metadata: write`(조직 소유 저장소의 저장 기록용) 요구를 확인해 원고 빌드 작업 권한에 넣었다.

## 실제 AWS에서 확인한 것 (2026-12-11, 원고 9절)

실습 계정(ap-northeast-2, ID는 기록하지 않음)에 GitHub OIDC 공급자, ECR `week7-cloud-security/supply-chain-lab`(태그 변경 불가, 푸시 시 기본 스캔), 역할 `cs9-gha-build`(sub `…:ref:refs/heads/main`, ECR 푸시·`inspector-scan:ScanSbom`), `cs9-gha-deploy`(sub `…:environment:prod`, ECR 읽기), `cs9-gha-legacysub`(예전 형식 sub, 권한 없음)를 만들었다. 모두 `Purpose=cs9-week7-lab` 태그. 워크플로는 [cs9-supply-chain-lab `ecr-oidc.yml`](https://github.com/Twodragon0/cs9-supply-chain-lab/blob/main/.github/workflows/ecr-oidc.yml), 결과는 [실행 48813650121](https://github.com/Twodragon0/cs9-supply-chain-lab/actions/runs/48813650121)(여덟 작업 모두 기대대로).

- 시험 저장소는 변경 불가 sub를 쓴다(`gh api repos/Twodragon0/cs9-supply-chain-lab/actions/oidc/customization/sub` → `use_immutable_subject: true`, 접두사 `repo:Twodragon0@<owner_id>/cs9-supply-chain-lab@<repo_id>`). 예전 형식으로 쓴 역할은 거부됐다(N5).
- N1 거부는 CloudTrail `AssumeRoleWithWebIdentity` `AccessDenied`로 남았고 사용자 이름에 시도한 sub가 찍혔다. 자격 증명 액션의 재시도로 실패 1회가 이벤트 10건이 됐다.
- N2 `cannot be overwritten because the tag is immutable`, N3 `403 Forbidden`(blob HEAD), N4 Inspector 액션 `success`·`vulnerability_threshold_exceeded=1`.
- Inspector는 기준 nginx를 Critical 22·High 101·Medium 45·Low 6으로 셌다(Trivy 0.69.3은 Critical 1·High 70). 빌드 이미지(busybox)는 Critical 1·High 4였지만 `threshold_fixable_only: true`라 0으로 통과했다.
- ECR에는 이미지 인덱스와 BuildKit 증명 외에 cosign 서명과 `actions/attest` 증명이 `application/vnd.dev.sigstore.bundle.v0.3+json` 아티팩트(태그 없음)로 저장됐다. `gh attestation verify oci://…`와 `cosign verify`는 ECR 로그인 후 통과했다.
- 셸 함정: zsh에서 `"$A:repository/…"`, `"$P:ref:…"`, `"$P:environment:…"`는 `:r`, `:e` 수식자로 해석돼 정책 ARN과 sub가 조용히 깨졌다. 정책 JSON은 파이썬이나 `${A}`로 만든다.
- 정리 명령: `aws iam delete-role-policy`·`delete-role`(cs9-gha-build·deploy·legacysub), `aws iam delete-open-id-connect-provider`, `aws ecr delete-repository --force --repository-name week7-cloud-security/supply-chain-lab`.

## 확인하지 못한 것

- 실습 키트는 macOS(Apple Silicon)·Docker 드라이버에서만 실행했다. Intel Mac, Windows(WSL2), Linux와 다른 minikube 드라이버는 시험하지 않았다.

- `prod` 환경에는 보호 규칙(필수 검토자)을 걸지 않고 돌렸다. 승인 대기 화면과 Prevent self-review는 시험하지 않았다.
- ECR 수명 주기 정책이 태그 없는 서명·증명 아티팩트를 어떻게 다루는지는 시험하지 않았다.
- 조직 소유 저장소에서 `artifact-metadata: write`와 저장 기록 생성은 시험하지 않았다. 시험 저장소는 개인 계정 소유다.
- 비공개 저장소 증명(GitHub 자체 Sigstore 인스턴스)을 클러스터에서 검증하는 신뢰 루트 구성은 시험하지 않았다.
- 슬라이드와 도식의 기록은 모두 강의안의 가상 시나리오(orders-api·settlement-worker, E1~E8)다.
