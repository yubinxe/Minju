# -*- coding: utf-8 -*-
"""동네문화 UP 2.0 — 민주 스카이 · 나눔스퀘어 네오. 15장(본편 14 + 부록 1).

python3 presentation/src/build_deck_v2.py → presentation/동네문화UP_2.0_정책발표.pptx
"""
import os
import sys

from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build_style_frames as sf  # noqa: E402
from build_deck import Anim, P, R, apply_anim, picture, rect, t1, text, transition  # noqa: E402
from build_style_frames import (FE, FM, FR, FS, FX, H, K, ML, MR, W, arrow, bg_grad, bg_solid,  # noqa: E402
                                bubble, circle, flag, person, sticker, text_width)
from content_v2 import DATE, SCRIPT, SPEAKER, SPEAKER_ROLE, SUBTITLE  # noqa: E402

OUT = os.environ.get("OUT") or os.path.join(ROOT, "동네문화UP_2.0_정책발표.pptx")
prs, BLANK = sf.prs, sf.BLANK
EVENT_SHORT = "2026 민주청년지도자 양성과정"
ASSET = lambda f: os.path.join(ROOT, "assets", f)  # noqa: E731


def notes(s, idx):
    title, sec, body, cue, short = SCRIPT[idx]
    s.notes_slide.notes_text_frame.text = f"[{title} · 목표 {sec}초]\n\n{body}\n\n— 동작: {cue}\n— 7분 축약: {short}"


def fit(txt, size, face, spc, maxw):
    """제목이 한 줄을 넘지 않도록 글자 크기를 줄인다."""
    while size > 18 and text_width(txt, size, face, spc) > maxw:
        size -= 1
    return size


def chrome(s, no, kicker, title, dark=False):
    fg = K["white"] if dark else K["ink"]
    meta = "D9ECFF" if dark else K["mute"]
    if not dark:
        bg_solid(s, K["white"])
    kk = t1(s, ML, 0.52, 8, 0.3, kicker, 11, K["yellow"] if dark else K["cobalt"], FE, spc=10, name="!!kicker")
    size = fit(title, 28, FE, -60, 10.6)
    tt = t1(s, ML, 0.86, 11.2, 0.7, title, size, fg, FE, spc=-60, name="!!title")
    flag(s, MR - 0.48, 0.5)
    t1(s, MR - 2.4, 0.62, 2.4, 0.3, "더불어민주당", 11, K["white"] if dark else K["cobalt"], FX, align="r",
       spc=-20, name="!!party")
    t1(s, ML, 7.0, 1, 0.25, f"{no}", 9, meta, FM, name="!!pageno")
    text(s, MR - 5, 6.98, 5, 0.3, [P(R(EVENT_SHORT + "   ", 9, meta, FM),
                                    R(SPEAKER, 12, K["white"] if dark else K["cobalt"], FX, spc=-20), align="r")],
         name="!!sign")
    return kk, tt


def source(s, txt, y=6.62, x=ML, w=None):
    return t1(s, x, y, w or (MR - x), 0.25, txt, 8.5, K["mute"], FR)


def building(s, x, gnd, w, fh, spec, dark=True, wins=5, prefix="!!fl", skip=()):
    """층 구성 그림. spec은 아래층부터: hall(청사) · culture(문화층, 켜짐) · house(주택) · dash(선택 층)."""
    line_c = K["white"] if dark else K["cobalt"]
    floors, lights = [], []
    for i, kind in enumerate(spec):
        y = gnd - (i + 1) * fh + 0.05
        hh = fh - 0.05
        if kind == "culture":
            f = rect(s, x, y, w, hh, fill=K["yellow"], name=f"{prefix}{i + 1}")
        elif kind == "lit":
            f = rect(s, x, y, w, hh, fill=K["white"], name=f"{prefix}{i + 1}")
        elif kind == "hall":
            f = rect(s, x, y, w, hh, fill="3D82EA" if dark else K["pale"], line=None if dark else K["cobalt"],
                     lw=1.25, name=f"{prefix}{i + 1}")
        elif kind == "dash":
            f = rect(s, x, y, w, hh, line=line_c, lw=1.5, dash=MSO_LINE_DASH_STYLE.DASH, name=f"{prefix}{i + 1}")
        else:  # house
            f = rect(s, x, y, w, hh, line=line_c, lw=1.5, name=f"{prefix}{i + 1}")
        floors.append(f)
        if kind == "dash" or i in skip:
            continue
        gap = w / wins
        for k in range(wins):
            wx = x + gap * k + gap * 0.28
            if kind == "culture":
                c, ln = K["white"], None
            elif kind == "lit":
                c, ln = K["yellow"], None
            elif kind == "hall":
                c, ln = (K["white"] if dark else K["white"]), (None if dark else K["cobalt"])
            else:
                c, ln = None, ("D9ECFF" if dark else K["skylite"])
            lights.append(rect(s, wx, y + hh * 0.28, gap * 0.44, hh * 0.44, fill=c, line=ln, lw=1.0))
    ground = rect(s, x - 0.55, gnd, w + 1.1, 0.03, fill=line_c, name=prefix + "g")
    return floors, lights, ground


# ════════════════════════════════════════════════════════════════════
def s01():
    s = prs.slides.add_slide(BLANK)
    bg_grad(s, K["cobalt"], K["sky"], 330)
    a = Anim()
    top = [*flag(s, ML, 0.62, seg=0.2, h=0.06),
           t1(s, ML + 0.8, 0.5, 9, 0.3, "더불어민주당 민주연구원 · 2026 민주청년지도자 양성과정 정책제안", 10.5,
              "E3F1FF", FM, name="!!kicker")]
    tag = sticker(s, ML, 1.85, "노후 공공청사 복합개발 × 생활권 문화기본권", 13, "white", "cobalt", FE)
    title = t1(s, ML - 0.06, 2.35, 7.4, 1.5, "동네문화 UP", 80, K["white"], FX, spc=-250, name="!!title")
    tw = text_width("동네문화 UP", 80, FX, -250)
    ver = t1(s, ML - 0.06 + tw + 0.2, 2.35, 2.6, 1.5, "2.0", 80, K["yellow"], FX, spc=-250, name="!!ver")
    hl = sticker(s, ML, 3.95, SUBTITLE, 26, "yellow", "ink", FE, padx=0.2, pady=0.09, name="!!headline")
    desc = text(s, ML, 4.9, 7.6, 0.8, [
        P(R("특별법 시행령에 '문화 한 층' 기준  ·  2027 저녁 개방 시범 24곳  ·  성과 없으면 멈춤", 13.5, "E3F1FF", FS,
            spc=-20))])
    who = text(s, ML, 6.3, 7, 0.6, [P(R("발표  ", 11, "CFE6FF", FM), R(SPEAKER, 18, K["white"], FX, spc=-30)),
                                   P(R(SPEAKER_ROLE, 10, "CFE6FF", FR), sb=3)], name="!!sign")
    dt = t1(s, MR - 2.5, 6.62, 2.5, 0.3, DATE, 12, K["white"], FE, align="r", spc=20, name="!!pageno")

    x, gnd, w, fh = 9.05, 6.15, 3.1, 0.6
    fl, li, g = building(s, x, gnd, w, fh, ["hall", "hall", "culture", "house", "house", "house", "house"])
    labs = []
    for i, lab in ((1, "청사"), (3, "문화 한 층"), (5, "공공주택")):
        y = gnd - (i + 1) * fh + 0.05
        if lab == "문화 한 층":
            labs += sticker(s, x + w + 0.14, y + 0.11, lab, 11, "yellow", "ink", FX)
        else:
            labs.append(t1(s, x + w + 0.16, y + 0.16, 1.2, 0.3, lab, 10.5, "E3F1FF", FS))
    a.add(top, "fade", dur=600, gap=0)
    a.add([g], "wipe-left", at=200, dur=600)
    a.add([fl[0], fl[1]] + li[:10], "fade", dur=450, gap=0)
    a.add(fl[3:] + li[15:], "fade", dur=450, gap=0)
    a.add([fl[2]], "wipe-left", dur=600, gap=150)
    a.add(li[10:15] + labs, "fade", dur=400, gap=0)
    a.add(tag, "rise", at=300, gap=40)
    a.add([title, ver], "rise", at=420, dur=800, gap=150)
    a.add(hl, "wipe-left", at=1100, dur=600, gap=0)
    a.add([desc], "rise", at=1400)
    a.add([who, dt], "fade", at=1700, dur=600)
    transition(s, "fade", 800)
    apply_anim(s, a)
    notes(s, 0)


def s02():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 2, "한 장 요약", "청사를 다시 짓는 지금, 한 층을 문화로")
    a = Anim()
    cols = [
        ("1", "법", "특별법 시행령에\n'문화 한 층'",
         "복합개발 연면적 10% 이상 또는 한 개 층을 생활문화시설로. 22시 운영계획을 통합심의에 함께 제출."),
        ("2", "시간", "공사 전,\n저녁부터 연다",
         "2027년 상반기 청사 24곳을 저녁·주말에 288회 개방. 기존 사업예산 재배치 5.6억 원(제안)."),
        ("3", "검증", "성과가 없으면\n멈춘다",
         "생애 첫 참여자 40%에 못 미치면 확대 중단. 청년 감사단이 분기마다 숫자를 공개."),
    ]
    cw, gap = 3.6, 0.42
    for i, (no, lab, head, body) in enumerate(cols):
        x = ML + i * (cw + gap)
        g = [rect(s, x, 1.95, cw, 0.03, fill=K["cobalt"]),
             t1(s, x - 0.04, 2.05, 1.4, 1.3, no, 72, K["cobalt"], FX, spc=-200)]
        g += sticker(s, x + 1.05, 2.42, lab, 14, "pale", "cobalt", FX)
        g.append(t1(s, x, 3.5, cw, 1.0, head, 21, K["ink"], FX, spc=-60, ls=1.12))
        g.append(t1(s, x, 4.62, cw - 0.1, 1.2, body, 12, K["sub"], FR, ls=1.45, spc=-20))
        a.add(g, "rise", at=200 + i * 350, gap=60)
    band = rect(s, ML, 6.05, MR - ML, 0.52, fill=K["pale"])
    bt = text(s, ML + 0.25, 6.05, MR - ML - 0.5, 0.52, [
        P(R("의원실 요청   ", 11, K["cobalt"], FX),
          R("시행령 기준 반영  ·  문화층 국비 가산  ·  지역구 1호 저녁 개방 시범", 12.5, K["ink"], FE, spc=-20))],
        anchor="m")
    a.add([band, bt], "fade", dur=500, gap=0)
    transition(s)
    apply_anim(s, a)
    notes(s, 1)


def s03():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 3, "왜 지금", "법이 막 생겼습니다. 지금 넣지 않으면 수십 년을 갑니다")
    a = Anim()
    y0 = 2.75
    xs = [1.25, 3.75, 6.25, 8.75, 11.6]
    base = rect(s, ML, y0, MR - ML, 0.025, fill=K["line"])
    prog = rect(s, ML, y0, xs[3] - ML + 0.95, 0.025, fill=K["cobalt"])
    a.add([base], "fade", dur=300)
    a.add([prog], "wipe-left", dur=900)
    pts = [
        ("2017", "노후 청사 복합개발\n대상지 42곳 발표", "cobalt"),
        ("2025. 9. 7.", "9·7 공급대책\n노후 청사·국유지로\n수도권 2.8만 호", "cobalt"),
        ("2025. 9. 10.", "8년간 완료 3곳\n— 7.1%", "coral"),
        ("2026. 8. 20.", "특별법 국회 통과\n공포 6개월 뒤 시행", "cobalt"),
        ("2027~", "노후 청·관사\n약 200곳 개발", "cobalt"),
    ]
    for (d, body, c), x in zip(pts, xs):
        dot = circle(s, x, y0 + 0.012, 0.24, fill=c if c == "coral" else "cobalt")
        dd = t1(s, x - 1.1, y0 - 0.62, 2.2, 0.35, d, 14, K["coral"] if c == "coral" else K["cobalt"], FX,
                align="c", spc=-30)
        bb = t1(s, x - 1.15, y0 + 0.3, 2.3, 1.2, body, 12, K["ink"], FE, align="c", ls=1.3, spc=-30)
        a.add([dot, dd, bb], "rise", gap=40)
    now = sticker(s, 9.72, y0 - 0.2, "지금", 13, "yellow", "ink", FX)
    a.add(now, "fade", dur=400, gap=0)

    line = rect(s, ML, 4.55, MR - ML, 0.012, fill=K["line"])
    a.add([line], "fade", dur=300)
    st1 = text(s, ML, 4.75, 5.6, 1.5, [
        P(R("42곳 중 3곳", 38, K["coral"], FX, spc=-100)),
        P(R("2017년 대상지 중 8년간 완료(7.1%). 지연 사유: 정책 여건 변화, 주민 반대, 사업성 부족", 11, K["sub"], FR,
            spc=-20), sb=4, ls=1.4)])
    st2 = text(s, 6.9, 4.75, 5.8, 1.5, [
        P(R("약 200곳", 38, K["cobalt"], FX, spc=-100)),
        P(R("2027년부터 개발할 노후 청·관사(국유). 30년 넘은 2,119곳 가운데 기금 100 + 캠코 위탁 100", 11, K["sub"],
            FR, spc=-20), sb=4, ls=1.4)])
    a.add([st1, st2], "rise", gap=250)
    src = source(s, "건축공간연구원 auri brief(2025. 9.) · 국토교통부 9·7 주택공급 확대방안 · 국회 의안 2215614 · "
                    "재정경제부 2027년도 국유재산종합계획(2026. 8. 20.)")
    a.add([src], "fade")
    transition(s)
    apply_anim(s, a)
    notes(s, 2)


def s04():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 4, "진단 · 사람", "장애인 세 명 중 두 명은, 1년간 공연 한 편을 못 봤습니다")
    a = Anim()
    rows = [
        ("일반 시민", "최근 1년 공연·전시 관람 경험 없음 23.9%", 3, "cobalt", "4명 중 1명", 1.95),
        ("장애인 시민", "최근 1년 공연·전시 관람 경험 없음 64.5%", 8, "coral", "3명 중 2명", 3.75),
    ]
    for lab, cap, filled, color, big, y in rows:
        head = text(s, ML, y, 9, 0.4, [P(R(lab + "   ", 15, K["ink"], FX, spc=-20), R(cap, 11.5, K["sub"], FM))])
        ppl = []
        for k in range(12):
            ppl += person(s, ML + k * 0.72, y + 0.55, k < filled, color, scale=1.15)
        stat = text(s, 9.75, y + 0.38, 3.0, 1.1, [P(R(big, 36, K[color], FX, spc=-80)),
                                                 P(R("1년 동안 한 번도 못 본 사람", 10, K["mute"], FM), sb=2)])
        a.add([head], "fade", dur=400)
        a.add(ppl, "fade", dur=220, gap=30)
        a.add([stat], "rise", dur=600)
        a.pause(120)
    line = rect(s, ML, 5.55, MR - ML, 0.012, fill=K["line"])
    hl = sticker(s, ML, 5.78, "가장 큰 벽은 거리와 계단 — 지체장애인 52%가 '이동 편의'를 1순위로", 14, "yellow",
                 "ink", FE)
    side = text(s, 9.75, 5.7, 2.95, 0.6, [P(R("0.7%", 22, K["coral"], FX, spc=-40),
                                           R("  장애인 월 1회 이상 관람", 10, K["sub"], FM))])
    src = source(s, "서울문화재단 「2024 서울시민 문화향유 실태조사」(2025. 6. 발표, 시민 10,024명 · 장애인 755명)")
    a.add([line, src], "fade", dur=400)
    a.add(hl, "wipe-left", dur=600, gap=0)
    a.add([side], "rise")
    transition(s)
    apply_anim(s, a)
    notes(s, 3)


def s05():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 5, "법의 빈칸", "청년에게 집을 짓는 그 건물에, 저녁도 짓습니다")
    a = Anim()
    gnd, w, fh = 5.95, 2.45, 0.52
    spec_l = ["hall", "hall", "dash", "house", "house", "house", "house"]
    spec_r = ["hall", "hall", "culture", "house", "house", "house", "house"]
    lx, rx = 1.0, 4.75
    hl = t1(s, lx - 0.35, 1.78, 3.4, 0.3, "특별법(2026. 8. 통과)", 11, K["mute"], FE, align="c")
    hr = t1(s, rx - 0.35, 1.78, 3.4, 0.3, "동네문화 UP 2.0 제안", 11, K["cobalt"], FX, align="c")
    fl, li, g = building(s, lx, gnd, w, fh, spec_l, dark=False, prefix="!!bl")
    fr, ri, gr = building(s, rx, gnd, w, fh, spec_r, dark=False, prefix="!!br", skip=(2,))
    ym = gnd - 3 * fh + 0.05
    opt = t1(s, lx, ym, w, fh - 0.05, "생활편의시설 · 할 수 있다", 10, K["mute"], FE, align="c", anchor="m")
    must = t1(s, rx, ym, w, fh - 0.05, "문화 한 층 · 반드시", 11.5, K["ink"], FX, align="c", anchor="m")
    for i, lab in ((0, "청사"), (4, "공공주택")):
        y = gnd - (i + 1) * fh + 0.05
        t1(s, lx - 0.62, y + 0.1, 0.55, 0.3, lab if i == 0 else "주택", 9, K["mute"], FM, align="r")
    ar = arrow(s, lx + w + 0.22, ym + fh / 2 - 0.02, rx - 0.22, ym + fh / 2 - 0.02, "cobalt", 2.0)
    a.add([hl, g] + fl + li + [opt], "fade", dur=400, gap=0)
    a.add([ar], "fade", dur=300)
    a.add([hr, gr] + [f for i, f in enumerate(fr) if i != 2] + ri, "fade", dur=400, gap=0)
    a.add([fr[2]], "wipe-left", dur=600)
    a.add([must], "fade", dur=300, gap=0)

    cx = 8.15
    ct = t1(s, cx, 1.78, 4.5, 0.3, "시행령 · 추진계획에 넣을 세 가지 기준 (제안)", 11.5, K["cobalt"], FX)
    a.add([ct], "fade")
    items = [("1", "연면적 10% 이상 또는 한 개 층", "생활문화시설 최소 기준"),
             ("2", "22시 운영계획서", "통합심의 때 함께 제출"),
             ("3", "단차 0mm 동선", "문화층까지 무장애 설계")]
    for i, (no, head, sub) in enumerate(items):
        y = 2.35 + i * 1.12
        g2 = [rect(s, cx, y, MR - cx, 0.012, fill=K["line"]),
              t1(s, cx, y + 0.12, 0.6, 0.8, no, 34, K["cobalt"], FX, spc=-80),
              t1(s, cx + 0.72, y + 0.2, MR - cx - 0.72, 0.4, head, 16.5, K["ink"], FX, spc=-40),
              t1(s, cx + 0.72, y + 0.6, MR - cx - 0.72, 0.35, sub, 11.5, K["sub"], FM)]
        a.add(g2, "rise", gap=50)
    note = text(s, cx, 5.75, MR - cx, 0.7, [
        P(R("보도 기준, 법은 공공주택과 문화·체육시설 등 생활편의시설을 '함께 조성할 수 있게' 했습니다. "
            "할 수 있다는 것은, 안 해도 된다는 뜻입니다.", 10, K["sub"], FR, spc=-20), ls=1.4)])
    a.add([note], "fade")
    transition(s)
    apply_anim(s, a)
    notes(s, 4)


def s06():
    s = prs.slides.add_slide(BLANK)
    bg_solid(s, K["white"])
    a = Anim()
    half = W / 2
    rect(s, 0, 0, half, H, fill=K["gray"])
    right = rect(s, half, 0, half, H, fill=K["cobalt"], name="!!panel")
    t1(s, ML, 0.52, 6, 0.3, "진단 → 해법", 11, K["cobalt"], FE, name="!!kicker")
    flag(s, MR - 0.48, 0.5)
    t1(s, MR - 2.4, 0.62, 2.4, 0.3, "더불어민주당", 11, K["white"], FX, align="r", spc=-20, name="!!party")
    lh = text(s, ML, 1.25, 5.6, 1.3, [P(R("지금", 13, K["mute"], FE)),
                                      P(R("18시면 불이 꺼진다", 30, K["ink"], FX, spc=-80), sb=4)])
    rh = text(s, half + 0.75, 1.25, 5.6, 1.3, [P(R("동네문화 UP 2.0", 13, K["yellow"], FE)),
                                               P(R("22시까지 동네가 켜진다", 30, K["white"], FX, spc=-80), sb=4)])
    rows = [("공간", "문화회관 지을 땅이 없다", "다시 짓는 청사의 한 층"),
            ("시간", "저녁 6시 청사 소등", "평일 22시 · 주말 개방"),
            ("성과", "같은 사람도 매번 새로 세는 연인원", "생애 첫 참여자 40%로 검증")]
    a.add([lh], "rise")
    a.add([right], "wipe-left", at=200, dur=700)
    a.add([rh], "rise")
    for i, (lab, b, f) in enumerate(rows):
        y = 3.0 + i * 1.18
        g = [rect(s, ML, y, half - ML - 0.75, 0.012, fill=K["line"]),
             rect(s, half + 0.75, y, half - 0.75 - (W - MR), 0.012, fill="3D82EA"),
             t1(s, ML, y + 0.22, 1.0, 0.4, lab, 11, K["mute"], FE),
             t1(s, ML + 1.0, y + 0.18, 4.9, 0.8, b, 17, K["sub"], FS, spc=-30),
             t1(s, half + 0.75, y + 0.22, 1.0, 0.4, lab, 11, "BFE0FF", FE),
             t1(s, half + 1.75, y + 0.18, 4.4, 0.8, f, 17, K["white"], FE, spc=-30)]
        a.add(g, "rise", at=900 + i * 300, gap=40)
    badge = circle(s, half, 4.2, 0.95, fill="yellow", name="!!badge")
    bt = t1(s, half - 0.47, 3.73, 0.94, 0.94, "UP", 20, K["ink"], FX, align="c", anchor="m", spc=-40)
    a.add([badge, bt], "fade", dur=500, gap=0)
    t1(s, ML, 7.0, 1, 0.25, "6", 9, K["mute"], FM, name="!!pageno")
    text(s, MR - 5, 6.98, 5, 0.3, [P(R(EVENT_SHORT + "   ", 9, "CFE6FF", FM),
                                    R(SPEAKER, 12, K["white"], FX, spc=-20), align="r")], name="!!sign")
    transition(s)
    apply_anim(s, a)
    notes(s, 5)


def s07():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 7, "해법 · 사람", "한 층이 바꾸는 세 사람의 저녁")
    a = Anim()
    cx, cy = 6.55, 4.2
    core = circle(s, cx, cy, 2.3, fill="cobalt")
    core_t = text(s, cx - 1.1, cy - 0.6, 2.2, 1.2, [P(R("복합청사", 17, K["white"], FE, spc=-30), align="c"),
                                                    P(R("+문화 한 층", 23, K["yellow"], FX, spc=-60), align="c", sb=2)],
                  anchor="m")
    nodes = [
        ((2.0, 4.2), "위층 청년주택\n직장인", "엘리베이터 한 번 · 22시 북라운지", "퇴근하면 갈 데가 없어요",
         (0.55, 2.1, 3.0), (-0.05, 1.55), 2.45),
        ((11.2, 2.8), "지역\n예술인", "80석 무대 · 공정 출연료", "설 무대가 없어요", (7.95, 1.8, 2.4), (0.62, 0.55), 1.95),
        ((11.2, 5.55), "휠체어\n이용 주민", "단차 0mm · 전화 예약", "계단 앞에서 돌아서요", (7.6, 6.02, 2.75),
         (0.57, -0.85), 1.95),
    ]
    a.add([core, core_t], "rise", dur=700, gap=80)
    for (nx, ny), who, via, voice, (bx, by, bw), tail, lw in nodes:
        n = circle(s, nx, ny, 1.5, fill="pale", line="cobalt", lw=1.5)
        nt = t1(s, nx - 0.72, ny - 0.5, 1.44, 1.0, who, 12.5, K["cobalt"], FE, align="c", anchor="m", ls=1.15,
                spc=-30)
        dx, dy = cx - nx, cy - ny
        dist = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / dist, dy / dist
        ar = arrow(s, nx + ux * 0.82, ny + uy * 0.82, cx - ux * 1.22, cy - uy * 1.22)
        mx, my = (nx + cx) / 2, (ny + cy) / 2
        lb = sticker(s, mx - lw / 2, my - 0.2, via, 10, "yellow", "ink", FE, w=lw)
        bb = bubble(s, bx, by, bw, 0.62, voice, tail=tail)
        a.add([n, nt], "rise", gap=60)
        a.add([ar], "fade", dur=400)
        a.add(lb, "fade", dur=300, gap=0)
        a.add(bb, "rise", dur=500, gap=0)
    note = source(s, "말풍선은 이해를 돕기 위한 예시 문장입니다.")
    a.add([note], "fade")
    transition(s)
    apply_anim(s, a)
    notes(s, 6)


def s08():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 8, "해법 · 운영", "낮에는 주민센터, 저녁에는 동네 극장")
    a = Anim()
    x0, x1 = ML + 1.0, 7.7
    h0, h1 = 6, 24
    hx = lambda h: x0 + (x1 - x0) * (h - h0) / (h1 - h0)  # noqa: E731
    ticks = []
    for h in range(6, 25, 3):
        ticks.append(t1(s, hx(h) - 0.3, 1.95, 0.6, 0.25, f"{h:02d}", 9.5, K["mute"], FM, align="c"))
        ticks.append(rect(s, hx(h), 2.25, 0.008, 2.25, fill=K["line"]))
    a.add(ticks, "fade", dur=300, gap=0)
    bars = [("평일", 2.55, [(9, 18, "pale", "주민센터", "cobalt"), (18, 22, "yellow", "동네 극장 · 도서관", "ink"),
                          (22, 24, "gray", "무인 보안", "sub")]),
            ("주말", 3.55, [(10, 22, "yellow", "문화 공간으로 종일 개방", "ink")])]
    for lab, y, segs in bars:
        g = [t1(s, ML, y + 0.12, 0.9, 0.4, lab, 13, K["ink"], FX)]
        for a0, a1, c, txt, tc in segs:
            g.append(rect(s, hx(a0), y, hx(a1) - hx(a0), 0.62, fill=K[c]))
            g.append(t1(s, hx(a0) + 0.1, y, hx(a1) - hx(a0) - 0.2, 0.62, txt, 11, K[tc], FE, align="c", anchor="m",
                        spc=-20))
        a.add(g, "wipe-left", dur=700, gap=0)
        a.pause(150)
    pts = [("18시 이후", "문화층만 열고, 행정 공간은 잠근다"),
           ("동선 분리", "야간 전용 출입구 · 엘리베이터"),
           ("22시 이후", "무인 보안 전환 — 공무원 야간근무 없음")]
    for i, (k, v) in enumerate(pts):
        y = 4.75 + i * 0.52
        g = [rect(s, ML, y, x1 - ML, 0.012, fill=K["line"]),
             t1(s, ML, y + 0.12, 1.4, 0.35, k, 12, K["cobalt"], FX, spc=-20),
             t1(s, ML + 1.5, y + 0.12, 5.5, 0.35, v, 12.5, K["ink"], FE, spc=-20)]
        a.add(g, "rise", gap=40)

    x, gnd, w, fh = 9.15, 6.25, 2.6, 0.58
    fl, li, g = building(s, x, gnd, w, fh, ["hall", "hall", "culture", "house", "house", "house"], dark=False,
                         prefix="!!sec")
    lift = rect(s, x + w + 0.08, gnd - 3 * fh + 0.05, 0.16, 3 * fh - 0.05, fill=K["yellow"])
    labs = [t1(s, x - 0.05 - 1.7, gnd - 1 * fh + 0.1, 1.65, 0.35, "1층 무장애 민원", 9.5, K["sub"], FM, align="r"),
            t1(s, x - 0.05 - 1.7, gnd - 3 * fh + 0.1, 1.65, 0.35, "80석 블랙박스", 9.5, K["ink"], FE, align="r"),
            t1(s, x - 0.05 - 1.7, gnd - 3 * fh + 0.32, 1.65, 0.35, "· 북라운지", 9.5, K["ink"], FE, align="r"),
            t1(s, x - 0.05 - 1.7, gnd - 5 * fh + 0.1, 1.65, 0.35, "공공주택", 9.5, K["sub"], FM, align="r"),
            t1(s, x + w + 0.3, gnd - 2 * fh, 0.9, 0.6, "야간\n전용", 9, K["ink"], FE, ls=1.1)]
    a.add([g] + fl + li, "fade", at=600, dur=400, gap=0)
    a.add([lift] + labs, "fade", dur=400, gap=60)
    transition(s)
    apply_anim(s, a)
    notes(s, 7)


def s09():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 9, "계보", "민주당 생활정치의 다음 장")
    a = Anim()
    steps = [("2000", "김대중 정부", "문화예산\n1% 시대"),
             ("2004", "노무현 정부", "창의한국 —\n시민의 문화 참여"),
             ("2019", "문재인 정부", "생활SOC 복합화 —\n국고보조율 10%p 상향"),
             ("2026", "9·7 공급대책 후속", "노후 청사\n복합개발 특별법"),
             ("다음", "동네문화 UP 2.0", "문화 한 층")]
    cw = (MR - ML) / 5
    y0 = 2.6
    base = rect(s, ML, y0, MR - ML, 0.025, fill=K["line"])
    a.add([base], "fade", dur=300)
    for i, (yr, who, what) in enumerate(steps):
        x = ML + i * cw
        last = i == 4
        g = [rect(s, x, y0 - 0.03, 0.12, 0.085, fill=K["yellow"] if last else K["cobalt"]),
             t1(s, x, 1.85, cw - 0.2, 0.7, yr, 30, K["cobalt"], FX, spc=-80)]
        g.append(t1(s, x, 2.85, cw - 0.2, 0.35, who, 12, K["sub"], FE))
        if last:
            g += sticker(s, x, 3.3, what, 18, "yellow", "ink", FX, padx=0.16, pady=0.08)
        else:
            g.append(t1(s, x, 3.3, cw - 0.25, 1.2, what, 16, K["ink"], FX, ls=1.2, spc=-40))
        a.add(g, "rise", gap=40)
        a.pause(80)
    line = rect(s, ML, 5.0, MR - ML, 0.012, fill=K["line"])
    quote = text(s, ML, 5.2, MR - ML, 1.0, [
        P(R("문화기본법 제4조   ", 11, K["cobalt"], FX),
          R("모든 국민은 신체적 조건 등에 관계없이 문화를 향유할 권리를 가진다.", 15, K["ink"], FE, spc=-30)),
        P(R("시설을 짓는 정치에서 저녁을 여는 정치로, 그리고 성과가 없으면 스스로 멈추는 책임 정치로.", 12, K["sub"], FM,
            spc=-20), sb=8)])
    src = source(s, "기획예산처(1999. 9.) · 문화관광부 「창의한국」(2004) · 생활SOC 3개년 계획(2019. 4.) · 국회 의안 2215614 · "
                    "문화기본법 제4조(요지)")
    a.add([line, quote, src], "fade", dur=500)
    transition(s)
    apply_anim(s, a)
    notes(s, 8)


def s10():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 10, "근거", "이미 된 일입니다 — 서울에서, 그리고 세계에서")
    a = Anim()
    pw = 5.55
    panel = rect(s, ML, 1.85, pw, 4.55, fill=K["pale"])
    lt = text(s, ML + 0.35, 2.1, pw - 0.7, 4.2, [
        P(R("국내 선례", 11, K["cobalt"], FX)),
        P(R("강동구 천호3동\n공공복합청사", 26, K["ink"], FX, spc=-80), sb=6, ls=1.1),
        P(R("노후 주민센터 부지를 강동구와 LH가 함께 개발해, 주민센터와 행복주택을 한 건물에 넣었다.", 12, K["sub"], FR,
            spc=-20), sb=10, ls=1.45),
    ])
    stats = [("2024. 12.", "개청"), ("14층", "지하 5층 · 지상 14층"), ("구 + LH", "공동 개발")]
    sg = []
    for i, (big, cap) in enumerate(stats):
        x = ML + 0.35 + i * 1.65
        sg.append(t1(s, x, 4.95, 1.6, 0.5, big, 19, K["cobalt"], FX, spc=-50))
        sg.append(t1(s, x, 5.45, 1.6, 0.6, cap, 9.5, K["sub"], FM, ls=1.25))
    a.add([panel], "fade", dur=400)
    a.add([lt], "rise")
    a.add(sg, "rise", gap=60)

    rx = ML + pw + 0.45
    rw = MR - rx
    img = picture(s, ASSET("toshima.jpg"), rx, 1.85, rw, 2.2, name="!!photo")
    cr = t1(s, rx, 4.1, rw, 0.22, "도시마구 신청사(2015) · 사진 architizer.com", 8, K["mute"], FR)
    a.add([img, cr], "fade", dur=600)
    cases = [("도쿄 도시마구", "옛 청사 터를 76년간 빌려주고 받은 돈으로 새 청사. 옛 터에는 극장 8개 문화거점(2020)."),
             ("파리", "2021년부터 학교 운동장을 토요일에 주민에게 개방. '15분 도시' 정책의 하나.")]
    cwid = (rw - 0.3) / 2
    for i, (h, b) in enumerate(cases):
        x = rx + i * (cwid + 0.3)
        g = [rect(s, x, 4.5, cwid, 0.012, fill=K["line"]),
             t1(s, x, 4.62, cwid, 0.35, h, 13.5, K["ink"], FX, spc=-30),
             t1(s, x, 5.0, cwid, 1.4, b, 10.5, K["sub"], FR, ls=1.45, spc=-20)]
        a.add(g, "rise", gap=50)
    hl = sticker(s, ML, 6.52, "건물은 이미 합칠 수 있습니다. 남은 것은 문화를 의무로 넣는 일입니다", 13, "yellow", "ink", FE)
    a.add(hl, "wipe-left", dur=600, gap=0)
    transition(s)
    apply_anim(s, a)
    notes(s, 9)


def s11():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 11, "실행 · 국회", "국회와 정부가 움직일 세 개의 레버")
    a = Anim()
    cols = [("01", "입법", "시행령 · 추진계획에\n최소 기준",
             "생활문화시설 연면적 10% 또는 한 개 층, 22시 운영계획 제출, 무장애 동선을 사업계획 요건으로 둔다.",
             "국토위·문체위 정책질의, 시행령 의견 제출"),
            ("02", "예산", "문화층을 넣으면\n국비 가산",
             "생활SOC 복합화 때 국고보조율을 10%p 올린 선례를 문화층 사업에 적용한다. 운영비는 기존 예산 재배치부터.",
             "예산안 심사 때 가산 근거 반영 요구"),
            ("03", "시범", "지역구 1호,\n공사 없이 내년부터",
             "노후 주민센터 한 곳을 2027년 저녁 개방 시범으로 지정한다. 결과는 복합개발 대상지 선정에 반영한다.",
             "구청과 시범 협약, 1호 후보지 추천")]
    cw = (MR - ML - 0.8) / 3
    for i, (no, lab, head, body, act) in enumerate(cols):
        x = ML + i * (cw + 0.4)
        g = [rect(s, x, 1.95, cw, 0.03, fill=K["cobalt"]),
             text(s, x, 2.12, cw, 0.4, [P(R(no + "  ", 12, K["mute"], FX), R(lab, 15, K["cobalt"], FX))]),
             t1(s, x, 2.62, cw, 1.0, head, 20, K["ink"], FX, ls=1.15, spc=-60),
             t1(s, x, 3.75, cw - 0.1, 1.5, body, 11.5, K["sub"], FR, ls=1.5, spc=-20),
             t1(s, x, 5.42, cw, 0.3, "의원실 액션", 10, K["mute"], FE)]
        g += sticker(s, x, 5.72, act, 11.5, "pale", "cobalt", FE)
        a.add(g, "rise", at=200 + i * 380, gap=50)
    transition(s)
    apply_anim(s, a)
    notes(s, 10)


def s12():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 12, "실행 · 로드맵", "공사는 몇 년, 저녁은 내년부터")
    a = Anim()
    y = 1.95
    gw = 0.95
    bw = (MR - ML - 2 * gw) / 3
    stages = [(ML, "2027 상반기", "1단계 저녁 개방", "청사 24곳 · 288회\n5.6억 원(제안, 회당 약 194만 원)", "pale", "cobalt"),
              (ML + bw + gw, "2028~", "2단계 문화층 반영", "게이트 통과 생활권만\n복합개발 대상지에 문화 한 층", "pale", "cobalt"),
              (ML + 2 * (bw + gw), "2029 이후", "3단계 전국 확산", "종합평가 통과 시\n추진계획에 상시 기준화", "pale", "cobalt")]
    for x, when, head, body, bg, fg in stages:
        g = [rect(s, x, y, bw, 1.75, fill=K[bg]),
             t1(s, x + 0.22, y + 0.18, bw - 0.4, 0.3, when, 11, K[fg], FX),
             t1(s, x + 0.22, y + 0.5, bw - 0.4, 0.4, head, 15.5, K["ink"], FX, spc=-40),
             t1(s, x + 0.22, y + 0.95, bw - 0.4, 0.8, body, 10.5, K["sub"], FM, ls=1.35, spc=-20)]
        a.add(g, "rise", gap=40)
        a.pause(120)
    gates = [(ML + bw + gw / 2, "2027. 12.", "외부평가"), (ML + 2 * bw + 1.5 * gw, "2029", "종합평가")]
    for gx, when, lab in gates:
        d = rect(s, gx - 0.3, y + 0.575, 0.6, 0.6, fill=K["yellow"], shape=MSO_SHAPE.DIAMOND)
        gl = t1(s, gx - 0.6, y + 1.85, 1.2, 0.5, f"{when}\n{lab}", 10.5, K["ink"], FX, align="c", ls=1.15)
        a.add([d, gl], "fade", dur=400, gap=0)

    t1(s, ML, 4.45, 6, 0.3, "게이트 통과 기준 — 목표치(제안)", 11, K["cobalt"], FX)
    kpis = [("40%", "생애 첫 참여자 비율", "참여자 다섯 명 중 두 명이 처음 온 시민"),
            ("인구 비중 이상", "장애인 참여 비율", "생활권 등록장애인 비중보다 높게"),
            ("64.5% ↓", "장애인 1년 무관람", "시범 생활권에서 같은 문항으로 추적")]
    kw = (MR - ML) / 3
    for i, (big, lab, cap) in enumerate(kpis):
        x = ML + i * kw
        g = [rect(s, x, 4.85, kw - 0.3, 0.012, fill=K["line"]),
             t1(s, x, 4.95, kw - 0.3, 0.55, big, 24, K["cobalt"], FX, spc=-60),
             t1(s, x, 5.5, kw - 0.3, 0.3, lab, 12, K["ink"], FE),
             t1(s, x, 5.8, kw - 0.3, 0.3, cap, 10, K["sub"], FR)]
        a.add(g, "rise", gap=40)
    band = rect(s, ML, 6.28, MR - ML, 0.45, fill=K["cobalt"])
    bt = text(s, ML + 0.25, 6.28, MR - ML - 0.5, 0.45, [
        P(R("일몰 조항   ", 11, K["yellow"], FX),
          R("기준에 못 미치면 확대 없이 종료합니다. 1단계 운영비는 신규 사업이 아니라 기존 사업예산 재배치.", 12,
            K["white"], FE, spc=-20))], anchor="m")
    a.add([band, bt], "fade", dur=500, gap=0)
    transition(s)
    apply_anim(s, a)
    notes(s, 11)


def s13():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 13, "민주청년의 역할", "평가해 본 세대가, 끝까지 검증합니다")
    a = Anim()
    cx, cy, rr = 3.85, 4.15, 1.6
    core = circle(s, cx, cy, 1.75, fill="cobalt")
    ct = text(s, cx - 0.85, cy - 0.45, 1.7, 0.9, [P(R("청년", 13, K["yellow"], FX), align="c"),
                                                 P(R("감사단", 19, K["white"], FX, spc=-40), align="c")], anchor="m")
    a.add([core, ct], "rise", dur=600)
    pos = [(cx, cy - rr - 0.35, "설계", "정책 제안"), (cx + rr + 0.85, cy, "운영", "시범 24곳"),
           (cx, cy + rr + 0.35, "감사", "분기 현장 점검"), (cx - rr - 0.85, cy, "공개", "숫자 리포트")]
    for i, (px, py, lab, sub) in enumerate(pos):
        n = circle(s, px, py, 1.12, fill="pale", line="cobalt", lw=1.5)
        nt = text(s, px - 0.56, py - 0.35, 1.12, 0.7, [P(R(lab, 14, K["cobalt"], FX), align="c"),
                                                       P(R(sub, 8.5, K["sub"], FM), align="c", sb=1)], anchor="m")
        nx, ny = pos[(i + 1) % 4][:2]
        dx, dy = nx - px, ny - py
        dist = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / dist, dy / dist
        ar = arrow(s, px + ux * 0.66, py + uy * 0.66, nx - ux * 0.66, ny - uy * 0.66, "cobalt", 1.5)
        a.add([n, nt], "rise", gap=40)
        a.add([ar], "fade", dur=300)
    rx = 7.6
    items = [("시범 청사마다 청년 감사단", "이용자 인터뷰와 현장 점검. 심사하는 사람이 아니라 끝까지 보는 사람."),
             ("분기 공개 리포트", "생애 첫 참여자, 장애인 참여 숫자를 그대로 공개한다."),
             ("기준 미달 시 일몰 권고", "숫자가 안 나오면, 우리가 먼저 멈추자고 말한다.")]
    for i, (h, b) in enumerate(items):
        y = 2.0 + i * 1.32
        g = [rect(s, rx, y, MR - rx, 0.012, fill=K["line"]),
             t1(s, rx, y + 0.15, 0.6, 0.6, f"{i + 1}", 26, K["cobalt"], FX),
             t1(s, rx + 0.55, y + 0.18, MR - rx - 0.55, 0.4, h, 16, K["ink"], FX, spc=-40),
             t1(s, rx + 0.55, y + 0.6, MR - rx - 0.55, 0.6, b, 11, K["sub"], FR, ls=1.4, spc=-20)]
        a.add(g, "rise", gap=40)
    hl = sticker(s, rx, 6.08, "서울시 시민공약평가단에서 배운 방식 그대로", 12, "yellow", "ink", FE)
    a.add(hl, "wipe-left", dur=500, gap=0)
    transition(s)
    apply_anim(s, a)
    notes(s, 12)


def s14():
    s = prs.slides.add_slide(BLANK)
    bg_solid(s, K["cobalt"])
    a = Anim()
    t1(s, ML, 0.52, 9, 0.3, "더불어민주당 생활권 문화기본권 프로젝트", 11, K["yellow"], FE, name="!!kicker")
    flag(s, MR - 0.48, 0.5)
    t1(s, MR - 2.4, 0.62, 2.4, 0.3, "더불어민주당", 11, K["white"], FX, align="r", spc=-20, name="!!party")
    head = t1(s, ML - 0.04, 1.7, 8, 2.3, "층을 올리면,\n동네가 켜집니다", 58, K["white"], FX, spc=-160, ls=1.08,
              name="!!title")
    slogan = sticker(s, ML, 4.2, SUBTITLE, 22, "yellow", "ink", FX, padx=0.2, pady=0.08, name="!!headline")
    pledge = text(s, ML, 5.1, 7.6, 0.9, [
        P(R("청사를 다시 지을 때 문화도 한 층 올려, 시민의 문화기본권을 동네에서 완성하겠습니다.", 14.5, K["white"], FS,
            spc=-30)),
        P(R("국회 입법과 지역구 시범으로 증명하는 유능한 민주당의 생활정치", 11.5, "CFE6FF", FM), sb=5)])
    x, gnd, w, fh = 9.05, 6.15, 3.1, 0.6
    fl, li, g = building(s, x, gnd, w, fh, ["lit", "lit", "culture", "lit", "lit", "lit", "lit"])
    thanks = text(s, ML, 6.5, 6, 0.4, [P(R("감사합니다   ", 13, K["white"], FE), R(SPEAKER, 16, K["yellow"], FX))],
                  name="!!sign")
    a.add([head], "rise", dur=800)
    a.add(slogan, "wipe-left", dur=600, gap=0)
    a.add([pledge], "rise")
    a.add(li, "fade", at=900, dur=300, gap=18)
    a.add([thanks], "fade", dur=600)
    transition(s, "morph", 1100)
    apply_anim(s, a)
    notes(s, 13)


def s15():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 15, "부록", "출처")
    left = [
        ("국회 의안정보시스템", "도심 내 주택공급을 위한 노후 공공청사 등 복합개발 특별법안(의안 2215614), 2026. 8. 20. 본회의 수정가결"),
        ("국토교통부", "주택공급 확대방안(2025. 9. 7.) · 6개 법률 국회 통과 보도(2026. 8. 21.)"),
        ("재정경제부", "2027년도 국유재산종합계획, 제29차 국유재산정책심의위원회(2026. 8. 20.)"),
        ("건축공간연구원", "auri brief 「노후 공공청사 복합개발을 통한 도심 주택 공급 방안」(2025. 9. 10.)"),
        ("서울문화재단", "2024 서울시민 문화향유 실태조사(2025. 6. 발표)"),
    ]
    right = [
        ("강동구", "천호3동 공공복합청사 개청 보도자료(2024. 12.)"),
        ("관계부처 합동", "생활SOC 3개년 계획(2019. 4. 15.)"),
        ("기획예산처", "2000년 예산안 문화예산 발표(1999. 9.)"),
        ("도시마구 · 파리시", "신청사 이전(2015. 5.) · 하레자 이케부쿠로(2020. 7.) · 학교 운동장 토요 개방(2021. 1.~)"),
        ("제안치 표기", "10% 또는 한 개 층, 22시, 생애 첫 참여 40%, 5.6억 원은 정책 제안치이며 통계 확정값이 아님"),
    ]
    cw = (MR - ML - 0.5) / 2
    for col, items in enumerate((left, right)):
        x = ML + col * (cw + 0.5)
        for i, (k, v) in enumerate(items):
            y = 1.9 + i * 0.9
            rect(s, x, y, cw, 0.012, fill=K["line"])
            t1(s, x, y + 0.12, cw, 0.3, k, 11.5, K["cobalt"], FX)
            t1(s, x, y + 0.42, cw, 0.45, v, 10, K["sub"], FR, ls=1.35, spc=-20)
    transition(s, "fade", 600)
    notes(s, 14)


def main():
    for fn in (s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15):
        fn()
    prs.core_properties.title = "동네문화 UP 2.0 — 청사를 다시 지을 때, 문화도 한 층"
    prs.core_properties.author = SPEAKER
    prs.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
