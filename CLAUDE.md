# 작업 기준

이 저장소의 정치·정책 산출물(발표 자료, 보고서, 카드뉴스, 웹 화면)은 아래 문서를 먼저 읽고 만든다.

- `docs/DESIGN_SYSTEM.md` — 청년 민주당 브랜드 시스템. 포지셔닝, 톤앤매너, 메시지 구조, 비주얼, 채널별 변주, 리스크
- `docs/REFERENCE_LIBRARY.md` — 검증된 계보·사례 사실, 원문 확인이 필요한 수치
- `docs/QUALITY_CHECKLIST.md` — 납품 전 점검표

기본 원칙: 가치는 민주당 그대로, 방법은 청년의 것으로. 정책 산출물에는 별도 지시가 없어도 대본, 쉬운 말 사전, 예상 질의응답, 보좌진 사실 확인 메모, 현장 체크리스트를 함께 만든다.

발표 자료 생성 코드는 `presentation/src/`에 있다.

- 새 덱은 v2 민주 스카이로 만든다. `build_style_frames.py`의 팔레트 K와 요소 함수(스티커, 말풍선, 픽토그램, 노드)를 쓴다.
- `build_deck.py`는 공통 헬퍼(모션, 전환, 텍스트)용으로만 import 한다. 기준 시안은 `presentation/style-frames/`에 있다.
- 서체는 나눔스퀘어 네오(네이버, OFL) 한 가족. **Pretendard 사용 금지.** 대안은 LINE Seed Sans KR.
