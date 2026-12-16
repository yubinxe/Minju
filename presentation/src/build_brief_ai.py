# -*- coding: utf-8 -*-
"""AI 거버넌스 발제 「8 대 1」 — 발제 대본 · 보좌진 브리핑(A4 .docx)."""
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
import content_ai as C  # noqa: E402
from content_ai import (DATE, FACT_CHECK, GLOSSARY, OPS, QA, SCRIPT, SPEAKER, SPEAKER_ROLE,  # noqa: E402
                        SUBTITLE, TITLE)

OUT = os.path.join(ROOT, "8대1_AI거버넌스_발제대본_보좌진브리핑.docx")
NAVY, BLUE, SUB, STONE, RULE = "141B2D", "0A5FE0", "4B5565", "8A93A3", "DCE6F2"
FONT = "NanumSquare Neo Regular"
FONT_B = "NanumSquare Neo ExtraBold"
FONT_X = "NanumSquare Neo Heavy"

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
    if bold and font == FONT:
        font, bold = FONT_B, False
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
    run(p, f"{no}  ", 10, BLUE, False, FONT_X)
    run(p, t, 15, NAVY, False, FONT_X)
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


def table(headers, rows, widths, head_fill="EAF5FF"):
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
        run(c.paragraphs[0], h, 8.5, STONE, False, FONT_B)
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
para("발제 대본 · 보좌진 브리핑", 9.5, BLUE, font=FONT_B)
para(TITLE, 30, NAVY, sb=6, ls=1.1, font=FONT_X)
para(SUBTITLE, 14, SUB, sb=2)
p = para(sb=14)
rule(p, RULE, 6, "top")
total = sum(x[1] for x in SCRIPT)
meta = [("주제", "국회 과학기술·AI 거버넌스 — 과방위 분리 · 기술영향 검토서 · 국회 AI 펠로십"),
        ("발제", f"{SPEAKER} · {SPEAKER_ROLE}"), ("일자", DATE),
        ("파일", "당 행사용(_당행사) · 학회·포럼·초당적 자리용(_중립) 두 벌, 내용 동일"),
        ("분량", f"슬라이드 13장(본편 12 + 부록 1) · 목표 {total // 60}분 {total % 60:02d}초 · 7분 축약안 포함")]
for k, v in meta:
    q = para(sb=2)
    run(q, f"{k}    ", 9, STONE, True)
    run(q, v, 9.5, SUB)


def bullets(items, mark="·  "):
    for t in items:
        q = para(sb=4)
        q.paragraph_format.left_indent = Cm(0.45)
        q.paragraph_format.first_line_indent = Cm(-0.45)
        run(q, mark, 10, BLUE, True)
        run(q, t, 10, SUB)


h1("01", "발제 전략")
para("핵심 메시지", 9, BLUE, True, sb=2)
para("정부는 AI 체제(AI 기본법 시행, 과학기술부총리)로 바뀌었는데, 이를 심사하는 국회 상임위는 방송과 한 지붕이고 이공계 전문가는 1명이다. "
     "상임위를 나누고, 기술영향 검토서와 국회 AI 펠로십으로 전문성을 보탠다. 마감선은 2028. 5. 30. 23대 국회 원 구성.", 10.5, NAVY, True, sb=2)
para("'기자 출신이 많다'를 이렇게 말한다", 9, BLUE, True, sb=12)
bullets(["숫자로만 말한다. '19명 중 언론·방송 출신 8명, 이공계 1명'(한국경제 분석). 실명은 쓰지 않는다.",
         "곧바로 덧붙인다. '방송을 다루는 상임위이니 언론인 출신이 많은 것은 자연스럽다. 문제는 같은 상임위가 AI까지 맡는 구조다.'",
         "이 한 문장이 빠지면 같은 당 의원 비판으로 읽힌다. 언론·방송 출신 다수가 민주당 소속이라는 점을 잊지 않는다.",
         "과기정통부(부처)는 이미 부총리 부처로 격상됐다. 이번 발제의 과녁은 부처가 아니라 국회 상임위다. 질문에서 '과기부'라고 해도 '과방위'로 바로잡아 답한다."])
para("당 밖에서 쓸 때", 9, BLUE, True, sb=12)
bullets(["중립 파일은 당 로고·당 행사명이 없고, 대본의 당 관련 문장(PARTY_LINE)이 빠진다.",
         "여야 인용을 하나씩 넣었다(국민의힘 간사 2024. 7. / 민주당 과방위원 2026. 7.). 한쪽만 인용하지 않는다.",
         "'국회의 실력'이라는 프레임을 끝까지 유지한다. 학회·업계 청중은 정당보다 제도 설계를 본다."])

h1("02", "장별 대본")
para("대본은 슬라이드 노트에도 들어 있다(발표자 보기 Alt+F5). 당 행사용 파일 3장 노트에는 당 관련 문장 하나가 더 있다.", 9, STONE, sa=6)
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
p = para(sb=6)
run(p, "당 행사용 추가 문장(3장 끝)  ", 9, BLUE, True)
run(p, C.PARTY_LINE, 9.5, SUB)

h1("03", "쉬운 말 사전")
table(["용어", "쉬운 설명"], [[[(k, 10, NAVY, True)], [(v, 9.5, SUB, False)]] for k, v in GLOSSARY],
      [Cm(3.8), Cm(12.8)])

h1("04", "예상 질의응답")
for i, (q, a) in enumerate(QA):
    p = para(sb=10)
    run(p, f"Q{i + 1}  ", 9.5, BLUE, True)
    run(p, q, 10.5, NAVY, True)
    p = para(a, 10, SUB, sb=3)
    p.paragraph_format.left_indent = Cm(0.75)

h1("05", "보좌진 사실 확인 메모")
para("발제의 모든 수치·인용과 출처다. '확인할 것'은 발제 전날 원문으로 다시 본다.", 9, STONE, sa=6)
table(["항목", "확인 결과 · 출처"], [[[(k, 9.5, NAVY, True)], [(v, 9.5, SUB, False)]] for k, v in FACT_CHECK],
      [Cm(4.2), Cm(12.4)])

h1("06", "현장 운영 체크리스트")
for t in OPS:
    q = para(sb=5)
    q.paragraph_format.left_indent = Cm(0.6)
    q.paragraph_format.first_line_indent = Cm(-0.6)
    run(q, "□  ", 10.5, BLUE)
    run(q, t, 10, SUB)

doc.core_properties.title = f"{TITLE} — 발제 대본 · 보좌진 브리핑"
doc.core_properties.author = SPEAKER
doc.save(OUT)
print("saved", OUT)
