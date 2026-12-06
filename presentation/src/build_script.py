# -*- coding: utf-8 -*-
"""발표 시나리오 · 보좌진 브리핑 문서(A4 .docx) 빌드."""
import os
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from content import DATE, EVENT, FACT_CHECK, OPS, QA, SCRIPT, SPEAKER, SPEAKER_ROLE  # noqa: E402

OUT = os.path.join(ROOT, "동네문화UP_발표시나리오_보좌진브리핑.docx")
NAVY, BLUE, SUB, STONE, RULE = "13284B", "0050A0", "4A5160", "8C929C", "D6D2C8"
FONT = "Pretendard"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)

st = doc.styles["Normal"]
st.font.name = FONT
st.font.size = Pt(10)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.line_spacing = 1.45
st.paragraph_format.space_after = Pt(0)


def run(p, t, size=10, color=SUB, bold=False, font=FONT):
    r = p.add_run(t)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = RGBColor.from_string(color)
    r.font.name = font
    r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), font)
    return r


def para(t="", size=10, color=SUB, bold=False, sb=0, sa=0, align=None, font=FONT, ls=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before, pf.space_after = Pt(sb), Pt(sa)
    if ls:
        pf.line_spacing = ls
    if align:
        p.alignment = align
    if t:
        run(p, t, size, color, bold, font)
    return p


def rule(p, color=RULE, sz=6, side="bottom"):
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    el = OxmlElement(f"w:{side}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(sz))
    el.set(qn("w:space"), "6")
    el.set(qn("w:color"), color)
    bdr.append(el)
    pPr.append(bdr)


def h1(no, t):
    p = para(sb=22, sa=8)
    run(p, f"{no}  ", 10, BLUE, True, "Pretendard SemiBold")
    run(p, t, 15, NAVY, True)
    rule(p, NAVY, 8)


def cell_style(cell, fill=None, top=None):
    tcPr = cell._tc.get_or_add_tcPr()
    if fill:
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), fill)
        tcPr.append(shd)
    mar = OxmlElement("w:tcMar")
    for side, v in (("top", 90), ("bottom", 90), ("left", 100), ("right", 100)):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:w"), str(v))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    tcPr.append(mar)


def table_borders(tbl):
    tblPr = tbl._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for side in ("top", "bottom", "insideH"):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "8" if side == "top" else "4")
        e.set(qn("w:color"), NAVY if side == "top" else RULE)
        b.append(e)
    for side in ("left", "right", "insideV"):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "nil")
        b.append(e)
    tblPr.append(b)


def table(headers, rows, widths, head_fill="F2F0EA"):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    table_borders(t)
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    t._tbl.tblPr.append(lay)
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:w"), str(sum(int(w.twips) for w in widths)))
    tw.set(qn("w:type"), "dxa")
    old_tw = t._tbl.tblPr.find(qn("w:tblW"))
    if old_tw is not None:
        t._tbl.tblPr.remove(old_tw)
    t._tbl.tblPr.append(tw)
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w.twips)))
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.width = widths[i]
        cell_style(c, head_fill)
        c.paragraphs[0].paragraph_format.line_spacing = 1.2
        run(c.paragraphs[0], h, 8.5, STONE, True)
    for r in rows:
        cells = t.add_row().cells
        for i, v in enumerate(r):
            cells[i].width = widths[i]
            cell_style(cells[i])
            parts = v if isinstance(v, list) else [(v, 9.5, SUB, False)]
            first = True
            for txt, sz, col, b in parts:
                p = cells[i].paragraphs[0] if first else cells[i].add_paragraph()
                p.paragraph_format.line_spacing = 1.45
                if not first:
                    p.paragraph_format.space_before = Pt(3)
                run(p, txt, sz, col, b)
                first = False
    return t


# ── 표지 블록 ──
para("발표 시나리오 · 보좌진 브리핑", 9.5, BLUE, True, font="Pretendard SemiBold")
para("동네문화 UP", 30, NAVY, True, sb=6, ls=1.1)
para("층을 올리면, 동네가 켜집니다", 14, SUB, False, sb=2, font="Pretendard Light")
p = para(sb=14)
rule(p, RULE, 6, "top")
total = sum(x[1] for x in SCRIPT)
meta = [("행사", EVENT), ("발표", f"{SPEAKER} · {SPEAKER_ROLE}"), ("일자", DATE),
        ("분량", f"슬라이드 17장(본편 16 + 부록 1) · 목표 {total // 60}분 {total % 60:02d}초 · 7분 축약안 포함")]
for k, v in meta:
    q = para(sb=2)
    run(q, f"{k}    ", 9, STONE, True)
    run(q, v, 9.5, SUB)

# ── 1. 개요 ──
h1("01", "발표 전략")
para("핵심 메시지", 9, BLUE, True, sb=2)
para("오래된 동주민센터 위에 두 개 층을 올려, 땅을 사지 않고 밤 10시까지 여는 동네 문화거점을 만든다. "
     "국회는 법·예산·시범으로 뒷받침하고, 성과가 숫자로 증명되지 않으면 멈춘다.", 10.5, NAVY, True, sb=2)
para("청중이 국회의원·민주연구원 심사진이라는 점에서 세운 원칙", 9, BLUE, True, sb=12)
for t in [
    "전문용어는 첫 등장에서 바로 풀어 말한다. 용적률은 '이 땅에 얼마나 높이 지었느냐', 정기차지는 '오래 빌려주는 땅'.",
    "비율은 사람 수로 바꿔 말한다. 18.1 ÷ 49.9는 '가고 싶은 세 분 중 한 분', 2.4 ÷ 35.2는 '열다섯 분 중 한 분'.",
    "각 장의 결론을 제목에 이미 써 두었다. 제목만 읽어도 논지가 이어지도록 구성했으니, 말이 막히면 제목을 그대로 읽는다.",
    "민주당의 언어로 연결한다. 김대중 정부 문화예산 1% → 노무현 정부 창의한국 → 문재인 정부 생활SOC 복합화 → 동네문화 UP.",
    "마지막은 늘 '의원실이 할 일'로 끝낸다. 12장(3대 과제)과 15장(체크리스트)은 축약 시에도 남긴다.",
]:
    q = para(sb=4)
    q.paragraph_format.left_indent = Cm(0.45)
    q.paragraph_format.first_line_indent = Cm(-0.45)
    run(q, "·  ", 10, BLUE, True)
    run(q, t, 10, SUB)

# ── 2. 장별 대본 ──
h1("02", "장별 대본")
para("대본은 슬라이드 노트에도 같은 내용이 들어 있다(발표자 보기 Alt+F5). 굵은 시간은 누적 경과 시간.", 9, STONE, sb=0, sa=6)
rows, acc = [], 0
for i, (title, secs, body, cue, short) in enumerate(SCRIPT):
    acc += secs
    rows.append([
        [(f"{i + 1:02d}", 13, BLUE, False), (title, 9, NAVY, True)],
        [(f"{secs}초" if secs else "—", 9.5, SUB, False), (f"{acc // 60}:{acc % 60:02d}" if secs else "", 9.5, NAVY, True)],
        [(body, 10, "1B2230", False), ("동작  " + cue, 8.5, BLUE, False)],
        [(short, 8.5, STONE, False)],
    ])
table(["장", "시간", "대본 · 동작", "7분 축약"], rows, [Cm(3.0), Cm(1.5), Cm(10.0), Cm(2.1)])

# ── 3. 쉬운 말 사전 ──
h1("03", "쉬운 말 사전 — 질문이 나오면 이렇게 풀어 말한다")
glossary = [
    ("용적률", "대지 면적 대비 건물 바닥면적 합계의 비율. '이 땅에 얼마나 높이 지었느냐'. 100평 땅에 용적률 250%면 바닥면적 합계 250평까지."),
    ("건폐율", "대지 면적 대비 건물이 땅을 덮은 면적. 50%면 땅의 절반 위에만 건물을 앉힐 수 있다. 용적률 ÷ 건폐율 ≈ 층수."),
    ("수직증축", "기존 건물 위로 층을 더 올리는 것. 구조안전진단에서 기초·기둥이 하중을 견딘다는 판정이 먼저다."),
    ("블랙박스 소공연장", "검은 벽의 빈 상자형 공연장. 객석·무대 배치를 매번 바꿀 수 있어 연극·음악·강연·주민 발표회에 모두 쓴다."),
    ("정기차지(定期借地)", "일본 제도. 기한을 정해 땅을 빌려주고 기한이 끝나면 돌려받는다. 도시마구는 76년간 빌려주고 땅값을 미리 받았다."),
    ("국고보조율 · 매칭", "사업비 중 국비가 차지하는 비율. '국비 50% 매칭'은 지자체가 절반을 내면 나라가 절반을 보태는 구조."),
    ("일몰 조항", "정해진 날짜에 성과를 평가해 기준에 못 미치면 사업을 자동 종료하는 조항. 예산 낭비를 막는 장치."),
    ("연인원", "참여한 사람을 매번 새로 센 숫자. 한 사람이 열 번 오면 열 명. 그래서 '생애 첫 참여자'를 따로 센다."),
    ("유니버설 디자인", "장애 여부·나이와 관계없이 누구나 같은 동선으로 쓰도록 처음부터 설계하는 방식. 단차 0mm가 대표적."),
]
table(["용어", "쉬운 설명"], [[[(k, 10, NAVY, True)], [(v, 9.5, SUB, False)]] for k, v in glossary],
      [Cm(3.6), Cm(13.0)])

# ── 4. 예상 질의응답 ──
h1("04", "예상 질의응답")
for i, (q, a) in enumerate(QA):
    p = para(sb=10)
    run(p, f"Q{i + 1}  ", 9.5, BLUE, True)
    run(p, q, 10.5, NAVY, True)
    p = para(a, 10, SUB, sb=3)
    p.paragraph_format.left_indent = Cm(0.75)

# ── 5. 보좌진 사전 점검 ──
h1("05", "보좌진 사전 점검 — 사실 확인 메모")
para("원 자료(구글 슬라이드 13장)에서 넘어온 수치와 표현을 하나씩 확인한 결과다. ‘정정’은 덱에 이미 반영했다.", 9, STONE, sa=6)
table(["항목", "확인 결과 · 조치"], [[[(k, 9.5, NAVY, True)], [(v, 9.5, SUB, False)]] for k, v in FACT_CHECK],
      [Cm(4.2), Cm(12.4)])

para("원 자료 대비 달라진 점", 9, BLUE, True, sb=14)
for t in [
    "제목 체계: 각 장 제목을 '결론 문장'으로 바꿔, 제목만 넘겨도 논리가 이어지게 했다.",
    "구성: 13장 → 17장. 한 장 요약, 민주당 문화정책 계보, 하루 운영 시간표, 의원실 체크리스트, 출처 부록을 새로 넣었다.",
    "로드맵: 원 자료의 '2029년 신규 참여 40% 미달 시 일몰'과 '2027년 12월 평가 후 중단'이 서로 어긋나 있어, 두 개의 평가 게이트(2027. 12 / 2029)로 정리했다.",
    "재정표: 1단계 예산을 회당 단가(약 194만 원)로 환산해, 의원이 체감할 수 있는 단위로 바꿨다.",
    "해외 사례: 도쿄 사례의 사실관계를 바로잡고(신청사와 옛 부지 구분), 파리·런던은 구체적 사업명과 연도를 붙였다.",
    "디자인: 민주당 파랑 한 가지를 강조색으로 쓰고, 당 상징의 삼색선(파랑·하늘·초록)은 표지·간지·맺음의 서명 요소와 층별 설계의 구역 색으로만 썼다.",
]:
    q = para(sb=4)
    q.paragraph_format.left_indent = Cm(0.45)
    q.paragraph_format.first_line_indent = Cm(-0.45)
    run(q, "·  ", 10, BLUE, True)
    run(q, t, 10, SUB)

# ── 6. 현장 운영 ──
h1("06", "현장 운영 체크리스트")
for t in OPS:
    q = para(sb=5)
    q.paragraph_format.left_indent = Cm(0.6)
    q.paragraph_format.first_line_indent = Cm(-0.6)
    run(q, "□  ", 10.5, BLUE)
    run(q, t, 10, SUB)

doc.core_properties.title = "동네문화 UP — 발표 시나리오 · 보좌진 브리핑"
doc.core_properties.author = SPEAKER
doc.save(OUT)
print("saved", OUT)
