# -*- coding: utf-8 -*-
"""브리핑 문서(A4 .docx) 생성기 — spec 하나로 대본·사전·질의응답·사실 확인·체크리스트와 추가 표를 만든다.

spec에서 읽는 이름: META, SCRIPT, GLOSSARY, QA, FACT_CHECK, OPS, 선택: HEXAGON, STRATEGY, EXTRA, ONE_PAGER
- HEXAGON = [(축, 한 줄)] × 6  — docs/HEXAGON.md 2장
- STRATEGY = [(소제목, [불릿...])]  첫 항목이 '핵심 메시지'면 굵은 문단으로
- EXTRA = [(제목, 머리행, [[칸...]], [열 너비 cm])]  국제 비교·신구조문 대비표·정량 모델 등
- ONE_PAGER = dict(asks=[...], numbers=[...], committee=..., budget=..., law=...)  의원실 1쪽 요약
"""
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY, BLUE, SUB, STONE, RULE = "141B2D", "0A5FE0", "4B5565", "8A93A3", "DCE6F2"
FONT, FONT_B, FONT_X = "NanumSquare Neo Regular", "NanumSquare Neo ExtraBold", "NanumSquare Neo Heavy"


class Brief:
    def __init__(self):
        self.doc = Document()
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        sec.left_margin = sec.right_margin = Cm(2.2)
        sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)
        st = self.doc.styles["Normal"]
        st.font.name = FONT
        st.font.size = Pt(10)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        st.paragraph_format.line_spacing = 1.45
        st.paragraph_format.space_after = Pt(0)
        self.sec_no = 0

    def run(self, p, t, size=10, color=SUB, bold=False, font=FONT):
        if bold and font == FONT:
            font, bold = FONT_B, False
        r = p.add_run(t)
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = RGBColor.from_string(color)
        r.font.name = font
        r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), font)
        return r

    def para(self, t="", size=10, color=SUB, bold=False, sb=0, sa=0, font=FONT, ls=None):
        p = self.doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before, pf.space_after = Pt(sb), Pt(sa)
        if ls:
            pf.line_spacing = ls
        if t:
            self.run(p, t, size, color, bold, font)
        return p

    @staticmethod
    def rule(p, color=RULE, sz=6, side="bottom"):
        pPr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        el = OxmlElement(f"w:{side}")
        for k, v in (("val", "single"), ("sz", str(sz)), ("space", "6"), ("color", color)):
            el.set(qn(f"w:{k}"), v)
        bdr.append(el)
        pPr.append(bdr)

    def h1(self, t):
        self.sec_no += 1
        p = self.para(sb=22, sa=8)
        self.run(p, f"{self.sec_no:02d}  ", 10, BLUE, False, FONT_X)
        self.run(p, t, 15, NAVY, False, FONT_X)
        self.rule(p, NAVY, 8)

    def bullets(self, items, mark="·  "):
        for t in items:
            q = self.para(sb=4)
            q.paragraph_format.left_indent = Cm(0.45)
            q.paragraph_format.first_line_indent = Cm(-0.45)
            self.run(q, mark, 10, BLUE, True)
            self.run(q, t, 10, SUB)

    @staticmethod
    def _cell(cell, fill=None):
        tcPr = cell._tc.get_or_add_tcPr()
        if fill:
            shd = OxmlElement("w:shd")
            for k, v in (("val", "clear"), ("color", "auto"), ("fill", fill)):
                shd.set(qn(f"w:{k}"), v)
            tcPr.append(shd)
        mar = OxmlElement("w:tcMar")
        for side, v in (("top", 90), ("bottom", 90), ("left", 100), ("right", 100)):
            e = OxmlElement(f"w:{side}")
            e.set(qn("w:w"), str(v))
            e.set(qn("w:type"), "dxa")
            mar.append(e)
        tcPr.append(mar)

    def table(self, headers, rows, widths):
        widths = [Cm(w) if isinstance(w, (int, float)) else w for w in widths]
        t = self.doc.add_table(rows=1, cols=len(headers))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        tblPr = t._tbl.tblPr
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
        lay = OxmlElement("w:tblLayout")
        lay.set(qn("w:type"), "fixed")
        tblPr.append(lay)
        old = tblPr.find(qn("w:tblW"))
        if old is not None:
            tblPr.remove(old)
        tw = OxmlElement("w:tblW")
        tw.set(qn("w:w"), str(sum(int(w.twips) for w in widths)))
        tw.set(qn("w:type"), "dxa")
        tblPr.append(tw)
        for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
            gc.set(qn("w:w"), str(int(w.twips)))
        for i, h in enumerate(headers):
            c = t.rows[0].cells[i]
            c.width = widths[i]
            self._cell(c, "EAF5FF")
            c.paragraphs[0].paragraph_format.line_spacing = 1.2
            self.run(c.paragraphs[0], h, 8.5, STONE, False, FONT_B)
        for r in rows:
            cells = t.add_row().cells
            for i, v in enumerate(r):
                cells[i].width = widths[i]
                self._cell(cells[i])
                parts = v if isinstance(v, list) else [(v, 9.5, NAVY if i == 0 else SUB, i == 0)]
                for k, (txt, sz, col, bo) in enumerate(parts):
                    p = cells[i].paragraphs[0] if k == 0 else cells[i].add_paragraph()
                    p.paragraph_format.line_spacing = 1.45
                    if k:
                        p.paragraph_format.space_before = Pt(3)
                    self.run(p, txt, sz, col, bo)
        return t

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def build(S, out, label="발표 시나리오 · 보좌진 브리핑"):
    m = S.META
    B = Brief()
    B.para(label, 9.5, BLUE, font=FONT_B)
    B.para(m["title"], 30, NAVY, sb=6, ls=1.1, font=FONT_X)
    B.para(m["subtitle"], 14, SUB, sb=2)
    B.rule(B.para(sb=14), RULE, 6, "top")
    total = sum(x[1] for x in S.SCRIPT)
    meta = [("주제", m.get("topic", m["subtitle"])), ("발표", f"{m['speaker']} · {m['role']}"), ("일자", m["date"])]
    meta += m.get("meta_extra", [])
    meta.append(("분량", f"슬라이드 {len(S.SLIDES)}장 · 목표 {total // 60}분 {total % 60:02d}초 · 7분 축약안 포함"))
    for k, v in meta:
        q = B.para(sb=2)
        B.run(q, f"{k}    ", 9, STONE, True)
        B.run(q, v, 9.5, SUB)

    one = getattr(S, "ONE_PAGER", None)
    if one:
        B.h1("의원실 1쪽 요약")
        B.para("요청", 9, BLUE, True, sb=2)
        B.bullets(one["asks"], "□  ")
        B.para("근거 숫자", 9, BLUE, True, sb=10)
        B.bullets(one["numbers"])
        B.table(["소관", "예산", "근거 법령"], [[one["committee"], one["budget"], one["law"]]], [5.4, 5.6, 5.6])

    hexa = getattr(S, "HEXAGON", None)
    if hexa:
        B.h1("육각형 렌즈")
        B.para("여섯 축 각각에서 이 제안이 무엇인지 한 줄씩. 빈 축이 질의응답의 약점이다(docs/HEXAGON.md).", 9, STONE, sa=6)
        B.table(["축", "이 제안에서의 한 줄"], [[k, v] for k, v in hexa], [3.4, 13.2])

    for head, items in getattr(S, "STRATEGY", []):
        if head.startswith("#"):
            B.h1(head[1:].strip())
            continue
        B.para(head, 9, BLUE, True, sb=12)
        if head == "핵심 메시지":
            B.para(items[0], 10.5, NAVY, True, sb=2)
        else:
            B.bullets(items)

    B.h1("장별 대본")
    B.para("대본은 슬라이드 노트에도 들어 있다(발표자 보기 Alt+F5). 굵은 시간은 누적 경과 시간.", 9, STONE, sa=6)
    rows, acc = [], 0
    for i, (title, secs, body, cue, short) in enumerate(S.SCRIPT):
        acc += secs
        rows.append([[(f"{i + 1:02d}", 13, BLUE, False), (title, 9, NAVY, True)],
                     [(f"{secs}초" if secs else "—", 9.5, SUB, False),
                      (f"{acc // 60}:{acc % 60:02d}" if secs else "", 9.5, NAVY, True)],
                     [(body, 10, "1B2230", False), ("동작  " + cue, 8.5, BLUE, False)],
                     [(short, 8.5, STONE, False)]])
    B.table(["장", "시간", "대본 · 동작", "7분 축약"], rows, [3.0, 1.5, 10.0, 2.1])
    if getattr(S, "PARTY_LINE", None):
        p = B.para(sb=6)
        B.run(p, "당 행사용 추가 문장  ", 9, BLUE, True)
        B.run(p, S.PARTY_LINE, 9.5, SUB)

    for title, head, rows, widths in getattr(S, "EXTRA", []):
        B.h1(title)
        B.table(head, rows, widths)

    B.h1("쉬운 말 사전")
    B.table(["용어", "쉬운 설명"], [[k, v] for k, v in S.GLOSSARY], [3.8, 12.8])
    B.h1("예상 질의응답")
    for i, (q, a) in enumerate(S.QA):
        p = B.para(sb=10)
        B.run(p, f"Q{i + 1}  ", 9.5, BLUE, True)
        B.run(p, q, 10.5, NAVY, True)
        B.para(a, 10, SUB, sb=3).paragraph_format.left_indent = Cm(0.75)
    B.h1("보좌진 사실 확인 메모")
    B.para("모든 수치·인용과 출처. '확인할 것'은 발표 전날 원문으로 다시 본다.", 9, STONE, sa=6)
    B.table(["항목", "확인 결과 · 출처"], [[k, v] for k, v in S.FACT_CHECK], [4.2, 12.4])
    B.h1("현장 운영 체크리스트")
    for t in S.OPS:
        q = B.para(sb=5)
        q.paragraph_format.left_indent = Cm(0.6)
        q.paragraph_format.first_line_indent = Cm(-0.6)
        B.run(q, "□  ", 10.5, BLUE)
        B.run(q, t, 10, SUB)
    B.doc.core_properties.title = f"{m['title']} — {label}"
    B.doc.core_properties.author = m["speaker"]
    B.doc.save(out)
    return out
