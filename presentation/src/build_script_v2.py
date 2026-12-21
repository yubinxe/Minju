# -*- coding: utf-8 -*-
"""동네문화 UP 2.0 — 발표 시나리오 · 보좌진 브리핑(A4 .docx)."""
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
from content_v2 import (DATE, EVENT, FACT_CHECK, GLOSSARY, OPS, QA, SCRIPT, SPEAKER, SPEAKER_ROLE,  # noqa: E402
                        SUBTITLE, TITLE)

OUT = os.path.join(ROOT, "동네문화UP_2.0_발표시나리오_보좌진브리핑.docx")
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
para("발표 시나리오 · 보좌진 브리핑", 9.5, BLUE, font=FONT_B)
para(TITLE, 30, NAVY, sb=6, ls=1.1, font=FONT_X)
para(SUBTITLE, 14, SUB, sb=2)
p = para(sb=14)
rule(p, RULE, 6, "top")
total = sum(x[1] for x in SCRIPT)
meta = [("행사", EVENT), ("발표", f"{SPEAKER} · {SPEAKER_ROLE}"), ("일자", DATE),
        ("분량", f"슬라이드 15장(본편 14 + 부록 1) · 목표 {total // 60}분 {total % 60:02d}초 · 7분 축약안 포함")]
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


# ── 1. 1.0 진단 ──
h1("01", "1.0은 왜 상을 받지 못했나 — 보좌진 진단")
para("심사 결과표를 보지 못했으므로 아래는 원인 추정이다. 정책발표 심사가 흔히 보는 독창성 · 실현 가능성 · 당 정체성 · 근거 기준으로 1.0을 다시 읽었다.", 9, STONE, sa=6)
table(["기준", "1.0의 약점", "2.0의 처방"], [
    [[("독창성", 10, NAVY, True)], [("'주민센터 위 증축'은 생활SOC 복합화·LH 청사 복합개발과 겹쳐 보인다", 9.5, SUB, False)],
     [("이미 통과한 특별법의 빈칸('할 수 있다')을 짚고, 시행령에 '문화 한 층'을 넣는 좁고 날카로운 요청으로 바꿨다", 9.5, SUB, False)]],
    [[("시의성", 10, NAVY, True)], [("왜 지금인지가 없었다", 9.5, SUB, False)],
     [("2026. 8. 20. 특별법 통과 → 공포 6개월 뒤 시행 → 시행령·지침을 쓰는 지금이 유일한 창이라는 논리", 9.5, SUB, False)]],
    [[("실현 가능성", 10, NAVY, True)], [("2개 층 수직증축은 구조·비용 질문에 약하다", 9.5, SUB, False)],
     [("새로 짓는 복합개발에 넣는 방식으로 축을 옮기고, 증축은 구조진단 통과 시에만. 공사 전 저녁 개방부터", 9.5, SUB, False)]],
    [[("근거", 10, NAVY, True)], [("124.5%, 49.9/18.1/35.2/2.4%, '광역 15-7'이 원문 확인 불가", 9.5, SUB, False)],
     [("확인 불가 수치를 모두 빼고, 보도·공공기관 자료로 확인한 수치(64.5%, 23.9%, 42곳 중 3곳, 약 200곳)로 교체", 9.5, SUB, False)]],
    [[("리더십", 10, NAVY, True)], [("제안 뒤 '누가 끝까지 보는가'가 없었다", 9.5, SUB, False)],
     [("청년 감사단 · 분기 공개 리포트 · 일몰 권고 — 민주청년이 맡는 역할을 13장에 명시", 9.5, SUB, False)]],
], [Cm(2.6), Cm(6.4), Cm(7.6)])

h1("02", "발표 전략")
para("핵심 메시지", 9, BLUE, True, sb=2)
para("청사를 다시 지을 때, 문화도 한 층. 이미 통과한 특별법의 시행령에 '문화 한 층' 기준을 넣고, 공사 전 저녁부터 열고, 성과가 없으면 멈춘다.", 10.5, NAVY, True, sb=2)
para("심사석이 기억해야 할 세 개의 숫자", 9, BLUE, True, sb=12)
bullets(["42곳 중 3곳 — 2017년 대상지 중 8년간 완료된 곳. '건물 짓는 방식만으로는 늦다'는 근거.",
         "세 명 중 두 명 — 1년 동안 공연·전시를 한 번도 못 본 서울 장애인. 정책의 이유.",
         "40% — 생애 첫 참여자 목표. 못 넘으면 멈춘다는 책임의 숫자."])
para("말하는 원칙", 9, BLUE, True, sb=12)
bullets(["비율은 사람 수로. 64.5%는 '세 분 중 두 분', 0.7%는 '천 분 중 일곱 분'.",
         "제안치(10%, 22시, 40%, 5.6억 원)는 질문이 나오기 전에 먼저 '제안치'라고 밝힌다. 신뢰가 올라간다.",
         "'200곳'은 국유 청·관사 계획이다. '주민센터 200곳'이라고 말하지 않는다.",
         "각 장의 결론을 제목에 써 두었다. 말이 막히면 제목을 그대로 읽는다.",
         "2장(세 가지 요청)과 11장(세 개의 레버)은 축약 시에도 남긴다."])

h1("03", "장별 대본")
para("대본은 슬라이드 노트에도 들어 있다(발표자 보기 Alt+F5). 굵은 시간은 누적 경과 시간.", 9, STONE, sa=6)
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

h1("04", "쉬운 말 사전")
table(["용어", "쉬운 설명"], [[[(k, 10, NAVY, True)], [(v, 9.5, SUB, False)]] for k, v in GLOSSARY],
      [Cm(3.8), Cm(12.8)])

h1("05", "예상 질의응답")
for i, (q, a) in enumerate(QA):
    p = para(sb=10)
    run(p, f"Q{i + 1}  ", 9.5, BLUE, True)
    run(p, q, 10.5, NAVY, True)
    p = para(a, 10, SUB, sb=3)
    p.paragraph_format.left_indent = Cm(0.75)

h1("06", "보좌진 사실 확인 메모")
para("2.0의 모든 수치와 그 출처다. '확인할 것'은 발표 전날 원문으로 다시 본다.", 9, STONE, sa=6)
table(["항목", "확인 결과 · 출처"], [[[(k, 9.5, NAVY, True)], [(v, 9.5, SUB, False)]] for k, v in FACT_CHECK],
      [Cm(4.2), Cm(12.4)])

h1("07", "현장 운영 체크리스트")
for t in OPS:
    q = para(sb=5)
    q.paragraph_format.left_indent = Cm(0.6)
    q.paragraph_format.first_line_indent = Cm(-0.6)
    run(q, "□  ", 10.5, BLUE)
    run(q, t, 10, SUB)

doc.core_properties.title = f"{TITLE} — 발표 시나리오 · 보좌진 브리핑"
doc.core_properties.author = SPEAKER
doc.save(OUT)
print("saved", OUT)
