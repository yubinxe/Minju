# -*- coding: utf-8 -*-
"""민주 스카이 레이아웃 키트 — 슬라이드를 '데이터'로 쓰면 덱이 나온다.

새 덱은 코드 대신 specs/<이름>.py 하나만 쓴다. 레이아웃 목록과 필드는 LAYOUTS 아래 각 함수 docstring 참고.
python3 presentation/src/make.py specs/<이름>.py            # 덱(당·중립) + 브리핑 + PDF
"""
import os
import sys

from pptx import Presentation
from pptx.util import Inches

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from build_deck import Anim, P, R, apply_anim, picture, rect, t1, text, transition  # noqa: E402
from build_style_frames import (FE, FM, FR, FS, FX, H, K, ML, MR, W, arrow, bg_grad, bg_solid,  # noqa: E402
                                circle, flag, person, sticker, text_width)


class Deck:
    def __init__(self, meta, party=True):
        self.m, self.party = meta, party
        self.foot = meta["event_party"] if party else meta["event_neutral"]
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(W), Inches(H)
        self.blank = self.prs.slide_layouts[6]
        self.no = 0

    def new(self):
        self.no += 1
        return self.prs.slides.add_slide(self.blank)

    # ── 공통 요소 ──
    def mark(self, s, dark=False):
        if self.party:
            flag(s, MR - 0.48, 0.5)
            t1(s, MR - 2.4, 0.62, 2.4, 0.3, "더불어민주당", 11, K["white"] if dark else K["cobalt"], FX, align="r",
               spc=-20, name="!!party")
        else:
            t1(s, MR - 3.2, 0.62, 3.2, 0.3, self.m.get("mark_neutral", "정책 발제"), 10.5,
               "D9ECFF" if dark else K["mute"], FE, align="r", name="!!party")

    def footer(self, s, dark=False):
        meta = "D9ECFF" if dark else K["mute"]
        t1(s, ML, 7.0, 1, 0.25, f"{self.no}", 9, meta, FM, name="!!pageno")
        text(s, MR - 5, 6.98, 5, 0.3, [P(R(self.foot + "   ", 9, meta, FM),
                                        R(self.m["speaker"], 12, K["white"] if dark else K["cobalt"], FX, spc=-20),
                                        align="r")], name="!!sign")

    def chrome(self, s, kicker, title):
        bg_solid(s, K["white"])
        t1(s, ML, 0.52, 8, 0.3, kicker, 11, K["cobalt"], FE, spc=10, name="!!kicker")
        t1(s, ML, 0.86, 11.2, 0.7, title, fit(title, 28, FE, -60, 10.4), K["ink"], FE, spc=-60, name="!!title")
        self.mark(s)
        self.footer(s)

    def notes(self, s, d):
        sc = d.get("script")
        if not sc:
            return
        title, sec, body, cue, short = sc
        if self.party and d.get("party_line"):
            body = body + " " + d["party_line"]
        s.notes_slide.notes_text_frame.text = f"[{title} · 목표 {sec}초]\n\n{body}\n\n— 동작: {cue}\n— 7분 축약: {short}"

    def add(self, d):
        s = self.new()
        a = Anim()
        LAYOUTS[d["layout"]](self, s, a, d)
        transition(s, d.get("transition", "morph"), d.get("dur", 1000))
        if a.items:
            apply_anim(s, a)
        self.notes(s, d)
        return s

    def save(self, path, title):
        self.prs.core_properties.title = title
        self.prs.core_properties.author = self.m["speaker"]
        self.prs.save(path)
        return path


def fit(txt, size, face, spc, maxw):
    while size > 18 and text_width(txt, size, face, spc) > maxw:
        size -= 1
    return size


def src_line(s, txt, y=6.62, x=ML, w=None):
    return t1(s, x, y, w or (MR - x), 0.25, txt, 8.5, K["mute"], FR)


def hl(s, a, txt, y=5.85, x=ML, size=14):
    g = sticker(s, x, y, txt, size, "yellow", "ink", FE)
    a.add(g, "wipe-left", dur=500, gap=0)


def tail(s, a, d, y_hl=5.85, y_src=6.62):
    if d.get("sticker"):
        hl(s, a, d["sticker"], y=y_hl)
    if d.get("source"):
        a.add([src_line(s, d["source"], y=y_src)], "fade")


# ════════════════════════════════════════════════════════════════════
# 레이아웃
# ════════════════════════════════════════════════════════════════════
def L_cover(dk, s, a, d):
    """표지. kicker_party/kicker_neutral, tag, title=[(글자, 색토큰)], headline, desc, visual('people9'|'building'), caption=[줄1, 줄2]"""
    bg_grad(s, K["cobalt"], K["sky"], 330)
    kick = d["kicker_party"] if dk.party else d["kicker_neutral"]
    top = [t1(s, ML + (0.8 if dk.party else 0), 0.5, 9, 0.3, kick, 10.5, "E3F1FF", FM, name="!!kicker")]
    if dk.party:
        top += flag(s, ML, 0.62, seg=0.2, h=0.06)
    tag = sticker(s, ML, 1.85, d["tag"], 13, "white", "cobalt", FE)
    size = d.get("title_size", 112)
    title = text(s, ML - 0.08, 2.2, 8.0, 1.9, [P(*[R(t, size, K[c], FX, spc=-300) for t, c in d["title"]])],
                 name="!!title")
    head = sticker(s, ML, 2.2 + size / 72 * 1.12 + 0.2, d["headline"], 25, "yellow", "ink", FE, padx=0.2, pady=0.09,
                   name="!!headline")
    desc = t1(s, ML, 2.2 + size / 72 * 1.12 + 1.1, 7.6, 0.4, d["desc"], 14, "E3F1FF", FS, spc=-20)
    m = dk.m
    who = text(s, ML, 6.3, 7, 0.6, [P(R(d.get("who_label", "발제") + "  ", 11, "CFE6FF", FM),
                                     R(m["speaker"], 18, K["white"], FX, spc=-30)),
                                   P(R(m["role"], 10, "CFE6FF", FR), sb=3)], name="!!sign")
    dt = t1(s, MR - 2.5, 6.62, 2.5, 0.3, m["date"], 12, K["white"], FE, align="r", spc=20, name="!!pageno")
    vis = []
    if d.get("visual") == "people9":
        hi = d.get("highlight", 1)
        for k in range(9):
            r, c = divmod(k, 3)
            vis += person(s, 9.05 + c * 1.05, 2.0 + r * 1.25, True, "yellow" if k >= 9 - hi else "white", scale=1.75)
    if d.get("caption"):
        vis.append(text(s, 9.0, 5.85, 3.7, 0.6, [P(R(d["caption"][0], 10.5, "E3F1FF", FS)),
                                                 P(R(d["caption"][1], 10.5, K["white"], FX), sb=2)]))
    a.add(top, "fade", dur=600, gap=0)
    a.add(vis, "fade", at=300, dur=300, gap=30)
    a.add(tag, "rise", at=400, gap=40)
    a.add([title], "rise", at=550, dur=800)
    a.add(head, "wipe-left", at=1200, dur=600, gap=0)
    a.add([desc], "rise", at=1500)
    a.add([who, dt], "fade", at=1800, dur=600)
    d.setdefault("transition", "fade")
    d.setdefault("dur", 800)


def L_summary(dk, s, a, d):
    """요약 N칸(2~4). cols=[(번호, 라벨, 굵은 제목, 본문)], band=(라벨, 문장)"""
    dk.chrome(s, d["kicker"], d["title"])
    n = len(d["cols"])
    gap = 0.42
    cw = (MR - ML - gap * (n - 1)) / n
    for i, (no, lab, head, body) in enumerate(d["cols"]):
        x = ML + i * (cw + gap)
        g = [rect(s, x, 1.95, cw, 0.03, fill=K["cobalt"]),
             t1(s, x - 0.04, 2.05, 1.4, 1.3, no, 72, K["cobalt"], FX, spc=-200)]
        g += sticker(s, x + 1.05, 2.42, lab, 14, "pale", "cobalt", FX)
        g.append(t1(s, x, 3.5, cw, 1.0, head, 21 if n < 4 else 18, K["ink"], FX, spc=-60, ls=1.12))
        g.append(t1(s, x, 4.62, cw - 0.1, 1.3, body, 12 if n < 4 else 11, K["sub"], FR, ls=1.45, spc=-20))
        a.add(g, "rise", at=200 + i * 350, gap=60)
    if d.get("band"):
        band = rect(s, ML, 6.05, MR - ML, 0.52, fill=K["pale"])
        bt = text(s, ML + 0.25, 6.05, MR - ML - 0.5, 0.52, [P(R(d["band"][0] + "   ", 11, K["cobalt"], FX),
                                                             R(d["band"][1], 12.5, K["ink"], FE, spc=-20))],
                  anchor="m")
        a.add([band, bt], "fade", dur=500, gap=0)


def L_timeline(dk, s, a, d):
    """연표. points=[(날짜, 내용, 'cobalt'|'coral')], span=점 배치 폭(마커 자리를 남길 때), marker=(글자, 위치 x), stats=[(큰 글자, 설명, 색)] 최대 2, source"""
    dk.chrome(s, d["kicker"], d["title"])
    y0 = 2.75
    n = len(d["points"])
    span = d.get("span", MR - ML - 1.2)
    xs = [ML + 0.6 + span * i / (n - 1) for i in range(n)]
    a.add([rect(s, ML, y0, MR - ML, 0.025, fill=K["line"])], "fade", dur=300)
    a.add([rect(s, ML, y0, d.get("progress", xs[-1] - ML + 0.3), 0.025, fill=K["cobalt"])], "wipe-left", dur=900)
    for (dt, body, c), x in zip(d["points"], xs):
        g = [circle(s, x, y0 + 0.012, 0.24, fill=c),
             t1(s, x - 1.1, y0 - 0.62, 2.2, 0.35, dt, 14, K[c], FX, align="c", spc=-30),
             t1(s, x - 1.15, y0 + 0.3, 2.3, 1.1, body, 12, K["ink"], FE, align="c", ls=1.3, spc=-30)]
        a.add(g, "rise", gap=40)
    if d.get("marker"):
        txt, mx = d["marker"]
        a.add(sticker(s, mx, y0 - 0.21, txt, 12, "yellow", "ink", FX), "fade", dur=400, gap=0)
    if d.get("stats"):
        a.add([rect(s, ML, 4.55, MR - ML, 0.012, fill=K["line"])], "fade", dur=300)
        gs = []
        for i, (big, cap, c) in enumerate(d["stats"]):
            gs.append(text(s, ML + i * 6.25, 4.75, 5.8, 1.5, [
                P(R(big, 38, K[c], FX, spc=-100)), P(R(cap, 11, K["sub"], FR, spc=-20), sb=4, ls=1.4)]))
        a.add(gs, "rise", gap=250)
    if d.get("source"):
        a.add([src_line(s, d["source"])], "fade")


def L_people(dk, s, a, d):
    """픽토그램 비율. ratio=(왼쪽 숫자, 오른쪽 숫자), lines=[제목, 설명1, 설명2], groups=[(인원, 색, 범례)], sticker, source"""
    dk.chrome(s, d["kicker"], d["title"])
    lft, rgt = d["ratio"]
    w8 = text_width(lft, 96, FX, -200)
    wc = text_width(" : ", 70, FX, 0)
    big = text(s, ML, 1.85, 4, 1.6, [P(R(lft, 96, K["cobalt"], FX, spc=-200), R(" : ", 70, K["mute"], FX))])
    one = sticker(s, ML + w8 + wc + 0.05, 2.12, rgt, 80, "yellow", "ink", FX, padx=0.12, pady=0.0)
    l0, *rest = d["lines"]
    sub = text(s, 5.0, 2.1, 7.6, 1.2, [P(R(l0, 15, K["ink"], FX, spc=-30))] +
               [P(R(t, 12, K["sub"], FM, spc=-20), sb=3) for t in rest])
    a.add([big] + one, "rise", dur=700, gap=0)
    a.add([sub], "fade", dur=500)
    total = sum(g[0] for g in d["groups"])
    step = min(0.62, (MR - ML - 0.4) / total)
    ppl, k, leg = [], 0, []
    for cnt, c, lab in d["groups"]:
        for _ in range(cnt):
            ppl += person(s, ML + k * step, 3.85, True, c, scale=1.1)
            k += 1
        leg += [R("■ ", 11, "E5B800" if c == "yellow" else K[c], FX), R(lab + "     ", 11, K["sub"], FE)]
    a.add(ppl, "fade", dur=200, gap=25)
    a.add([text(s, ML, 4.9, 11, 0.3, [P(*leg)])], "fade")
    a.add([rect(s, ML, 5.55, MR - ML, 0.012, fill=K["line"])], "fade", dur=300)
    tail(s, a, d, y_hl=5.78)


def L_stat3(dk, s, a, d):
    """숫자 3칸. cols=[(언제, 큰 글자, 설명, 출처)], color('coral'|'cobalt'), sticker"""
    dk.chrome(s, d["kicker"], d["title"])
    c = d.get("color", "coral")
    n = len(d["cols"])
    cw = (MR - ML - 0.4 * (n - 1)) / n
    for i, (when, big, body, src) in enumerate(d["cols"]):
        x = ML + i * (cw + 0.4)
        g = [rect(s, x, 1.95, cw, 0.03, fill=K[c]),
             t1(s, x, 2.15, cw, 0.35, when, 12.5, K["sub"], FE),
             t1(s, x - 0.03, 2.55, cw, 1.2, big, fit(big, 54, FX, -150, cw - 0.1), K[c], FX, spc=-150),
             t1(s, x, 3.85, cw - 0.1, 1.2, body, 13, K["ink"], FE, ls=1.45, spc=-30),
             t1(s, x, 5.1, cw, 0.3, src, 9, K["mute"], FR)]
        a.add(g, "rise", at=200 + i * 380, gap=50)
    tail(s, a, d, y_hl=5.78)


def L_split(dk, s, a, d):
    """좌(지금, 회색) · 우(이후, 코발트) 비교. left=(라벨, 제목), right=(라벨, 제목), rows=[(항목, 지금, 이후)], badge"""
    bg_solid(s, K["white"])
    half = W / 2
    rect(s, 0, 0, half, H, fill=K["gray"])
    right = rect(s, half, 0, half, H, fill=K["cobalt"], name="!!panel")
    t1(s, ML, 0.52, 6, 0.3, d["kicker"], 11, K["cobalt"], FE, name="!!kicker")
    dk.mark(s, dark=True)
    lh = text(s, ML, 1.25, 5.6, 1.3, [P(R(d["left"][0], 13, K["mute"], FE)),
                                      P(R(d["left"][1], 30, K["ink"], FX, spc=-80), sb=4)])
    rh = text(s, half + 0.75, 1.25, 5.6, 1.3, [P(R(d["right"][0], 13, K["yellow"], FE)),
                                               P(R(d["right"][1], 30, K["white"], FX, spc=-80), sb=4)])
    a.add([lh], "rise")
    a.add([right], "wipe-left", at=200, dur=700)
    a.add([rh], "rise")
    for i, (lab, b, f) in enumerate(d["rows"]):
        y = 3.0 + i * 1.18
        g = [rect(s, ML, y, half - ML - 0.75, 0.012, fill=K["line"]),
             rect(s, half + 0.75, y, half - 0.75 - (W - MR), 0.012, fill="3D82EA"),
             t1(s, ML, y + 0.22, 1.0, 0.4, lab, 11, K["mute"], FE),
             t1(s, ML + 1.0, y + 0.18, 4.9, 0.8, b, 16, K["sub"], FS, spc=-30),
             t1(s, half + 0.75, y + 0.22, 1.0, 0.4, lab, 11, "BFE0FF", FE),
             t1(s, half + 1.75, y + 0.18, 4.4, 0.8, f, 16, K["white"], FE, spc=-30)]
        a.add(g, "rise", at=900 + i * 300, gap=40)
    badge = circle(s, half, 4.2, 0.95, fill="yellow", name="!!badge")
    bt = t1(s, half - 0.47, 3.73, 0.94, 0.94, d.get("badge", "UP"), 20, K["ink"], FX, align="c", anchor="m", spc=-40)
    a.add([badge, bt], "fade", dur=500, gap=0)
    t1(s, ML, 7.0, 1, 0.25, f"{dk.no}", 9, K["mute"], FM, name="!!pageno")
    text(s, MR - 5, 6.98, 5, 0.3, [P(R(dk.foot + "   ", 9, "CFE6FF", FM),
                                    R(dk.m["speaker"], 12, K["white"], FX, spc=-20), align="r")], name="!!sign")


def L_branch(dk, s, a, d):
    """하나 → 둘로 나누는 구조도 + 오른쪽 인용. root=(제목, [설명줄]), branches=[(제목줄 리스트, 설명, 'fill'|'line')],
    quotes_title, quotes=[(누가·언제, 인용)], sticker, source"""
    dk.chrome(s, d["kicker"], d["title"])
    rt, rl = d["root"]
    one = circle(s, 1.95, 3.85, 2.2, fill="gray", line="mute", lw=1.25)
    ot = text(s, 0.95, 3.25, 2.0, 1.2, [P(R(rt, 18, K["ink"], FX, spc=-40), align="c")] +
              [P(R(t, 10, K["sub"], FM), align="c", sb=4 if i == 0 else 0) for i, t in enumerate(rl)], anchor="m")
    a.add([one, ot], "rise", dur=600, gap=0)
    ys = [2.85, 5.0]
    arrows = [arrow(s, 3.1, 3.5, 4.6, 3.0), arrow(s, 3.1, 4.25, 4.6, 4.8)]
    a.add(arrows, "fade", dur=400, gap=0)
    for (lines, sub, style), y in zip(d["branches"], ys):
        filled = style == "fill"
        c = circle(s, 5.6, y, 1.9, fill="cobalt" if filled else "pale", line=None if filled else "cobalt", lw=1.25)
        fg = K["white"] if filled else K["cobalt"]
        ct = text(s, 4.75, y - 0.5, 1.7, 1.0, [P(R(t, 14, fg, FX, spc=-30), align="c") for t in lines] +
                  [P(R(sub, 8.5, "D9ECFF" if filled else K["sub"], FM), align="c", sb=3)], anchor="m")
        a.add([c, ct], "rise", gap=0)
    rx = 7.35
    t1(s, rx, 1.85, MR - rx, 0.3, d["quotes_title"], 11.5, K["cobalt"], FX)
    for i, (who, q) in enumerate(d["quotes"]):
        y = 2.3 + i * 1.18
        g = [rect(s, rx, y, MR - rx, 0.012, fill=K["line"]),
             t1(s, rx, y + 0.12, MR - rx, 0.3, who, 10, K["sub"], FE),
             t1(s, rx, y + 0.42, MR - rx, 0.75, q, 12.5, K["ink"], FX, ls=1.3, spc=-50)]
        a.add(g, "rise", gap=40)
    if d.get("sticker"):
        hl(s, a, d["sticker"], y=5.95, x=rx, size=13)
    if d.get("source"):
        a.add([src_line(s, d["source"])], "fade")


def L_process(dk, s, a, d):
    """흐름 상자 + 선례 2칸. steps=[(글자, 면색, 글자색)], blocks=[(라벨, 제목, 본문)], sticker, source"""
    dk.chrome(s, d["kicker"], d["title"])
    n = len(d["steps"])
    gap = 0.5
    bw = (MR - ML - gap * (n - 1)) / n
    y = 2.1
    for i, (txt, fill, color) in enumerate(d["steps"]):
        x = ML + i * (bw + gap)
        b = rect(s, x, y, bw, 1.15, fill=K[fill], line=K["cobalt"] if fill == "pale" else None, lw=1.25)
        t = t1(s, x + 0.1, y, bw - 0.2, 1.15, txt, 13, K[color], FX, align="c", anchor="m", ls=1.2, spc=-30)
        a.add([b, t], "rise", gap=0)
        if i < n - 1:
            a.add([arrow(s, x + bw + 0.06, y + 0.575, x + bw + gap - 0.06, y + 0.575)], "fade", dur=250)
    m = len(d.get("blocks", []))
    if m:
        cw = (MR - ML - 0.5 * (m - 1)) / m
        for i, (k, h, b) in enumerate(d["blocks"]):
            x = ML + i * (cw + 0.5)
            g = [rect(s, x, 3.85, cw, 0.012, fill=K["line"]),
                 t1(s, x, 3.98, cw, 0.3, k, 10.5, K["cobalt"], FX),
                 t1(s, x, 4.3, cw, 0.4, h, 17, K["ink"], FX, spc=-40),
                 t1(s, x, 4.78, cw, 0.9, b, 11.5, K["sub"], FR, ls=1.45, spc=-20)]
            a.add(g, "rise", gap=40)
    tail(s, a, d)


def L_panel(dk, s, a, d):
    """왼쪽 옅은 패널(큰 숫자) + 오른쪽 항목 표. panel=dict(label, big, lines=[굵은 줄, 보조 줄]), rows_title, rows=[(항목, 내용)]"""
    dk.chrome(s, d["kicker"], d["title"])
    p = d["panel"]
    pw = 5.2
    a.add([rect(s, ML, 1.85, pw, 4.0, fill=K["pale"])], "fade", dur=400)
    paras = [P(R(p["label"], 11, K["cobalt"], FX)), P(R(p["big"], fit(p["big"], 54, FX, -150, pw - 0.7),
                                                         K["cobalt"], FX, spc=-150), sb=8)]
    if p.get("lines"):
        paras.append(P(R(p["lines"][0], 12.5, K["ink"], FE, spc=-30), sb=4, ls=1.4))
        for t in p["lines"][1:]:
            paras.append(P(R(t, 11.5, K["sub"], FR, spc=-20), sb=10, ls=1.4))
    a.add([text(s, ML + 0.35, 2.1, pw - 0.7, 3.6, paras)], "rise")
    rx = ML + pw + 0.55
    t1(s, rx, 1.85, MR - rx, 0.3, d["rows_title"], 11.5, K["cobalt"], FX)
    n = len(d["rows"])
    rh = min(0.86, 3.6 / n)
    for i, (k, v) in enumerate(d["rows"]):
        y = 2.3 + i * rh
        g = [rect(s, rx, y, MR - rx, 0.012, fill=K["line"]),
             t1(s, rx, y + 0.18, 1.1, 0.4, k, 13, K["cobalt"], FX),
             t1(s, rx + 1.1, y + 0.18, MR - rx - 1.1, rh - 0.2, v, 12.5, K["ink"], FE, ls=1.3, spc=-30)]
        a.add(g, "rise", gap=40)
    tail(s, a, d, y_hl=6.08, y_src=6.68)


def L_roadmap(dk, s, a, d):
    """단계 3개 + 지표 3개. stages=[(언제, 제목, 설명, 'pale'|'yellow')], kpis_title, kpis=[(큰 글자, 이름, 설명)], sticker, source"""
    dk.chrome(s, d["kicker"], d["title"])
    n = len(d["stages"])
    gw = 0.55
    bw = (MR - ML - gw * (n - 1)) / n
    y = 1.95
    for i, (when, head, body, fill) in enumerate(d["stages"]):
        x = ML + i * (bw + gw)
        dark = fill != "pale"
        g = [rect(s, x, y, bw, 1.8, fill=K[fill]),
             t1(s, x + 0.22, y + 0.18, bw - 0.4, 0.3, when, 11.5, K["ink"] if dark else K["cobalt"], FX),
             t1(s, x + 0.22, y + 0.52, bw - 0.4, 0.4, head, 17, K["ink"], FX, spc=-40),
             t1(s, x + 0.22, y + 1.0, bw - 0.4, 0.8, body, 11, K["ink"] if dark else K["sub"], FM, ls=1.4, spc=-20)]
        a.add(g, "rise", gap=40)
        if i < n - 1:
            a.add([arrow(s, x + bw + 0.06, y + 0.9, x + bw + gw - 0.06, y + 0.9)], "fade", dur=250)
    if d.get("kpis"):
        t1(s, ML, 4.25, 8, 0.3, d.get("kpis_title", "지표(제안)"), 11.5, K["cobalt"], FX)
        kw = (MR - ML) / len(d["kpis"])
        for i, (big, lab, cap) in enumerate(d["kpis"]):
            x = ML + i * kw
            g = [rect(s, x, 4.65, kw - 0.3, 0.012, fill=K["line"]),
                 t1(s, x, 4.78, kw - 0.3, 0.55, big, 24, K["cobalt"], FX, spc=-60),
                 t1(s, x, 5.38, kw - 0.3, 0.3, lab, 11.5, K["ink"], FE),
                 t1(s, x, 5.7, kw - 0.3, 0.3, cap, 10, K["sub"], FR)]
            a.add(g, "rise", gap=40)
    tail(s, a, d, y_hl=6.15, y_src=6.68)


def L_columns(dk, s, a, d):
    """역할·레버 N칸(2~4). cols=[(위 라벨, 굵은 제목, 본문, 아래 액션 or None)], sticker"""
    dk.chrome(s, d["kicker"], d["title"])
    n = len(d["cols"])
    gap = 0.3 if n == 4 else 0.4
    cw = (MR - ML - gap * (n - 1)) / n
    for i, (top, head, body, act) in enumerate(d["cols"]):
        x = ML + i * (cw + gap)
        last = d.get("accent_last") and i == n - 1
        g = [rect(s, x, 1.95, cw, 0.03, fill=K["yellow"] if last else K["cobalt"]),
             t1(s, x, 2.15, cw, 0.6, top, 12, K["sub"], FE, ls=1.2),
             t1(s, x, 2.8, cw, 0.9, head, 19 if n == 4 else 20, K["ink"], FX, ls=1.15, spc=-50),
             t1(s, x, 3.75, cw - 0.05, 1.5, body, 11.5, K["sub"], FR, ls=1.5, spc=-20)]
        if act:
            g.append(t1(s, x, 5.3, cw, 0.3, d.get("act_label", "액션"), 10, K["mute"], FE))
            g += sticker(s, x, 5.6, act, 11, "pale", "cobalt", FE)
        a.add(g, "rise", at=200 + i * 300, gap=40)
    if d.get("sticker"):
        hl(s, a, d["sticker"], y=6.15 if any(c[3] for c in d["cols"]) else 5.85)


def L_table(dk, s, a, d):
    """밀도 높은 비교표(부록·국제 비교). head=[열 이름], rows=[[칸...]], widths=[비율], note, source"""
    dk.chrome(s, d["kicker"], d["title"])
    cols = d["head"]
    ws = d.get("widths") or [1] * len(cols)
    tot = sum(ws)
    xs, x = [], ML
    for w in ws:
        xs.append((x, (MR - ML) * w / tot))
        x += (MR - ML) * w / tot
    y = 1.85
    g = [rect(s, ML, y, MR - ML, 0.42, fill=K["pale"])]
    for (cx, cw), h in zip(xs, cols):
        g.append(t1(s, cx + 0.1, y, cw - 0.2, 0.42, h, 10.5, K["cobalt"], FX, anchor="m"))
    a.add(g, "fade", dur=300, gap=0)
    n = len(d["rows"])
    rh = min(0.78, (6.35 - y - 0.42) / max(n, 1))
    for i, row in enumerate(d["rows"]):
        yy = y + 0.42 + i * rh
        g = [rect(s, ML, yy + rh - 0.01, MR - ML, 0.01, fill=K["line"])]
        for j, ((cx, cw), v) in enumerate(zip(xs, row)):
            g.append(t1(s, cx + 0.1, yy + 0.06, cw - 0.2, rh - 0.1, v, 10.5 if j else 11,
                        K["ink"] if j == 0 else K["sub"], FX if j == 0 else FR, ls=1.3, spc=-20, anchor="m"))
        a.add(g, "fade", dur=250, gap=0)
    if d.get("note"):
        t1(s, ML, 6.38, MR - ML, 0.25, d["note"], 9.5, K["ink"], FE)
    if d.get("source"):
        src_line(s, d["source"], y=6.68)


def L_closing(dk, s, a, d):
    """맺음(코발트). head(줄바꿈 \\n), slogan, lines=[굵은 줄, 보조 줄], circles=[(글자, 'yellow'|'line', 지름, cx, cy)]"""
    bg_solid(s, K["cobalt"])
    t1(s, ML, 0.52, 9, 0.3, d["kicker"], 11, K["yellow"], FE, name="!!kicker")
    dk.mark(s, dark=True)
    head = t1(s, ML - 0.04, 1.7, 8, 2.3, d["head"], d.get("head_size", 52), K["white"], FX, spc=-150, ls=1.1,
              name="!!title")
    slogan = sticker(s, ML, 4.2, d["slogan"], 22, "yellow", "ink", FX, padx=0.2, pady=0.08, name="!!headline")
    pledge = text(s, ML, 5.1, 7.4, 0.9, [P(R(d["lines"][0], 14.5, K["white"], FS, spc=-30)),
                                         P(R(d["lines"][1], 11.5, "CFE6FF", FM), sb=5)])
    vis = []
    for txt, style, dia, cx, cy in d.get("circles", []):
        c = circle(s, cx, cy, dia, fill="yellow" if style == "yellow" else None,
                   line=None if style == "yellow" else "white", lw=1.5)
        t = t1(s, cx - dia / 2 + 0.05, cy - 0.5, dia - 0.1, 1.0, txt, 14 if dia > 1.8 else 12,
               K["ink"] if style == "yellow" else K["white"], FX, align="c", anchor="m", ls=1.15, spc=-30)
        vis.append([c, t])
    thanks = text(s, ML, 6.5, 6, 0.4, [P(R("감사합니다   ", 13, K["white"], FE),
                                        R(dk.m["speaker"], 16, K["yellow"], FX))], name="!!sign")
    a.add([head], "rise", dur=800)
    a.add(slogan, "wipe-left", dur=600, gap=0)
    a.add([pledge], "rise")
    for i, v in enumerate(vis):
        a.add(v, "rise", at=900 if i == 0 else None, gap=0)
    a.add([thanks], "fade", dur=600)
    d.setdefault("dur", 1100)


def L_divider(dk, s, a, d):
    """간지(부록 시작 등). label, head, sub"""
    bg_grad(s, K["cobalt"], K["sky"], 330)
    dk.mark(s, dark=True)
    a.add([t1(s, ML, 2.6, 6, 0.4, d["label"], 13, K["yellow"], FX)], "fade")
    a.add([t1(s, ML - 0.04, 3.0, 11, 1.2, d["head"], 44, K["white"], FX, spc=-120)], "rise", dur=700)
    if d.get("sub"):
        a.add([t1(s, ML, 4.25, 11, 0.5, d["sub"], 14, "E3F1FF", FS)], "fade")
    dk.footer(s, dark=True)
    d.setdefault("transition", "fade")


def L_sources(dk, s, a, d):
    """출처 2단. left/right=[(기관, 내용)]"""
    dk.chrome(s, d.get("kicker", "부록"), d.get("title", "출처"))
    cw = (MR - ML - 0.5) / 2
    for col, items in enumerate((d["left"], d["right"])):
        x = ML + col * (cw + 0.5)
        rh = min(0.9, 4.7 / max(len(items), 1))
        for i, (k, v) in enumerate(items):
            y = 1.9 + i * rh
            rect(s, x, y, cw, 0.012, fill=K["line"])
            t1(s, x, y + 0.1, cw, 0.3, k, 11, K["cobalt"], FX)
            t1(s, x, y + 0.38, cw, rh - 0.4, v, 9.5, K["sub"], FR, ls=1.3, spc=-20)
    d.setdefault("transition", "fade")
    d.setdefault("dur", 600)


LAYOUTS = {k[2:]: v for k, v in globals().items() if k.startswith("L_")}
