# 동네문화 UP — 정책발표 자료

2026 민주청년지도자 양성과정 정책발표회(2026. 12. 06.) 발표 자료.

| 파일 | 용도 |
| --- | --- |
| `8대1_AI거버넌스_발제_당행사.pptx` · `_중립.pptx` | AI 거버넌스 발제 13장. 당 행사용 / 학회·포럼용(당 표기 없음). 백업 PDF 각 1부 |
| `8대1_AI거버넌스_발제_보좌진브리핑.docx` | 발제 대본·쉬운 말 사전·질의응답·사실 확인·현장 체크리스트 |
| `동네문화UP_2.0_정책발표.pptx` | **2.0 발표 원본.** 16:9, 15장. 민주 스카이 · 나눔스퀘어 네오. 특별법 시행령 '문화 한 층' 제안 |
| `동네문화UP_2.0_정책발표_백업.pdf` | 2.0 백업(서체 내장) |
| `동네문화UP_2.0_발표시나리오_보좌진브리핑.docx` | 2.0 대본·1.0 진단·쉬운 말 사전·질의응답·사실 확인·현장 체크리스트 |
| `동네문화UP_정책발표.pptx` | 1.0 발표 원본(v1 네이비, 2026. 12. 06. 발표본). 16:9, 17장. 모핑 전환, 자동 재생 등장 효과, 슬라이드 노트에 대본 포함 |
| `동네문화UP_정책발표_백업.pdf` | 폰트나 애니메이션을 쓸 수 없는 PC에서 쓰는 백업 |
| `동네문화UP_발표시나리오_보좌진브리핑.docx` | 장별 대본·시간표, 7분 축약안, 쉬운 말 사전, 예상 질의응답, 사실 확인 메모, 현장 체크리스트 |
| `fonts/` | v1 덱용 Pretendard 5종, v2 시안용 나눔스퀘어 네오 5종(모두 SIL OFL). 발표 PC에 먼저 설치 |
| `style-frames/` | v2 민주 스카이 기준 시안(나눔스퀘어 네오) |

## 발표 PC 준비

1. `fonts/` 안의 `.ttf` 5개를 설치한다(우클릭 → 모든 사용자용으로 설치).
2. PowerPoint 2019 또는 Microsoft 365로 연다. 모핑 전환은 이 버전들에서 동작하고, 구버전에서는 페이드 전환으로 대체된다.
3. 발표자 보기(Alt+F5)에서 노트의 대본을 확인한다.

## 다시 만들기

```bash
python3 presentation/src/build_deck.py      # pptx
python3 presentation/src/build_script.py    # docx
python3 presentation/src/export_pdf.py presentation/동네문화UP_정책발표.pptx presentation/동네문화UP_정책발표_백업.pdf
```

대본·질의응답·사실 확인 메모는 `src/content.py` 한 곳에서 관리한다. 덱의 슬라이드 노트와 시나리오 문서가 모두 이 파일을 읽는다.

## 2.0 다시 만들기

```bash
python3 src/build_deck_v2.py      # 덱
python3 src/build_script_v2.py    # 브리핑 문서
python3 src/export_pdf.py 동네문화UP_2.0_정책발표.pptx 동네문화UP_2.0_정책발표_백업.pdf
```

내용 원본은 `src/content_v2.py` 하나다. 수치를 고치면 덱 노트와 브리핑이 함께 바뀐다.

## 새 덱 만들기 (권장 경로)

```bash
python3 src/make.py specs/ai_governance.py            # 덱 당·중립 + 브리핑 + 백업 PDF
python3 src/make.py specs/ai_governance.py --no-pdf   # 빠르게
```

새 의제는 `specs/` 아래 파일 하나만 쓴다. 레이아웃은 `src/kit.py`(cover · summary · timeline · people · stat3 · split · branch · process · panel · roadmap · columns · table · divider · closing · sources), 브리핑은 `src/brief.py`가 만든다.
