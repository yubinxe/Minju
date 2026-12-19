# -*- coding: utf-8 -*-
"""동네문화 UP — 16:9 정책발표 덱 빌드.

python3 presentation/src/build_deck.py  →  presentation/동네문화UP_정책발표.pptx
모핑 전환(구버전은 페이드로 대체) · 자동 재생 등장 효과 · 발표자 노트 포함.
"""
import os
import sys

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from content import DATE, EVENT, SCRIPT, SPEAKER, SPEAKER_ROLE  # noqa: E402

ASSET = lambda n: os.path.join(ROOT, "assets", n)  # noqa: E731
OUT = os.path.join(ROOT, "동네문화UP_정책발표.pptx")

# ── 팔레트 ────────────────────────────────────────────────────────────
C = dict(
    ink="0B1A30",      # 어두운 장 배경
    navy="13284B",     # 본문 강조 남색
    blue="0050A0",     # 민주당 파랑 — 유일한 강조색
    sky="2E9AD8",      # 보조(삼색선·차트 대비)
    green="1E9E5A",    # 보조(삼색선·무장애)
    ivory="F5F3EE",    # 밝은 장 배경
    paper="FFFFFF",
    text="1B2230",
    sub="545C6B",
    stone="8C929C",
    rule="D6D2C8",
    tint="E6EDF6",     # 파랑 옅은 면
    tint2="D3DFEE",
    warm="E9C57E",     # 켜진 창
    slate="1B2B47",    # 어두운 장의 기존 층
    slatewin="26395A",
    mute="A7B2C4",
    sand="DCD7CC",
    skytint="D7EAF6",
    greentint="D9EFE2",
)
F_L, F_R, F_M, F_S, F_B = (
    "Pretendard Light", "Pretendard", "Pretendard Medium", "Pretendard SemiBold", "Pretendard")

W, H = 13.333, 7.5
ML, MR = 0.65, 12.68  # 좌우 그리드선

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


def rgb(h):
    return RGBColor.from_string(h)


# ── 기본 도형 ─────────────────────────────────────────────────────────
def bg(slide, color):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = rgb(color)


def rect(slide, x, y, w, h, fill=None, line=None, lw=0.75, name=None,
         shape=MSO_SHAPE.RECTANGLE, dash=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    st = s._element.find(qn("p:style"))
    if st is not None:
        s._element.remove(st)
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(lw)
        if dash:
            s.line.dash_style = dash
    else:
        s.line.fill.background()
    if name:
        s.name = name
    return s


def hline(slide, x, y, w, color=None, weight=0.6, name=None):
    """두께(pt) 지정 가로선 — 사각형으로 그려 렌더러 차이를 없앤다."""
    return rect(slide, x, y, w, weight / 72.0, fill=color or C["rule"], name=name)


def vline(slide, x, y, h, color=None, weight=0.6, name=None):
    return rect(slide, x, y, weight / 72.0, h, fill=color or C["rule"], name=name)


def dashed_v(slide, x, y, h, color, weight=1.0):
    c = slide.shapes.add_connector(1, Inches(x), Inches(y), Inches(x), Inches(y + h))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(weight)
    c.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    st = c._element.find(qn("p:style"))
    if st is not None:
        c._element.remove(st)
    return c


def _font(run, face, size, color, bold=False, spc=None):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.color.rgb = rgb(color)
    f.name = face
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", face)
    if spc is not None:
        rPr.set("spc", str(int(spc)))


def R(text, size=12, color=None, face=F_R, bold=False, spc=None):
    return dict(text=text, size=size, color=color or C["text"], face=face, bold=bold, spc=spc)


def P(*runs, align="l", ls=None, sb=0, sa=0, hang=0):
    return dict(runs=list(runs), align=align, ls=ls, sb=sb, sa=sa, hang=hang)


ALIGN = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}
ANCH = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}


def text(slide, x, y, w, h, paras, anchor="t", name=None):
    s = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = s.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    tf.vertical_anchor = ANCH[anchor]
    if isinstance(paras, dict):
        paras = [paras]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = ALIGN[p["align"]]
        if p["ls"]:
            para.line_spacing = p["ls"]
        if p["sb"]:
            para.space_before = Pt(p["sb"])
        if p["sa"]:
            para.space_after = Pt(p["sa"])
        if p.get("hang"):
            pPr = para._p.get_or_add_pPr()
            pPr.set("marL", str(int(Inches(p["hang"]))))
            pPr.set("indent", str(-int(Inches(p["hang"]))))
        for r in p["runs"]:
            run = para.add_run()
            run.text = r["text"]
            _font(run, r["face"], r["size"], r["color"], r["bold"], r["spc"])
    if name:
        s.name = name
    return s


def t1(slide, x, y, w, h, s, size=12, color=None, face=F_R, bold=False, spc=None,
       align="l", ls=None, anchor="t", name=None):
    """한 문단 단축형. 줄바꿈(\n)은 문단으로 나눈다."""
    paras = [P(R(line, size, color, face, bold, spc), align=align, ls=ls) for line in s.split("\n")]
    return text(slide, x, y, w, h, paras, anchor=anchor, name=name)


def picture(slide, path, x, y, w, h, name=None):
    iw, ih = Image.open(path).size
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    box, img = w / h, iw / ih
    if img > box:
        c = (1 - box / img) / 2
        pic.crop_left = pic.crop_right = c
    else:
        c = (1 - img / box) / 2
        pic.crop_top = pic.crop_bottom = c
    if name:
        pic.name = name
    return pic


# ── 전환 · 애니메이션 XML ────────────────────────────────────────────
NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_MC = "http://schemas.openxmlformats.org/markup-compatibility/2006"
NS_P14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"
NS_P159 = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"


def transition(slide, kind="morph", dur=1000):
    if kind == "morph":
        choice = (f'<mc:Choice xmlns:p159="{NS_P159}" Requires="p159">'
                  f'<p:transition spd="slow" p14:dur="{dur}"><p159:morph option="byObject"/></p:transition>'
                  f'</mc:Choice>')
    else:
        choice = (f'<mc:Choice Requires="p14">'
                  f'<p:transition spd="slow" p14:dur="{dur}"><p:fade/></p:transition></mc:Choice>')
    xml = (f'<mc:AlternateContent xmlns:mc="{NS_MC}" xmlns:p="{NS_P}" xmlns:p14="{NS_P14}">'
           f'{choice}<mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback>'
           f'</mc:AlternateContent>')
    el = etree.fromstring(xml)
    slide._element.find(qn("p:clrMapOvr")).addnext(el)
    return el


class Anim:
    """슬라이드 진입 직후 자동 재생되는 등장 효과 시퀀스."""

    def __init__(self):
        self.items = []
        self.t = 0

    def add(self, shapes, eff="rise", at=None, dur=600, gap=110):
        if not isinstance(shapes, (list, tuple)):
            shapes = [shapes]
        start = self.t if at is None else at
        for i, s in enumerate(shapes):
            self.items.append((s, eff, start + i * gap, dur))
        self.t = start + (len(shapes) - 1) * gap + gap
        return self

    def pause(self, ms):
        self.t += ms
        return self


def _behaviors(spid, eff, dur, ids):
    vis = (f'<p:set><p:cBhvr><p:cTn id="{next(ids)}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
           f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>'
           f'</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>')
    if eff == "fade":
        return 10, 0, vis + (f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{next(ids)}" dur="{dur}"/>'
                             f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>')
    if eff in ("wipe-left", "wipe-up"):
        flt, sub = ("wipe(left)", 8) if eff == "wipe-left" else ("wipe(down)", 4)
        return 22, sub, vis + (f'<p:animEffect transition="in" filter="{flt}"><p:cBhvr><p:cTn id="{next(ids)}" dur="{dur}"/>'
                               f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>')
    # rise: 페이드 + 짧은 상승(감속) — 과장 없는 등장
    def axis(attr, frm, to):
        return (f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{next(ids)}" dur="{dur}" decel="100000" fill="hold"/>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr>'
                f'<p:tavLst><p:tav tm="0"><p:val><p:strVal val="{frm}"/></p:val></p:tav>'
                f'<p:tav tm="100000"><p:val><p:strVal val="{to}"/></p:val></p:tav></p:tavLst></p:anim>')
    body = vis + (f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{next(ids)}" dur="{dur}"/>'
                  f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>')
    body += axis("ppt_x", "#ppt_x", "#ppt_x") + axis("ppt_y", "#ppt_y+.025", "#ppt_y")
    return 42, 0, body


def apply_anim(slide, anim):
    if not anim.items:
        return
    ids = iter(range(5, 100000))
    effects, bld = [], []
    for k, (shape, eff, delay, dur) in enumerate(anim.items):
        spid = shape.shape_id
        ctn = next(ids)
        preset, sub, body = _behaviors(spid, eff, dur, ids)
        node = "afterEffect" if k == 0 else "withEffect"
        effects.append(
            f'<p:par><p:cTn id="{ctn}" presetID="{preset}" presetClass="entr" presetSubtype="{sub}" fill="hold" '
            f'grpId="0" nodeType="{node}"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst>'
            f'<p:childTnLst>{body}</p:childTnLst></p:cTn></p:par>')
        if shape._element.tag == qn("p:sp"):
            has_text = shape.has_text_frame and shape.text_frame.text.strip() != ""
            bld.append(f'<p:bldP spid="{spid}" grpId="0"{"" if has_text else " animBg=\"1\""}/>')
    xml = (
        f'<p:timing xmlns:p="{NS_P}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
        f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
        f'<p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/>'
        f'<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>'
        f'<p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
        + "".join(effects) +
        f'</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
        f'</p:childTnLst></p:cTn>'
        f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
        f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
        f'</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>'
        + (f'<p:bldLst>{"".join(bld)}</p:bldLst>' if bld else "") +
        f'</p:timing>')
    el = etree.fromstring(xml)
    sld = slide._element
    ac = sld.find("{%s}AlternateContent" % NS_MC)
    (ac if ac is not None else sld.find(qn("p:clrMapOvr"))).addnext(el)


def notes(slide, idx):
    title, sec, body, cue, short = SCRIPT[idx]
    tf = slide.notes_slide.notes_text_frame
    tf.text = f"[{title} · 목표 {sec}초]\n\n{body}\n\n— 동작: {cue}\n— 7분 축약: {short}"


# ── 공통 크롬 ────────────────────────────────────────────────────────
TOTAL = 16


def tri(slide, x, y, seg=0.42, h=0.045, colors=("blue", "sky", "green"), prefix="!!tri"):
    out = []
    for i, c in enumerate(colors):
        out.append(rect(slide, x + i * seg, y, seg, h, fill=C[c], name=f"{prefix}{i}"))
    return out


def chrome(slide, no, kicker, title, dark=False):
    bg(slide, C["ink"] if dark else C["ivory"])
    fg_meta = C["mute"] if dark else C["stone"]
    t1(slide, ML, 0.5, 8.5, 0.3, kicker, 10.5, C["sky"] if dark else C["blue"], F_S, spc=30, name="!!kicker")
    ttl = t1(slide, ML, 0.8, 10.6, 0.62, title, 26, C["paper"] if dark else C["text"], F_B, bold=True, spc=-60,
             name="!!title")
    hline(slide, ML, 1.55, MR - ML, C["slatewin"] if dark else C["rule"], 0.75, name="!!titlerule")
    # 우상단 브랜드
    tri(slide, MR - 0.54, 0.47, seg=0.18, h=0.03, prefix="!!brandtri")
    t1(slide, MR - 2.2, 0.56, 2.2, 0.24, "동네문화 UP", 9.5, C["paper"] if dark else C["navy"], F_S, align="r",
       spc=20, name="!!brand")
    # 하단
    t1(slide, ML, 7.0, 9, 0.22, EVENT, 8, fg_meta, F_R, spc=10, name="!!foot")
    t1(slide, MR - 1.0, 7.0, 1.0, 0.22, f"{no:02d} / {TOTAL}", 8, fg_meta, F_M, align="r", spc=40, name="!!page")
    return ttl


def source(slide, s, y=6.6, dark=False):
    return t1(slide, ML, y, MR - ML, 0.25, s, 8.5, C["mute"] if dark else C["stone"], F_R)


# ── 건물 입면(표지 · 층별 설계 · 맺음에서 모핑으로 이어짐) ────────────
def building(slide, x, ground, w, fh, scheme, labels=None):
    """5개 층(1F 하단). scheme: cover | plan | closing."""
    floors = []
    gap = 0.05 if scheme != "plan" else 0.0
    for i in range(5):
        y = ground - (i + 1) * fh
        new = i >= 3
        if scheme == "cover":
            fill = C["blue"] if new else C["slate"]
        elif scheme == "closing":
            fill = C["blue"] if new else C["slate"]
        else:
            fill = C["blue"] if new else (C["skytint"] if i >= 1 else C["greentint"])
        seam = 0.03 if (scheme == "plan" and i == 4) else 0  # 복층(4–5F) 이음선 제거
        f = rect(slide, x, y + gap, w, fh - gap + seam, fill=fill, name=f"!!fl{i + 1}")
        floors.append(f)
    roof = rect(slide, x - 0.06, ground - 5 * fh - 0.06 + (0.05 if scheme != "plan" else 0), w + 0.12, 0.06,
                fill=C["navy"] if scheme == "plan" else C["sky"], name="!!roof")
    ext = 0.3 if scheme == "plan" else 0.9
    grd = hline(slide, x - ext, ground, w + 2 * ext, C["slatewin"] if scheme != "plan" else C["stone"], 1.0,
                name="!!ground")
    wins = []
    if scheme in ("cover", "closing"):
        n = 6
        ww, wh = w / (n * 1.7), fh * 0.38
        for i in range(5):
            new = i >= 3
            lit = new or scheme == "closing"
            y = ground - (i + 1) * fh + gap + (fh - gap - wh) / 2
            for k in range(n):
                wx = x + (w - n * ww) / (n + 1) * (k + 1) + ww * k
                if i == 0 and k in (2, 3):
                    continue
                wins.append(rect(slide, wx, y, ww, wh, fill=C["warm"] if lit else C["slatewin"]))
        # 1층 출입구
        dw = w * 0.16
        wins.append(rect(slide, x + (w - dw) / 2, ground - fh * 0.78, dw, fh * 0.78,
                         fill=C["warm"] if scheme == "closing" else C["slatewin"]))
    return floors, roof, grd, wins


# ════════════════════════════════════════════════════════════════════
# 01 표지
# ════════════════════════════════════════════════════════════════════
def s01():
    s = prs.slides.add_slide(BLANK)
    bg(s, C["ink"])
    a = Anim()
    k1 = t1(s, ML, 0.5, 8.5, 0.3, EVENT, 10, C["mute"], F_M, spc=20, name="!!kicker")
    k2 = t1(s, MR - 4, 0.5, 4, 0.3, "생활권 문화기본권 정책제안", 10, C["sky"], F_S, align="r", spc=20, name="!!brand")
    over = t1(s, ML, 2.2, 7.2, 0.35, "노후 동주민센터 수직 증축 · 생활권 복합문화센터 확충", 13, "8FC3EC", F_S, spc=10)
    title = t1(s, ML - 0.04, 2.62, 7.4, 1.25, "동네문화 UP", 68, C["paper"], F_B, bold=True, spc=-150, name="!!title")
    head = t1(s, ML, 3.95, 7.4, 0.6, "층을 올리면, 동네가 켜집니다", 28, "E6EBF2", F_L, spc=-40, name="!!headline")
    trio = tri(s, ML + 0.02, 4.86, seg=0.5, h=0.05)
    pres = text(s, ML, 6.35, 7.5, 0.5, [
        P(R("발표  ", 10, C["mute"], F_M, spc=20), R(SPEAKER, 12, C["paper"], F_S, spc=10)),
        P(R(SPEAKER_ROLE, 9.5, C["mute"], F_R, spc=10), sb=3)], name="!!foot")
    date = t1(s, MR - 2.2, 6.55, 2.2, 0.3, DATE, 10.5, C["mute"], F_M, align="r", spc=40, name="!!page")

    floors, roof, grd, wins = building(s, 8.75, 6.15, 3.25, 0.6, "cover")
    # 주석
    lab_new = t1(s, 12.1, 3.2, 1.2, 0.5, "증축 +2개 층\n문화", 9, "8FC3EC", F_S, ls=1.2)
    lab_old = t1(s, 12.1, 4.75, 1.2, 0.5, "기존 청사\n행정", 9, C["mute"], F_M, ls=1.2)

    a.add([k1, k2], "fade", dur=700, gap=0)
    a.add([grd], "wipe-left", dur=700)
    a.add(floors[:3], "wipe-up", dur=450, gap=150)
    a.add(wins[:16], "fade", dur=300, gap=0)
    a.add([lab_old], "fade", dur=500)
    a.pause(150)
    a.add([floors[3], floors[4], roof], "wipe-up", dur=550, gap=230)
    a.add(wins[16:], "fade", dur=600, gap=0)
    a.add([lab_new], "fade", dur=500)
    a.add([over], "rise", at=300, dur=700)
    a.add([title], "rise", at=450, dur=800)
    a.add([head], "rise", at=900, dur=800)
    a.add(trio, "wipe-left", at=1300, dur=400, gap=180)
    a.add([pres, date], "fade", at=1700, dur=700, gap=100)
    transition(s, "fade", 900)
    apply_anim(s, a)
    notes(s, 0)


# ════════════════════════════════════════════════════════════════════
# 02 한 장 요약
# ════════════════════════════════════════════════════════════════════
def s02():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 2, "요약", "사지 않고, 올려서, 밤까지 엽니다")
    cols = [
        ("01", "문제", "124.5%", "땅은 없다,\n그러나 위는 비어 있다",
         "서울 30년 이상 노후 공공건축물 평균 용적률 124.5%. 집 앞 문화행사 실제 참여는 18.1%에 그친다."),
        ("02", "해법", "+2개 층", "주민센터 위에\n문화를 올린다",
         "증축부 80석 소공연장, 22시까지 여는 북라운지, 단차 없는 1층. 낮에는 민원, 밤에는 문화."),
        ("03", "실행", "50%", "국회가 쥔\n세 개의 레버",
         "국토계획법·공유재산법 용적률 특례, 국비 50% 매칭 기금, 지역구 1호 선도사업."),
        ("04", "검증", "40%", "숫자로 증명 못 하면\n멈춘다",
         "생애 첫 문화 참여자 40% 미달 생활권은 확대 없이 일몰. 장애인 참여율 2.4% → 15%."),
    ]
    a = Anim()
    cw = (MR - ML) / 4
    for i, (no, lab, big, head, body) in enumerate(cols):
        x = ML + i * cw
        pad = 0 if i == 0 else 0.32
        if i:
            vline(s, x, 2.05, 4.35, C["rule"], 0.75)
        g = [
            t1(s, x + pad, 2.05, cw - pad - 0.2, 0.3, f"{no}   {lab}", 10.5, C["blue"], F_S, spc=40),
            t1(s, x + pad, 2.45, cw - pad - 0.1, 0.9, big, 40, C["navy"] if i < 3 else C["blue"], F_L, spc=-60),
            hline(s, x + pad, 3.5, 0.5, C["blue"], 1.5),
            t1(s, x + pad, 3.75, cw - pad - 0.2, 0.9, head, 17, C["text"], F_B, bold=True, spc=-40, ls=1.18),
            t1(s, x + pad, 4.8, cw - pad - 0.28, 1.5, body, 12, C["sub"], F_R, ls=1.5),
        ]
        a.add(g, "rise", at=200 + i * 260, gap=70)
    transition(s)
    apply_anim(s, a)
    notes(s, 1)


# ════════════════════════════════════════════════════════════════════
# 03 진단 · 124.5%
# ════════════════════════════════════════════════════════════════════
def s03():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 3, "Ⅰ  진단  ·  01 공간", "땅은 없다지만, 노후 동주민센터 위는 비어 있다")
    a = Anim()
    big = t1(s, ML - 0.05, 1.95, 6.2, 1.5, "124.5%", 96, C["blue"], F_L, spc=-250, name="!!bignum")
    cap = text(s, ML, 3.55, 5.9, 1.1, [
        P(R("서울 30년 이상 노후 공공건축물 평균 용적률", 15.5, C["text"], F_S, spc=-20)),
        P(R("법정 한도의 절반 수준. 수백억 원대 신규 부지 매입 없이, 기존 청사 위 수직 증·개축만으로 "
            "생활권 문화센터를 세울 수 있다.", 12, C["sub"], F_R), ls=1.5, sb=6)])
    bar = rect(s, ML, 4.95, 0.05, 1.25, fill=C["blue"])
    easy = text(s, ML + 0.28, 4.92, 5.6, 1.35, [
        P(R("쉽게 말하면", 10, C["blue"], F_S, spc=30)),
        P(R("다섯 층까지 지을 수 있는 땅에", 15, C["text"], F_M, spc=-20), sb=5),
        P(R("두 층 반만 지어 둔 셈입니다.", 15, C["text"], F_B, bold=True, spc=-20)),
        P(R("예시 — 제3종일반주거지역 서울시 조례 상한 250%, 건폐율 50% 가정", 9, C["stone"], F_R), sb=7)])

    # 오른쪽: 용적 도해
    bx, bw, top, gnd = 8.15, 2.75, 2.05, 6.3
    hh = gnd - top
    cap_box = rect(s, bx, top, bw, hh, fill=C["tint"], line=C["blue"], lw=1.0, dash=MSO_LINE_DASH_STYLE.DASH)
    seps = [hline(s, bx, top + hh / 5 * k, bw, C["tint2"], 0.75) for k in range(1, 5)]
    fill_h = hh * 124.5 / 250
    built = rect(s, bx, gnd - fill_h, bw, fill_h, fill=C["navy"])
    gl = hline(s, bx - 0.5, gnd, bw + 1.0, C["stone"], 1.0)
    lx = bx + bw + 0.22
    l_top = text(s, lx, top - 0.05, 1.6, 0.6, [
        P(R("250%", 13, C["blue"], F_S)), P(R("조례 상한(예시)", 9, C["stone"], F_R), sb=1)])
    l_sky = text(s, lx, top + (hh - fill_h) / 2 - 0.3, 1.6, 0.7, [
        P(R("남은 하늘", 13, C["blue"], F_B, bold=True)), P(R("약 125%p", 11, C["blue"], F_M), sb=1)])
    l_now = text(s, lx, gnd - fill_h - 0.05, 1.6, 0.6, [
        P(R("124.5%", 13, C["navy"], F_S)), P(R("현재 평균", 9, C["stone"], F_R), sb=1)])
    tick1 = hline(s, bx + bw, top, 0.15, C["blue"], 1.0)
    tick2 = hline(s, bx + bw, gnd - fill_h, 0.15, C["navy"], 1.0)
    src = source(s, "출처: 국토연구원·건설산업연구원, 노후 공공건축물 복합개발 실태 분석(원 발표자료 인용)  |  "
                    "예시 상한: 서울특별시 도시계획 조례 용도지역별 용적률")

    a.add([big], "rise", dur=800)
    a.add([cap], "rise")
    a.add([gl], "wipe-left", at=400, dur=500)
    a.add([built], "wipe-up", dur=900)
    a.add([tick2, l_now], "fade", dur=400, gap=0)
    a.add([cap_box] + seps, "fade", dur=700, gap=0)
    a.add([tick1, l_top, l_sky], "fade", dur=500, gap=120)
    a.add([bar, easy], "rise", dur=600, gap=80)
    a.add([src], "fade")
    transition(s)
    apply_anim(s, a)
    notes(s, 2)


# ════════════════════════════════════════════════════════════════════
# 04 진단 · 관심과 참여
# ════════════════════════════════════════════════════════════════════
def s04():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 4, "Ⅰ  진단  ·  02 사람", "관심은 절반, 실제 참여는 다섯 명 중 한 명도 안 된다")
    a = Anim()
    x0, unit = ML, 0.1  # 1%p = 0.1in
    groups = [
        ("일반 서울시민", "거주지 주변 소규모 문화행사", 49.9, 18.1, "31.8", 1.95),
        ("장애인 시민", "거주지 주변 소규모 문화행사", 35.2, 2.4, "32.8", 4.0),
    ]
    for name, subl, want, did, gap, y in groups:
        lab = text(s, x0, y, 5.5, 0.5, [P(R(name, 15, C["text"], F_B, bold=True, spc=-20),
                                         R("   " + subl, 10, C["stone"], F_R))])
        gp = text(s, 6.25, y + 0.02, 2.05, 0.4, [P(R("격차 ", 10, C["stone"], F_R),
                                                    R(f"{gap}%p", 15, C["blue"], F_B, bold=True))], name=None)
        gp.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
        b1 = rect(s, x0, y + 0.55, want * unit, 0.36, fill=C["tint2"])
        v1 = text(s, x0 + want * unit + 0.12, y + 0.55, 3.0, 0.36, [
            P(R(f"{want}%", 14, C["navy"], F_S), R("  향후 참여 의향", 10, C["sub"], F_R))], anchor="m")
        b2 = rect(s, x0, y + 1.0, max(did * unit, 0.06), 0.36, fill=C["blue"])
        v2 = text(s, x0 + max(did * unit, 0.06) + 0.12, y + 1.0, 3.2, 0.36, [
            P(R(f"{did}%", 14, C["blue"], F_B, bold=True), R("  최근 1년 실제 참여", 10, C["sub"], F_R))], anchor="m")
        a.add([lab, gp], "fade", dur=500, gap=60)
        a.add([b1], "wipe-left", dur=700, gap=0)
        a.add([v1], "fade", dur=400)
        a.add([b2], "wipe-left", dur=700, gap=0)
        a.add([v2], "fade", dur=400)
        a.pause(150)
    # 오른쪽 해석
    rx = 9.0
    vl = vline(s, rx - 0.35, 1.95, 4.45, C["rule"], 0.75)
    h = t1(s, rx, 1.95, 3.7, 0.3, "가고 싶은 사람 중 실제로 간 사람", 11, C["blue"], F_S, spc=10)
    st1 = text(s, rx, 2.4, 3.7, 1.0, [P(R("3명 중 1명", 30, C["navy"], F_L, spc=-60)),
                                      P(R("일반 시민 · 18.1 ÷ 49.9 ≈ 36%", 10, C["stone"], F_R), sb=2)])
    st2 = text(s, rx, 3.55, 3.7, 1.0, [P(R("15명 중 1명", 30, C["blue"], F_B, bold=True, spc=-60)),
                                      P(R("장애인 시민 · 2.4 ÷ 35.2 ≈ 7%", 10, C["stone"], F_R), sb=2)])
    hl = hline(s, rx, 4.75, 3.68, C["rule"], 0.75)
    st3 = text(s, rx, 4.9, 3.7, 1.4, [
        P(R("같은 조사, 다른 각도", 10, C["blue"], F_S, spc=10)),
        P(R("장애인 64.5%", 15, C["text"], F_B, bold=True), R("는 최근 1년 문화예술 관람 경험이 전혀 없다", 11.5, C["sub"], F_R),
          sb=4, ls=1.35),
        P(R("일반 시민은 23.9%", 11, C["stone"], F_R), sb=3)])
    src = source(s, "출처: 서울문화재단 「2024 서울시민 문화향유 실태조사」(2025. 6. 발표) — 의향은 향후, 참여는 최근 1년 기준으로 시점 차이 있음")
    a.add([vl, h], "fade", dur=400, gap=60)
    a.add([st1, st2], "rise", gap=260)
    a.add([hl, st3], "rise", gap=120)
    a.add([src], "fade")
    transition(s)
    apply_anim(s, a)
    notes(s, 3)


# ════════════════════════════════════════════════════════════════════
# 05 진단 · 세 가지 빈칸 → 전환
# ════════════════════════════════════════════════════════════════════
def s05():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 5, "Ⅰ  진단  ·  03 원인과 전환", "전시성 대형 행사에서, 매일 쓰는 생활권 거점으로")
    a = Anim()
    lx, rx, cw = 2.35, 7.75, 4.75
    panel = rect(s, rx - 0.3, 1.85, MR - rx + 0.3, 4.6, fill=C["tint"])
    hl = text(s, lx, 2.0, cw, 0.8, [P(R("지금 · 전시·공급 중심 행정", 10, C["stone"], F_S, spc=20)),
                                    P(R("한강·도심 대형 행사 편중", 18, C["sub"], F_B, bold=True, spc=-30), sb=4)])
    hr = text(s, rx, 2.0, cw, 0.8, [P(R("동네문화 UP · 생활권 운영 중심", 10, C["blue"], F_S, spc=20)),
                                    P(R("주민센터 수직 증·개축 복합화", 18, C["blue"], F_B, bold=True, spc=-30), sb=4)])
    rows = [
        ("01", "공간", "단독 문화회관을 지을 부지가 고갈됐다", "노후 청사 위 증축으로", "도보 15분 생활권 거점 확보"),
        ("02", "시간", "18시 이후 불 꺼지는 저층 청사", "평일 22시·주말 개방으로", "퇴근 후 시간대에 집중"),
        ("03", "성과 지표", "반복 관람객이 섞인 연인원 합산", "생애 첫 문화 참여 시민", "비율로 검증"),
    ]
    a.add([hl], "rise", dur=500)
    a.add([panel], "fade", at=250, dur=700)
    a.add([hr], "rise", at=350, dur=500)
    for i, (no, lab, before, after_b, after_r) in enumerate(rows):
        y = 3.05 + i * 1.12
        g = [
            hline(s, ML, y, lx - ML + cw - 0.2, C["rule"], 0.75),
            hline(s, rx, y, MR - rx, C["tint2"], 0.75),
            text(s, ML, y + 0.2, 1.6, 0.7, [P(R(no, 10, C["stone"], F_M, spc=30)),
                                           P(R(lab, 15, C["text"], F_B, bold=True), sb=2)]),
            t1(s, lx, y + 0.3, cw - 0.3, 0.7, before, 13.5, C["sub"], F_R, ls=1.35),
            t1(s, rx - 0.62, y + 0.25, 0.35, 0.45, "→", 18, C["blue"], F_L),
            text(s, rx, y + 0.3, cw, 0.7, [P(R(after_b + " ", 13.5, C["text"], F_R),
                                             R(after_r, 13.5, C["blue"], F_B, bold=True), ls=1.35)]),
        ]
        a.add(g, "rise", at=900 + i * 380, gap=60)
    transition(s)
    apply_anim(s, a)
    notes(s, 4)


# ════════════════════════════════════════════════════════════════════
# 06 진단 · 민주당 문화정책 계보
# ════════════════════════════════════════════════════════════════════
def s06():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 6, "Ⅰ  진단  ·  04 민주당 문화정책의 계보", "민주당 문화정책의 다음 장: 시설에서 시간으로")
    a = Anim()
    cw = (MR - ML) / 4
    items = [
        ("2000", "김대중 정부", "문화예산 1% 시대",
         "정부예산 대비 문화예산 1%대 진입(기획예산처 발표 1.07%). 문화를 국가 기반 투자로 격상."),
        ("2004", "노무현 정부", "국가 문화비전 「창의한국」",
         "시민의 문화 참여와 문화 다양성을 국정 의제로 올린 첫 종합 비전."),
        ("2019", "문재인 정부", "생활SOC 복합화",
         "도서관·생활문화센터 등을 한 건물에 모으면 국고보조율 10%p 한시 상향. 3개년 국비 30조 원."),
        ("2026", "동네문화 UP 제안", "주민센터 수직 복합화",
         "새 땅 대신 기존 청사 위로, 새 시설보다 밤 시간의 운영으로. 성과 없으면 멈추는 책임 구조까지."),
    ]
    panel = rect(s, ML + 3 * cw + 0.05, 1.85, cw - 0.05, 4.05, fill=C["tint"])
    axis = hline(s, ML, 3.2, MR - ML, C["stone"], 0.75)
    a.add([axis], "wipe-left", dur=900, gap=0)
    for i, (yr, gov, head, body) in enumerate(items):
        x = ML + i * cw + (0.3 if i == 3 else 0)
        last = i == 3
        g = [
            t1(s, x, 2.05, cw - 0.4, 0.8, yr, 36, C["blue"] if last else C["navy"], F_L if not last else F_B,
               bold=last, spc=-60),
            rect(s, x, 3.2 - 0.07, 0.14, 0.14, fill=C["blue"] if last else C["navy"], shape=MSO_SHAPE.OVAL),
            t1(s, x, 3.5, cw - 0.4, 0.3, gov, 10.5, C["blue"] if last else C["stone"], F_S, spc=20),
            t1(s, x, 3.85, cw - 0.45, 0.45, head, 16, C["text"], F_B, bold=True, spc=-30),
            t1(s, x, 4.35, cw - 0.5, 1.45, body, 11.5, C["sub"], F_R, ls=1.5),
        ]
        if last:
            a.add([panel], "fade", at=a.t, dur=600, gap=0)
        a.add(g, "rise", at=350 + i * 300, gap=60)
    q = text(s, ML, 6.08, MR - ML, 0.5, [P(
        R("법적 토대  ", 10, C["blue"], F_S, spc=20),
        R("「문화기본법」 제4조 — 모든 국민은 … 신체적 조건 등에 관계없이 … 문화를 향유할 권리(문화권)를 가진다.",
          11.5, C["sub"], F_R))])
    a.add([q], "fade", dur=600)
    transition(s)
    apply_anim(s, a)
    notes(s, 5)


# ════════════════════════════════════════════════════════════════════
# 07 간지 · 해외 벤치마크
# ════════════════════════════════════════════════════════════════════
def s07():
    s = prs.slides.add_slide(BLANK)
    bg(s, C["blue"])
    a = Anim()
    k = t1(s, ML, 2.2, 8, 0.3, "Ⅱ  해법  ·  해외 벤치마크", 11, "CFE0F5", F_S, spc=40, name="!!kicker")
    h = t1(s, ML - 0.03, 2.65, 11, 1.8, "땅 없는 대도시는,\n청사를 위로 열었다", 46, C["paper"], F_B, bold=True,
           spc=-100, ls=1.12, name="!!title")
    trio = tri(s, ML + 0.02, 4.55, seg=0.5, h=0.05, colors=("ink", "sky", "green"))
    cities = [("도쿄", "공공·주거 수직 결합"), ("파리", "공공시설 시간 공유"), ("런던", "도서관 기능 통합")]
    cs = []
    for i, (c, d) in enumerate(cities):
        cs.append(text(s, ML + i * 3.3, 5.25, 3.1, 0.7, [P(R(c, 17, C["paper"], F_B, bold=True)),
                                                        P(R(d, 11, "CFE0F5", F_R), sb=3)]))
    foot = t1(s, ML, 7.0, 9, 0.22, EVENT, 8, "A9C4E6", F_R, spc=10, name="!!foot")
    pg = t1(s, MR - 1.0, 7.0, 1.0, 0.22, f"07 / {TOTAL}", 8, "A9C4E6", F_M, align="r", spc=40, name="!!page")
    a.add([k], "fade", dur=500)
    a.add([h], "rise", dur=800)
    a.add(trio, "wipe-left", dur=350, gap=150)
    a.add(cs, "rise", gap=180)
    transition(s)
    apply_anim(s, a)
    notes(s, 6)


# ════════════════════════════════════════════════════════════════════
# 08 도쿄 도시마구
# ════════════════════════════════════════════════════════════════════
def s08():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 8, "Ⅱ  해법  ·  05 도쿄", "도쿄 도시마구: 청사를 짓는 돈을 땅이 냈다")
    a = Anim()
    img = picture(s, ASSET("toshima.jpg"), ML, 1.85, 5.35, 4.5, name="!!photo")
    cr = t1(s, ML, 6.42, 5.35, 0.22, "도시마구 신청사(2015) · 사진 architizer.com", 8, C["stone"], F_R)
    rx, rw = 6.45, MR - 6.45
    pts = [
        ("01", "공공과 주거를 한 건물에 수직 결합",
         "2015년 신청사를 재개발 초고층 건물 저층부에 입주시키고, 상부는 공동주택으로 구성했다."),
        ("02", "옛 부지 76년 임대로 신청사 재원 마련",
         "옛 청사·공회당 부지를 76년 정기차지로 민간에 빌려주고, 선납 지대를 신청사 정비 재원에 충당했다."),
        ("03", "옛 청사 터는 극장 8개의 문화거점으로",
         "2019~2020년 '하레자 이케부쿠로' 개관. 행정 부지가 도시의 무대가 됐다."),
    ]
    a.add([img], "fade", dur=800)
    a.add([cr], "fade", dur=400, at=300)
    for i, (no, hd, bd) in enumerate(pts):
        y = 1.9 + i * 1.12
        g = [text(s, rx, y, rw, 1.05, [
            P(R(no, 10, C["blue"], F_S, spc=30), R("   " + hd, 15.5, C["text"], F_B, bold=True, spc=-30)),
            P(R(bd, 11.5, C["sub"], F_R), ls=1.45, sb=5)])]
        if i:
            g.insert(0, hline(s, rx, y - 0.14, rw, C["rule"], 0.75))
        a.add(g, "rise", at=400 + i * 280, gap=50)
    box = rect(s, rx, 5.35, rw, 1.0, fill=C["ink"])
    lesson = text(s, rx + 0.3, 5.35, rw - 0.6, 1.0, [
        P(R("서울 적용", 9.5, C["sky"], F_S, spc=30)),
        P(R("청사 부지에 남은 가치를, 세금이 아니라 '공간'으로 바꾼다", 15, C["paper"], F_S, spc=-30), sb=4)],
        anchor="m")
    a.add([box, lesson], "rise", gap=120)
    transition(s)
    apply_anim(s, a)
    notes(s, 7)


# ════════════════════════════════════════════════════════════════════
# 09 파리 · 런던
# ════════════════════════════════════════════════════════════════════
def s09():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 9, "Ⅱ  해법  ·  06 파리 · 런던", "파리는 시간을 나눴고, 런던은 기능을 합쳤다")
    a = Anim()
    img = picture(s, ASSET("library.jpg"), 7.55, 1.85, MR - 7.55, 4.5, name="!!photo")
    cr = t1(s, 7.55, 6.42, MR - 7.55, 0.22, "참고 이미지 · 복합 도서관 공간 (gensler.com)", 8, C["stone"], F_R)
    lw = 6.4
    blocks = [
        ("파리", "시간을 나눈다",
         "'15분 도시' 정책의 하나로 2021년부터 학교 운동장을 토요일에 주민에게 개방. "
         "2017년 이후 운동장 200여 곳을 녹지형 '오아시스 운동장'으로 바꿨다."),
        ("런던 타워햄리츠", "기능을 합친다",
         "2002년 첫 '아이디어 스토어' 개관. 도서관 이용 감소에 대한 해법으로 "
         "도서관·평생학습·주민 정보서비스를 한 건물에 통합했다."),
    ]
    a.add([img], "fade", dur=800)
    a.add([cr], "fade", at=300, dur=400)
    for i, (city, tag, body) in enumerate(blocks):
        y = 1.95 + i * 1.62
        g = [text(s, ML, y, lw, 1.5, [
            P(R(city, 19, C["text"], F_B, bold=True, spc=-30), R("   " + tag, 11, C["blue"], F_S, spc=10)),
            P(R(body, 12, C["sub"], F_R), ls=1.5, sb=6)])]
        if i:
            g.insert(0, hline(s, ML, y - 0.16, lw, C["rule"], 0.75))
        a.add(g, "rise", at=350 + i * 300, gap=60)
    sy = 5.2
    lab = t1(s, ML, sy, 1.2, 0.3, "서울형", 10.5, C["blue"], F_S, spc=30)
    st1 = rect(s, ML, sy + 0.38, 3.0, 0.78, fill=C["tint"])
    st1t = text(s, ML + 0.2, sy + 0.38, 2.7, 0.78, [P(R("1단계 · 즉시", 9.5, C["blue"], F_S, spc=20)),
                                                    P(R("청사 유휴시간 개방", 13, C["text"], F_B, bold=True), sb=2)],
                anchor="m")
    arr = t1(s, ML + 3.08, sy + 0.5, 0.35, 0.5, "→", 17, C["blue"], F_L)
    st2 = rect(s, ML + 3.45, sy + 0.38, 2.95, 0.78, fill=C["blue"])
    st2t = text(s, ML + 3.65, sy + 0.38, 2.7, 0.78, [P(R("2단계 · 중기", 9.5, "CFE0F5", F_S, spc=20)),
                                                     P(R("수직 증축 복합화", 13, C["paper"], F_B, bold=True), sb=2)],
                anchor="m")
    a.add([lab], "fade", dur=400)
    a.add([st1, st1t], "rise", gap=40)
    a.add([arr], "fade", dur=300)
    a.add([st2, st2t], "rise", gap=40)
    transition(s)
    apply_anim(s, a)
    notes(s, 8)


# ════════════════════════════════════════════════════════════════════
# 10 층별 설계 (표지 건물 → 모핑 확대)
# ════════════════════════════════════════════════════════════════════
def s10():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 10, "Ⅱ  해법  ·  07 공간 설계", "한 건물, 세 개의 시간: 층별 기능과 무장애 설계")
    a = Anim()
    bx, bw, gnd, fh = 0.95, 4.9, 6.45, 0.9
    floors, roof, grd, _ = building(s, bx, gnd, bw, fh, "plan")
    # 층 경계선
    for i in range(1, 4):
        hline(s, bx, gnd - i * fh, bw, C["paper"], 1.25)
    lbls = []
    for i in range(5):
        y = gnd - (i + 1) * fh
        lbls.append(t1(s, bx + 0.18, y + 0.1, 0.5, 0.25, f"{i + 1}F", 9, C["paper"] if i >= 3 else C["navy"], F_S,
                       spc=30))
    inn = [
        t1(s, bx + 0.85, gnd - 5 * fh, bw - 1.0, 2 * fh, "80석 블랙박스 소공연장\n복층 · 증축부", 15, C["paper"], F_S,
           anchor="m", ls=1.35),
        t1(s, bx + 0.85, gnd - 3 * fh, bw - 1.0, fh, "열린 북라운지 · 22시까지", 13, C["navy"], F_S, anchor="m"),
        t1(s, bx + 0.85, gnd - 2 * fh, bw - 1.0, fh, "퇴근 후 창작실 · 돌봄 문화교실", 13, C["navy"], F_S, anchor="m"),
        t1(s, bx + 0.85, gnd - fh, bw - 1.0, fh, "무장애 민원·소통 홀", 13, C["navy"], F_S, anchor="m"),
    ]
    zones = [
        ("blue", "4–5층 · 증축부", "80석 블랙박스 소공연장",
         "이중 방음벽으로 아래층 업무와 소음 분리\n야간 전용 엘리베이터로 청사 보안 동선 분리\n지역 예술인 공정 출연료 기준 적용", 5, 3),
        ("sky", "2–3층 · 리모델링부", "22시까지 여는 열린 북라운지",
         "무인 야간 보안 게이트\n퇴근 후 창작실 · 돌봄과 함께하는 문화교실", 3, 1),
        ("green", "1층 · 유니버설 디자인", "무장애 민원·소통 홀",
         "단차 0mm 경사로 · 실시간 수어·자막 · 전화 예약 전담 창구", 1, 0),
    ]
    rx = 6.75
    zs = []
    for color, lab, head, body, top_f, bot_f in zones:
        y0, y1 = gnd - top_f * fh, gnd - bot_f * fh
        bar = rect(s, rx - 0.35, y0 + 0.08, 0.05, y1 - y0 - 0.16, fill=C[color])
        tb = text(s, rx, y0 + 0.08, MR - rx, y1 - y0 - 0.1, [
            P(R(lab, 10, C[color] if color != "sky" else "1F7FBF", F_S, spc=20)),
            P(R(head, 16, C["text"], F_B, bold=True, spc=-30), sb=3)] +
            [P(R(line, 11, C["sub"], F_R), sb=4 if j == 0 else 1, ls=1.3) for j, line in enumerate(body.split("\n"))])
        zs.append((bar, tb))
    a.add([grd], "wipe-left", at=100, dur=500)
    a.add(floors, "wipe-up", at=250, dur=420, gap=170)
    a.add([roof], "fade", dur=300)
    a.add(lbls, "fade", at=1100, dur=400, gap=40)
    a.add(inn, "fade", dur=500, gap=120)
    for k, (bar, tb) in enumerate(reversed(zs)):
        a.add([bar], "wipe-up", at=1300 + k * 350, dur=450)
        a.add([tb], "rise", at=1380 + k * 350)
    transition(s, "morph", 1200)
    apply_anim(s, a)
    notes(s, 9)


# ════════════════════════════════════════════════════════════════════
# 11 하루 운영
# ════════════════════════════════════════════════════════════════════
def s11():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 11, "Ⅱ  해법  ·  08 운영 설계", "낮에는 주민센터, 밤에는 동네 극장")
    a = Anim()
    img = picture(s, ASSET("mirikaroden.jpg"), 8.9, 1.85, MR - 8.9, 4.5, name="!!photo")
    cr = t1(s, 8.9, 6.42, MR - 8.9, 0.22, "참고 이미지 · 복합문화시설 (learnarchitecture.net)", 8, C["stone"], F_R)
    x0, x1 = 1.55, 8.35
    hrs = (9, 24)
    u = (x1 - x0) / (hrs[1] - hrs[0])
    X = lambda h: x0 + (h - hrs[0]) * u  # noqa: E731
    ticks = []
    for h in (9, 12, 15, 18, 22, 24):
        ticks.append(t1(s, X(h) - 0.3, 1.95, 0.6, 0.25, f"{h:02d}", 9, C["stone"], F_M, align="c", spc=20))
        ticks.append(vline(s, X(h), 2.25, 2.0, C["rule"], 0.5))
    rows = [
        ("평일", 2.4, [(9, 18, "주민센터 · 민원·행정", C["sand"], C["text"]),
                      (18, 22, "동네 극장 · 북라운지", C["blue"], C["paper"]),
                      (22, 24, "무인 보안", C["ink"], C["mute"])]),
        ("주말", 3.35, [(10, 22, "문화 개방 · 공연 · 교실 · 북라운지", C["sky"], C["paper"]),
                       (22, 24, "무인 보안", C["ink"], C["mute"])]),
    ]
    a.add([img], "fade", dur=800)
    a.add([cr], "fade", at=300, dur=400)
    a.add(ticks, "fade", at=200, dur=500, gap=0)
    for lab, y, segs in rows:
        rl = t1(s, ML, y, 0.8, 0.62, lab, 13, C["text"], F_B, bold=True, anchor="m")
        a.add([rl], "fade", dur=400)
        for h0, h1, t, f, fc in segs:
            r = rect(s, X(h0), y, X(h1) - X(h0) - 0.03, 0.62, fill=f)
            tt = t1(s, X(h0) + 0.12, y, X(h1) - X(h0) - 0.2, 0.62, t, 10.5 if h1 - h0 > 3 else 8.5, fc, F_S,
                    anchor="m")
            a.add([r], "wipe-left", dur=500, gap=0)
            a.add([tt], "fade", dur=300)
    stats = [("15분", "도보 생활권 반경"), ("22시", "북라운지·공연 마감"), ("288회", "2027 하반기 · 24개 청사, 청사당 12회")]
    sw = (x1 - ML) / 3
    hl = hline(s, ML, 4.55, x1 - ML, C["rule"], 0.75)
    a.add([hl], "wipe-left", dur=600)
    for i, (n, d) in enumerate(stats):
        g = text(s, ML + i * sw, 4.8, sw - 0.2, 1.5, [P(R(n, 38, C["blue"], F_L, spc=-80)),
                                                      P(R(d, 11, C["sub"], F_R), sb=2, ls=1.35)])
        a.add([g], "rise", gap=160)
    transition(s)
    apply_anim(s, a)
    notes(s, 10)


# ════════════════════════════════════════════════════════════════════
# 12 국회 3대 과제
# ════════════════════════════════════════════════════════════════════
def s12():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 12, "Ⅲ  실행  ·  09 국회 3대 과제", "국회가 바로 움직일 수 있는 세 개의 레버")
    a = Anim()
    cw = (MR - ML) / 3
    cols = [
        ("01", "입법", "국토교통위원회 · 행정안전위원회",
         ["「국토계획법」 — 노후 공공청사를 생활문화시설과 복합화하면 용적률 최대 1.2배 특례",
          "「공유재산법」 — 문화 복합화 위탁개발·장기 대부 근거 명확화",
          "선례: 「도심 복합개발법」 법적상한 완화 구조"],
         "개정안 대표·공동발의"),
        ("02", "예산", "문화체육관광위원회 · 예산결산특별위원회",
         ["노후청사 문화복합화 기금 신설, 국비 50% 매칭",
          "선례: 생활SOC 복합화 국고보조율 10%p 한시 상향(2020~2022)",
          "무장애 예산 8,000만 원 의무 편성을 지원 조건으로"],
         "2028년도 예산안 심사 시 시범사업비 반영"),
        ("03", "시범", "지역구 의원실",
         ["지역구 30년 이상 노후 주민센터 1곳을 '1호 선도사업'으로 지정",
          "공사 전 야간·주말 개방부터 먼저 실증",
          "구청·주민자치회와 공동 수요조사"],
         "2027년 상반기 시범구 신청"),
    ]
    for i, (no, lever, cmte, bullets, act) in enumerate(cols):
        x = ML + i * cw + (0 if i == 0 else 0.3)
        w = cw - (0.35 if i == 0 else 0.6)
        g = []
        if i:
            g.append(vline(s, ML + i * cw, 1.95, 4.55, C["rule"], 0.75))
        g += [
            text(s, x, 1.95, w, 0.85, [P(R(no, 30, C["blue"], F_L, spc=-40), R("  " + lever, 22, C["text"], F_B,
                                                                                bold=True, spc=-40))]),
            t1(s, x, 2.75, w, 0.3, cmte, 10, C["stone"], F_S, spc=10),
            hline(s, x, 3.15, w, C["rule"], 0.75),
            text(s, x, 3.3, w, 2.2, [P(R("·\t", 11.5, C["blue"], F_B, bold=True), R(b, 11.5, C["text"], F_R),
                                       ls=1.4, sb=0 if j == 0 else 7, hang=0.17) for j, b in enumerate(bullets)]),
            rect(s, x, 5.65, w, 0.78, fill=C["tint"] if i < 2 else C["blue"]),
            text(s, x + 0.2, 5.65, w - 0.3, 0.78, [
                P(R("의원실 액션", 9, C["blue"] if i < 2 else "CFE0F5", F_S, spc=30)),
                P(R(act, 12.5, C["navy"] if i < 2 else C["paper"], F_B, bold=True, spc=-20), sb=2)], anchor="m"),
        ]
        a.add(g, "rise", at=250 + i * 420, gap=70)
    transition(s)
    apply_anim(s, a)
    notes(s, 11)


# ════════════════════════════════════════════════════════════════════
# 13 로드맵 (스테이지 게이트)
# ════════════════════════════════════════════════════════════════════
def s13():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 13, "Ⅲ  실행  ·  10 로드맵", "즉시 열고, 검증하고, 그다음에 올린다")
    a = Anim()
    x0 = 3.0
    cw = (MR - x0) / 4
    heads = ["2027 상반기", "2027 하반기", "2028", "2029"]
    hs = [t1(s, x0 + i * cw + 0.12, 1.95, cw - 0.2, 0.3, h, 12, C["navy"], F_S, spc=10) for i, h in enumerate(heads)]
    hl = hline(s, ML, 2.38, MR - ML, C["navy"], 1.0)
    grid = [vline(s, x0 + i * cw, 2.38, 2.95, C["rule"], 0.5) for i in range(4)]
    a.add(hs + [hl], "fade", dur=500, gap=40)
    a.add(grid, "fade", dur=400, gap=0)
    rows = [
        ("입법 · 선정", "제도 기반", 0, 1, "법 개정 · 시범구 4곳 선정", C["navy"], C["paper"]),
        ("트랙 A", "시간 개방 · 즉시", 1, 4, "24개 청사 야간·주말 288회 개방  →  통과 생활권 상시 운영", C["sky"], C["paper"]),
        ("트랙 B", "수직 증축 · 중기", 2, 4, "용적률 상향 복합문화센터 착공·건립", C["blue"], C["paper"]),
    ]
    for i, (lab, sub, c0, c1, t, f, fc) in enumerate(rows):
        y = 2.62 + i * 0.92
        rl = text(s, ML, y, 2.2, 0.62, [P(R(lab, 13.5, C["text"], F_B, bold=True)),
                                        P(R(sub, 9.5, C["stone"], F_R), sb=1)], anchor="m")
        bar = rect(s, x0 + c0 * cw + 0.08, y, (c1 - c0) * cw - 0.16, 0.62, fill=f)
        bt = t1(s, x0 + c0 * cw + 0.28, y, (c1 - c0) * cw - 0.5, 0.62, t, 11.5, fc, F_S, anchor="m")
        a.add([rl], "fade", dur=400)
        a.add([bar], "wipe-left", dur=700, gap=0)
        a.add([bt], "fade", dur=400)
    gates = [
        (x0 + 2 * cw, "게이트 1 · 2027. 12 외부평가", "생애 첫 참여 40% 미달 생활권은 즉시 중단", "r"),
        (MR, "게이트 2 · 2029 종합평가", "통과 시 전국 확산, 미달 시 일몰", "r"),
    ]
    for gx, gh, gb, al in gates:
        d = dashed_v(s, gx, 2.45, 3.05, C["blue"], 1.25)
        dm = rect(s, gx - 0.1, 5.42, 0.2, 0.2, fill=C["blue"], shape=MSO_SHAPE.DIAMOND)
        gt = text(s, gx - 4.2 - (0.2 if gx == MR else 0.2), 5.75, 4.2, 0.7, [
            P(R(gh, 12, C["blue"], F_B, bold=True), align="r"),
            P(R(gb, 11, C["sub"], F_R), align="r", sb=2)])
        a.add([d, dm], "fade", dur=500, gap=60)
        a.add([gt], "rise")
    transition(s)
    apply_anim(s, a)
    notes(s, 12)


# ════════════════════════════════════════════════════════════════════
# 14 재정과 일몰
# ════════════════════════════════════════════════════════════════════
def s14():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 14, "Ⅲ  실행  ·  11 재정과 일몰", "새 돈보다 있는 돈부터, 성과가 없으면 멈춘다")
    a = Anim()
    cx = [ML, 3.25, 6.6, 9.75]
    cw = [2.5, 3.2, 3.0, MR - 9.75]
    heads = ["추진 단계", "재원 조달", "투입 규모", "핵심 검증 지표"]
    hs = [t1(s, cx[i], 1.95, cw[i], 0.3, h, 10, C["stone"], F_S, spc=30) for i, h in enumerate(heads)]
    hl = hline(s, ML, 2.32, MR - ML, C["navy"], 1.25)
    a.add(hs + [hl], "fade", dur=500, gap=30)
    rows = [
        ("1단계", "운영 실증", [("기존 광역 예산(15-7) 재배치", 13, C["text"], F_S), ("신규 예산 없음", 10, C["stone"], F_R)],
         [("5억 5,860만 원", 16, C["navy"], F_B), ("연 288회 · 회당 약 194만 원", 10, C["stone"], F_R)],
         "생애 첫 참여자 40% 이상"),
        ("2단계", "청사 증·개축", [("노후청사 복합화 기금", 13, C["text"], F_S), ("국비 50% 매칭", 10, C["stone"], F_R)],
         [("4개 시범구", 16, C["navy"], F_B), ("노후 주민센터 선도사업", 10, C["stone"], F_R)],
         "용적률 250~300% 복합화"),
        ("3단계", "무장애 보장", [("접근성 보완 예산 우선 편성", 13, C["text"], F_S), ("시범예산 안에서 의무 배정", 10, C["stone"], F_R)],
         [("8,000만 원", 16, C["navy"], F_B), ("시범예산 내 의무 비율", 10, C["stone"], F_R)],
         "장애인 참여율 2.4% → 15%"),
    ]
    for i, (st, nm, fund, size, kpi) in enumerate(rows):
        y = 2.45 + i * 0.98
        g = []
        if i:
            g.append(hline(s, ML, y - 0.06, MR - ML, C["rule"], 0.75))
        g += [
            text(s, cx[0], y + 0.14, cw[0], 0.8, [P(R(st + "  ", 10.5, C["blue"], F_S, spc=20),
                                                  R(nm, 15, C["text"], F_B, bold=True, spc=-20))]),
            text(s, cx[1], y + 0.14, cw[1], 0.8, [P(R(t, sz, c, f, bold=(f == F_B)), sb=0 if k == 0 else 3)
                                                 for k, (t, sz, c, f) in enumerate(fund)]),
            text(s, cx[2], y + 0.12, cw[2], 0.8, [P(R(t, sz, c, f, bold=(f == F_B), spc=-20 if k == 0 else None),
                                                   sb=0 if k == 0 else 3) for k, (t, sz, c, f) in enumerate(size)]),
            t1(s, cx[3], y + 0.12, cw[3], 0.8, kpi, 15, C["blue"], F_B, bold=True, spc=-20),
        ]
        a.add(g, "rise", at=500 + i * 300, gap=60)
    box = rect(s, ML, 5.5, MR - ML, 0.95, fill=C["ink"])
    bt = text(s, ML + 0.35, 5.5, MR - ML - 0.7, 0.95, [P(
        R("일몰 조항    ", 10.5, C["sky"], F_S, spc=30),
        R("2027년 12월 외부 종합평가에서 핵심 지표에 미달한 생활권은 추가 확대 없이 즉시 사업을 중단한다.",
          14.5, C["paper"], F_S, spc=-20))], anchor="m")
    a.add([box, bt], "rise", gap=120)
    transition(s)
    apply_anim(s, a)
    notes(s, 13)


# ════════════════════════════════════════════════════════════════════
# 15 의원실 체크리스트
# ════════════════════════════════════════════════════════════════════
def s15():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 15, "Ⅲ  실행  ·  12 의원실 체크리스트", "우리 지역구 1호 후보지를 찾는 다섯 가지 질문")
    a = Anim()
    cx = [ML, 1.35, 6.15, 9.75, MR - 0.32]
    heads = [("", 0), ("질문", 1), ("판단 기준", 2), ("확인 자료", 3)]
    hs = [t1(s, cx[k], 1.95, 3, 0.3, h, 10, C["stone"], F_S, spc=30) for h, k in heads if h]
    hl = hline(s, ML, 2.3, MR - ML, C["navy"], 1.25)
    a.add(hs + [hl], "fade", dur=500, gap=30)
    rows = [
        ("준공 30년이 지났는가", "1996년 이전 준공 (2026년 기준)", "건축물대장"),
        ("남은 용적률이 충분한가", "조례 상한 대비 잔여 100%p 이상", "건축물대장 · 도시계획 열람"),
        ("증축을 견딜 구조인가", "구조안전진단 '수직증축 가능' 판정", "정밀안전진단 보고서"),
        ("걸어서 15분 안에 문화시설이 없는가", "도보 15분 내 공연장·공공도서관 부재", "생활SOC 현황 지도"),
        ("밤에 올 주민이 있는가", "평일 19~22시 이용 의향 수요 확인", "주민자치회 설문"),
    ]
    for i, (q, crit, src) in enumerate(rows):
        y = 2.42 + i * 0.78
        g = []
        if i:
            g.append(hline(s, ML, y - 0.04, MR - ML, C["rule"], 0.75))
        g += [
            t1(s, cx[0], y, 0.6, 0.7, f"{i + 1}", 22, C["blue"], F_L, anchor="m"),
            t1(s, cx[1], y, 4.6, 0.7, q, 15, C["text"], F_B, bold=True, spc=-30, anchor="m"),
            t1(s, cx[2], y, 3.5, 0.7, crit, 12, C["sub"], F_R, anchor="m"),
            t1(s, cx[3], y, 2.4, 0.7, src, 11, C["stone"], F_R, anchor="m"),
            rect(s, cx[4], y + 0.21, 0.28, 0.28, line=C["blue"], lw=1.25),
        ]
        a.add(g, "rise", at=400 + i * 220, gap=40)
    end = text(s, ML, 6.42, MR - ML, 0.35, [P(R("다섯 개 모두 ‘예’인 곳이 ", 13, C["text"], F_M),
                                               R("1호 선도사업 후보지", 13, C["blue"], F_B, bold=True),
                                               R("입니다.", 13, C["text"], F_M))])
    a.add([end], "rise", at=a.t + 200)
    transition(s)
    apply_anim(s, a)
    notes(s, 14)


# ════════════════════════════════════════════════════════════════════
# 16 맺음 (건물 전체 점등)
# ════════════════════════════════════════════════════════════════════
def s16():
    s = prs.slides.add_slide(BLANK)
    bg(s, C["ink"])
    a = Anim()
    k = t1(s, ML, 0.5, 8.5, 0.3, "더불어민주당 생활권 문화기본권 프로젝트 · 동네문화 UP", 10, C["mute"], F_M, spc=20,
           name="!!kicker")
    head = t1(s, ML - 0.03, 1.95, 7.6, 2.0, "층을 올리면,\n동네가 켜집니다", 50, C["paper"], F_B, bold=True,
              spc=-120, ls=1.12, name="!!title")
    trio = tri(s, ML + 0.02, 4.15, seg=0.5, h=0.05)
    pledge = text(s, ML, 4.5, 7.3, 1.3, [
        P(R("동주민센터를 한 층 더 올려, 시민의 문화기본권을 실현하겠습니다.", 17, "E6EBF2", F_M, spc=-30), ls=1.35),
        P(R("국회 입법과 지역구 시범사업으로 증명하는 유능한 민주당의 생활정치", 12, C["mute"], F_R), sb=8)],
        name="!!headline")
    thanks = text(s, ML, 6.35, 7.5, 0.5, [
        P(R("감사합니다", 12, C["paper"], F_S, spc=10), R(f"   발표 {SPEAKER}", 10, C["mute"], F_R, spc=20))],
        name="!!foot")
    date = t1(s, MR - 2.2, 6.55, 2.2, 0.3, DATE, 10.5, C["mute"], F_M, align="r", spc=40, name="!!page")
    floors, roof, grd, wins = building(s, 8.75, 6.15, 3.25, 0.6, "closing")
    a.add([k], "fade", dur=500)
    a.add([head], "rise", at=300, dur=800)
    a.add(trio, "wipe-left", dur=350, gap=150)
    a.add([pledge], "rise", dur=700)
    # 아래층부터 차례로 불이 켜진다
    per = [w for w in wins]
    a.add(per[:4] + [per[-1]], "fade", at=1700, dur=500, gap=0)
    a.add(per[4:10], "fade", at=2000, dur=500, gap=0)
    a.add(per[10:16], "fade", at=2300, dur=500, gap=0)
    a.add(per[16:28], "fade", at=2600, dur=500, gap=0)
    a.add([thanks, date], "fade", at=2900, dur=700, gap=100)
    transition(s, "morph", 1200)
    apply_anim(s, a)
    notes(s, 15)


# ════════════════════════════════════════════════════════════════════
# 17 부록 · 출처
# ════════════════════════════════════════════════════════════════════
def s17():
    s = prs.slides.add_slide(BLANK)
    bg(s, C["ivory"])
    t1(s, ML, 0.5, 8.5, 0.3, "부록", 10.5, C["blue"], F_S, spc=30, name="!!kicker")
    t1(s, ML, 0.8, 10.6, 0.62, "출처와 근거", 26, C["text"], F_B, bold=True, spc=-60, name="!!title")
    hline(s, ML, 1.55, MR - ML, C["rule"], 0.75, name="!!titlerule")
    left = [
        ("통계", [
            "국토연구원·건설산업연구원, 노후 공공건축물 복합개발 실태 분석 — 평균 용적률 124.5% (원 발표자료 인용)",
            "건축공간연구원, auri brief (2025. 9.) — 노후 공공청사 저밀 개발·복합개발 진척 진단",
            "서울문화재단, 「2024 서울시민 문화향유 실태조사」 (2025. 6.) — 참여 의향·실제 참여, 장애인 관람 무경험 64.5%",
            "서울특별시 도시계획 조례 — 용도지역별 용적률 (제3종일반주거지역 250%)"]),
        ("정책·법령", [
            "기획예산처 발표 (1999. 9.) — 2000년도 문화예산 9,315억 원, 일반회계 대비 1.07%",
            "문화관광부, 국가 문화비전 「창의한국」 (2004)",
            "관계부처 합동, 생활SOC 3개년 계획 (2019. 4. 15.) — 국비 30조 원, 복합화 국고보조율 10%p 한시 상향",
            "「문화기본법」 제4조 · 「도심 복합개발 지원에 관한 법률」"]),
    ]
    right = [
        ("해외 사례", [
            "豊島区 신청사 정비·옛 청사 부지 활용 자료 — 76년 정기차지, 신청사 2015. 5. 이전",
            "Hareza Ikebukuro — 2019. 11. 부분 개관, 2020. 7. 전면 개관, 극장 8개",
            "Ville de Paris, Cours Oasis — 학교 운동장 토요일 개방(2021~), 203곳(2025. 1.)",
            "Idea Store, Tower Hamlets — 첫 지점 Bow, 2002. 5."]),
        ("이미지", [
            "도시마구 신청사 — architizer.com",
            "복합 도서관 공간 — gensler.com",
            "복합문화시설 — learnarchitecture.net"]),
    ]
    for col, x in ((left, ML), (right, 6.9)):
        paras = []
        for gi, (h, items) in enumerate(col):
            paras.append(P(R(h, 10, C["blue"], F_S, spc=30), sb=0 if gi == 0 else 14))
            for it in items:
                paras.append(P(R(it, 10, C["sub"], F_R), ls=1.35, sb=5))
        text(s, x, 1.95, 5.75, 4.9, paras)
    t1(s, ML, 7.0, 9, 0.22, EVENT, 8, C["stone"], F_R, spc=10, name="!!foot")
    t1(s, MR - 1.0, 7.0, 1.0, 0.22, "부록", 8, C["stone"], F_M, align="r", spc=40, name="!!page")
    transition(s, "fade", 700)
    notes(s, 16)


def main():
    for fn in (s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17):
        fn()

    # 문서 속성
    cp = prs.core_properties
    cp.title = "동네문화 UP — 노후 동주민센터 수직 증축과 생활권 복합문화센터 확충"
    cp.author = SPEAKER
    cp.subject = EVENT
    prs.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
