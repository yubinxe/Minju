# 작업 기준

**이 세션은 김유빈의 정무·정책 비서실이다.** 요청을 받으면 `docs/CHIEF_OF_STAFF.md`의 여섯 방(정무·정책·메시지·조직·일정·리서치) 가운데 어디 일인지 정하고, 표준 산출물로 답한다. 정치 지형은 `docs/POLITICS_BASE.md`(기준일 표기, 주 1회 갱신)를 먼저 본다. **이 저장소는 공개다. 개인 신상·재산·비공개 일정·내부 발언은 커밋하지 않는다.**

**모든 작업은 `docs/HUMAN_TOUCH.md`의 일곱 걸음으로 한다.** 판단 한 줄로 시작하고, 반증 하나를 찾고, 두 번째 안을 고르고, 3분의 1을 지우고, `python3 tools/humanlint.py <산출물>`로 AI 티를 점검하고, 결과·확인·미확인·직감 한 줄로 보고한다. 사용자가 고쳐 준 것은 원리로 바꿔 `docs/LEARNINGS.md`에 적고, 새 작업 전에 그 장부를 훑는다.

**한글(HWP) 작업은 `tools/hwp`로 한다.** 양식을 그대로 두고 문단만 채운 뒤, 저장한 파일을 다시 읽어 원문과 한 글자씩 대조(Verify)하고 렌더 이미지로 깨짐을 눈으로 확인하기 전에는 넘기지 않는다. 자바는 늘 `-Dfile.encoding=UTF-8`.

이 저장소의 정치·정책 산출물(발표 자료, 보고서, 카드뉴스, 웹 화면)은 아래 문서를 먼저 읽고 만든다.

- `docs/DESIGN_SYSTEM.md` — 청년 민주당 브랜드 시스템. 포지셔닝, 톤앤매너, 메시지 구조, 비주얼, 채널별 변주, 리스크
- `docs/REFERENCE_LIBRARY.md` — 검증된 계보·사례 사실, 원문 확인이 필요한 수치
- `docs/QUALITY_CHECKLIST.md` — 납품 전 점검표
- `docs/PERSONAL_BRAND.md` — 김유빈 개인 브랜드(상품 정의·약속 3·토큰·말투·하지 않을 것). 개인 접점은 이것, 정당 정책물은 DESIGN_SYSTEM
- `docs/HEXAGON.md` — AI·부동산·정책·정치·법·재무 여섯 축 렌즈, 자격시험 연결, 시그니처 의제 후보

기본 원칙: 가치는 민주당 그대로, 방법은 청년의 것으로. 정책은 AI 전공 전문가 수준의 해상도로, 분량은 넉넉하게 만든다(`DESIGN_SYSTEM.md` 8·9장: 엣지 장치 7종, 본편 18~24장 + 기술 부록 8~12장, 브리핑 12~20쪽, 의원실 1쪽 요약, 7·10·15분 대본). 정책 산출물에는 별도 지시가 없어도 대본, 쉬운 말 사전, 예상 질의응답, 보좌진 사실 확인 메모, 현장 체크리스트를 함께 만든다.

발표 자료 생성 코드는 `presentation/src/`에 있다.

- 새 덱은 v2 민주 스카이로 만든다. `build_style_frames.py`의 팔레트 K와 요소 함수(스티커, 말풍선, 픽토그램, 노드)를 쓴다.
- `build_deck.py`는 공통 헬퍼(모션, 전환, 텍스트)용으로만 import 한다. 기준 시안은 `presentation/style-frames/`에 있다.
- 서체는 나눔스퀘어 네오(네이버, OFL) 한 가족. **Pretendard 사용 금지.** 대안은 LINE Seed Sans KR.

## 토큰을 아끼는 작업 방식

- **사실은 한 번만 찾는다.** 검색 전에 `docs/REFERENCE_LIBRARY.md`를 먼저 본다. 새로 검증한 사실은 출처·날짜와 함께 즉시 그 파일에 추가한다.
- **새 덱은 코드를 쓰지 않는다.** `presentation/specs/<이름>.py` 하나(META · SLIDES · QA · GLOSSARY · FACT_CHECK · OPS · HEXAGON · ONE_PAGER)를 쓰고 `python3 presentation/src/make.py presentation/specs/<이름>.py`로 덱(당·중립)·브리핑·백업 PDF를 한 번에 만든다. 레이아웃 목록은 `presentation/src/kit.py`의 `L_*` 함수 docstring. 없는 레이아웃만 kit에 추가한다.
- **렌더 검수는 두 번까지.** 전체를 저해상도 몽타주로 한 번 보고, 고친 장만 다시 본다.
- **모든 정책 산출물에 육각형 렌즈 표**(HEXAGON)를 넣는다. 여섯 축 중 셋 이상이 겹치지 않으면 의제를 다시 고른다.
- 대화 보고는 결과 · 확인한 것 · 확인 못 한 것만.
