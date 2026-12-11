# 클라우드 시큐리티 9기 2주차 티스토리 원고

- 원고: `post.md`
- 티스토리 본문용 Markdown: `tistory_body.md` (제목·작성자 메타데이터 제외)
- 업로드용 이미지: `images/01_*.png` ~ `images/07_*.png` (1800×1013)
- 편집용 원본: `drawio/00_week2_all_in_one.drawio` (7개 탭), 개별 `drawio/*.drawio`
- 재생성: `python3 scripts/build_diagrams.py` 실행 후 `rsvg-convert -w 1800 images/파일.svg -o images/파일.png`
- AWS 서비스 아이콘: `assets/aws/` (AWS 공식 [Architecture Icons](https://aws.amazon.com/architecture/icons/) 패키지, 2026-07-31 릴리스)

## 티스토리 반영 순서

1. 제목을 별도 입력하고 `tistory_body.md`를 Markdown 모드에 입력한다.
2. 본문의 `./images/*.png` 일곱 곳에 대응 PNG를 티스토리 편집기에서 업로드하고, 로컬 상대 경로를 티스토리 이미지 URL로 교체한다. 상대 경로를 남긴 채 발행하면 이미지가 보이지 않는다. `tistory_ready.md`에는 앞선 6개 이미지 태그와 AWS 공식 Regional NAT 비교도 이미지 URL이 반영되어 있다.
3. 카테고리를 `보안 강의 (Course)`로, 태그를 본문 상단 목록으로 설정한다.
4. 미리보기에서 표와 이미지 7개(기존 업로드 6개 + 새 공식 구성도 1개), 외부 참고 링크와 본문 전체를 확인한 후 발행한다. 강의용으로 다시 그린 7번 이미지를 쓰려면 `images/07_zonal_vs_regional_nat.png`를 업로드해 공식 이미지 URL을 대체한다.

이전 기수 2주차 요약은 공개된 8기·7기 블로그 글에 근거한다. 공유된 8·7·5·4기 영상 폴더에는 동영상 파일만 있어 내용을 직접 확인하지 않았다. 영상 폴더 링크는 공개 게시물에 넣지 않았다.
