# 클라우드 시큐리티 9기 강의 자료

[twodragon.tistory.com](https://twodragon.tistory.com/category/%EB%B3%B4%EC%95%88%20%EA%B0%95%EC%9D%98%20%28Course%29) 「보안 강의 (Course)」에 올린 9기 주차별 글의 원고와, 글에 쓴 도식·슬라이드·생성 스크립트입니다. 실습 키트는 같은 저장소의 해당 폴더에 있습니다.

| 주차 | 주제 | 글 | 원고·도식·슬라이드 | 실습 |
| --- | --- | --- | --- | --- |
| 1 | 온프레미스 vs 클라우드 네트워크 아키텍처 비교부터 제로 트러스트 & DevSecOps 핵심 정리 | [티스토리 712](https://twodragon.tistory.com/712) | [`week-01/`](week-01/) | — |
| 2 | AWS 네트워크·보안 아키텍처와 FinOps, 데이터센터·CPU·GPU까지 | [티스토리 713](https://twodragon.tistory.com/713) | [`week-02/`](week-02/) | — |
| 3 | AWS 보안 점검과 FinOps를 한 장의 운영표로 연결하기 | [티스토리 714](https://twodragon.tistory.com/714) | [`week-03/`](week-03/) | — |
| 4 | 자산 목록에서 ISMS-P 증적까지, 점검 결과를 개선 과제로 닫기 | [티스토리 715](https://twodragon.tistory.com/715) | [`week-04/`](week-04/) | [`ISMS/isms-p-cloud-audit/labs/securityhub-prowler`](../../ISMS/isms-p-cloud-audit/labs/securityhub-prowler/) |
| 5 | AWS Control Tower와 SCP로 여러 계정의 감사 로그 지키기 | [티스토리 716](https://twodragon.tistory.com/716) | [`week-05/`](week-05/) | [`ControlTower`](../../ControlTower/) |
| 6 | 컨테이너·Kubernetes 기초부터 런타임 보안까지, minikube로 Pod 띄우고 지키기 | [티스토리 717](https://twodragon.tistory.com/717) | [`week-06/`](week-06/) | [`EKS/k8s/container-security-lab`](../../EKS/k8s/container-security-lab/) |
| 7 | CI/CD와 공급망 보안 기초부터, 내 노트북에서 빌드·검사·digest 배포·서명 검증까지 | [티스토리 718](https://twodragon.tistory.com/718) | [`week-07/`](week-07/) | [`EKS/k8s/supply-chain-lab`](../../EKS/k8s/supply-chain-lab/) |
| 8 | DevSecOps와 AI 에이전트 보안, 경보 속 ‘승인된 점검’을 믿어도 될까? | 게시 예정 | [`week-08/`](week-08/) | [`EKS/k8s/incident-response-lab`](../../EKS/k8s/incident-response-lab/) |

## 8주를 한 서비스로 복습하기

- [통합 복습 가이드](review.md)와 [인쇄용 PDF](09-review.pdf)에서 매주 남길 증적을 고르고, 자기점검 8문항과 30분 정산 서비스 연습을 진행합니다.
- [수료 포트폴리오](portfolio.md)의 가상 사례를 본인이 확인한 기록으로 바꿉니다. 설계만 한 항목과 실측한 항목을 구분합니다. [편집용 Word](09-portfolio.docx)와 [인쇄용 PDF](09-portfolio.pdf)에는 개인 기록란이 있습니다.
- [8주차 실습 검증 기록](week-08/rehearsal-2026-12-18.md)에서 격리·에이전트 재생·복구 단계의 결과를 비교합니다.

## 폴더 구성

- `post.md`: 티스토리 원고 원본(첫 줄 제목, 마지막 줄 태그). 1~4주차는 게시 당시 원고, 5주차부터는 이 파일에서 티스토리 본문을 만든다.
- `diagrams/`·`drawio/`, `images/`: draw.io 원본과 게시용 SVG·PNG. `scripts/build_diagrams.py`가 다시 만든다.
- `scripts/export_tistory.py`: `post.md` → `tistory_body.md`·`tistory_body.html`·`tistory_preview.html`.
- `lecture/`: 수업 슬라이드(HTML·PDF)와 생성 스크립트. 강사용 진행안(예시 답안, 채점 참고)은 공개하지 않는다.

스크립트는 모두 저장소 루트에서 실행한다. 예: `python3 courses/cloud-security-cohort-09/week-07/scripts/export_tistory.py`.

실습 값은 모두 가상이며, 계정 ID는 문서용 `123456789012`만 쓴다. 실제 계정이 필요한 실습은 실행할 때 계정 정보를 읽고 저장소에 남기지 않는다.
