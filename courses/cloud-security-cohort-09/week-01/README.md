# 🛡️ 클라우드 시큐리티 9기 1주차 티스토리 블로그 포스팅 패키지

본 디렉토리는 **[클라우드 시큐리티 9기 1주차 통합 핵심 정리]** 포스팅을 위한 **마크다운 원고, draw.io 원본 파일, PNG·SVG 이미지와 Mermaid 순서도 원본** 모음집입니다. 게시 전에는 아래 이미지 교체와 미리보기 확인이 필요합니다.

---

## 📂 디렉토리 구조 및 파일 매핑

```
courses/cloud-security-cohort-09/week-01/
│
├── README.md                                         # 본 패키지 가이드 및 활용 매뉴얼
├── post.md              # 티스토리 포스팅용 최종 마크다운 원고
│
├── drawio/                                           # draw.io (diagrams.net) 원본 편집 파일 (XML)
│   ├── 00_cloud_security_week1_all_in_one.drawio     # ⭐ 전체 6개 다이어그램이 탭으로 묶인 마스터 파일
│   ├── 01_onpremise_vs_cloud_network.drawio          # 1장: IDC vs CDC 네트워크 & CIDR 설계
│   ├── 02_csp_comparison_matrix.drawio               # 2장: 글로벌 3대 CSP (AWS/Azure/GCP) 비교
│   ├── 03_security_immunity_and_scale.drawio         # 3장: 인체 면역 비유 & 기업 규모별 로드맵
│   ├── 04_devsecops_and_cnapp_architecture.drawio   # 4장: DevSecOps Shift-Left & CNAPP 아키텍처
│   ├── 05_aws_vpc_ssm_secure_architecture.drawio    # 5장: AWS 안전한 VPC 인프라 & SSM 무포트 접속
│   └── 06_security_patch_response_flow.drawio        # 6장: KISA 긴급 취약점 대응 5단계 표준 절차
│
└── images/                                           # PNG 게시용 이미지와 SVG 편집·확대용 이미지
    ├── 01_onpremise_vs_cloud_network.png / .svg
    ├── 02_csp_comparison_matrix.png / .svg
    ├── 03_security_immunity_and_scale.png / .svg
    ├── 04_devsecops_and_cnapp_architecture.png / .svg
    ├── 05_aws_vpc_ssm_secure_architecture.png / .svg
    └── 06_security_patch_response_flow.png / .svg
```

---

## 🎨 챕터별 시각 자료 및 다이어그램 안내

| 챕터 | 주제 | draw.io 파일 | 이미지 파일 (SVG) | 포함된 순서도 (Mermaid) |
| :--- | :--- | :--- | :--- | :--- |
| **01** | **인프라의 진화**<br>(IDC vs CDC) | `01_onpremise_vs_cloud_network.drawio` | `01_onpremise_vs_cloud_network.svg` | 온프레미스 vs 클라우드 트래픽 흐름도 |
| **02** | **CSP 3사 전격 비교**<br>(AWS vs Azure vs GCP) | `02_csp_comparison_matrix.drawio` | `02_csp_comparison_matrix.svg` | 멀티 클라우드 통합 거버넌스 및 SSO 흐름도 |
| **03** | **인체 면역 비유 & 규모별 로드맵** | `03_security_immunity_and_scale.drawio` | `03_security_immunity_and_scale.svg` | 기업 성장 단계별 보안 로드맵 의사결정 트리 |
| **04** | **모던 보안 패러다임**<br>(DevSecOps & CNAPP) | `04_devsecops_and_cnapp_architecture.drawio` | `04_devsecops_and_cnapp_architecture.svg` | Shift-Left 5단계 파이프라인 흐름도 |
| **05** | **AWS 안전한 VPC & SSM 접속** | `05_aws_vpc_ssm_secure_architecture.drawio` | `05_aws_vpc_ssm_secure_architecture.svg` | SSM Session Manager 안전한 인증 시퀀스 |
| **06** | **긴급 보안 권고 대응 절차** | `06_security_patch_response_flow.drawio` | `06_security_patch_response_flow.svg` | KISA 긴급 패치 대응 5단계 표준 절차도 |

---

## 🚀 티스토리 블로그 포스팅 방법

### 방법 1. 마크다운 에디터 모드 (권장)
1. 티스토리 글쓰기 화면 우측 상단에서 모드를 **[기본모드] ➔ [마크다운]**으로 변경합니다.
2. `post.md`의 제목은 글 제목 칸에, 작성자·카테고리·태그는 티스토리 설정에 각각 입력합니다. 본문에는 그 아래 내용만 붙여넣습니다.
3. 본문 이미지 여섯 곳에 `images/`의 대응 PNG를 업로드하고 `./images/*.svg` 상대 경로를 티스토리 이미지 URL로 교체합니다. 상대 경로를 남기면 게시 후 이미지가 보이지 않습니다.
4. 원고의 Mermaid 코드 블록 여섯 개는 편집용 순서도 원본입니다. 게시 화면에서 도식으로 렌더링되지 않으면 코드 블록을 제거하고 바로 앞의 PNG 다이어그램을 사용합니다.
5. 부록에서 `.drawio` 파일을 내려받도록 안내하려면 실제 첨부 파일이나 다운로드 링크를 추가합니다. 제공하지 않는다면 부록의 다운로드 안내를 삭제합니다.
6. 미리보기에서 이미지 여섯 개, 표, 목차 링크, 외부 링크를 확인한 뒤 발행합니다.

### 방법 2. HTML / 기본모드 사용 시
* SVG 사용 여부는 편집기 업로드 결과와 미리보기에서 확인하세요. 게시용으로는 이 폴더의 PNG를 우선 사용합니다.

---

## 🛠️ draw.io 파일 편집 및 커스터마이징 방법

1. 브라우저에서 [draw.io (app.diagrams.net)](https://app.diagrams.net/)에 접속합니다.
2. **[기존 다이어그램 열기 (Open Existing Diagram)]** ➔ **[기기 (Device)]**를 클릭합니다.
3. `drawio/00_cloud_security_week1_all_in_one.drawio` 파일을 선택합니다.
   * 하단 탭에 **1. OnPremise vs Cloud Network**, **2. CSP 3사 비교 매트릭스** 등 6개 페이지가 나뉘어 있어 한 번에 관리할 수 있습니다.
4. 문구나 색상, 아이콘을 원하는 대로 수정한 후 **[파일] ➔ [내보내기 형식] ➔ [PNG] 또는 [SVG]**로 저장하여 블로그에 활용하세요.
