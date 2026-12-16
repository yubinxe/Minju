# -*- coding: utf-8 -*-
"""AI 거버넌스 발제 「8 대 1」 — 민주 스카이 · 나눔스퀘어 네오. 13장(본편 12 + 부록 1).

PARTY=1 python3 presentation/src/build_ai_deck.py → 당 행사용(당 표기·양성과정 꼬리말)
PARTY=0 python3 presentation/src/build_ai_deck.py → 중립(학회·포럼·초당적 자리)
"""
import os
import sys

from pptx.enum.shapes import MSO_SHAPE

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build_style_frames as sf  # noqa: E402
from build_deck import Anim, P, R, apply_anim, rect, t1, text, transition  # noqa: E402
from build_style_frames import (FE, FM, FR, FS, FX, H, K, ML, MR, W, arrow, bg_grad, bg_solid,  # noqa: E402
                                circle, flag, person, sticker, text_width)
import content_ai as C  # noqa: E402

PARTY = os.environ.get("PARTY", "1") == "1"
TAG = "당행사" if PARTY else "중립"
OUT = os.environ.get("OUT") or os.path.join(ROOT, f"8대1_AI거버넌스_발제_{TAG}.pptx")
prs, BLANK = sf.prs, sf.BLANK
FOOT = C.EVENT_PARTY if PARTY else C.EVENT_NEUTRAL


def notes(s, idx):
    title, sec, body, cue, short = C.SCRIPT[idx]
    if PARTY and idx == 2:
        body = body + " " + C.PARTY_LINE
    s.notes_slide.notes_text_frame.text = f"[{title} · 목표 {sec}초]\n\n{body}\n\n— 동작: {cue}\n— 7분 축약: {short}"


def fit(txt, size, face, spc, maxw):
    while size > 18 and text_width(txt, size, face, spc) > maxw:
        size -= 1
    return size


def mark(s, dark=False):
    """오른쪽 위 표기. 당 행사용은 당 깃발 + 워드마크, 중립은 발제 표기만."""
    if PARTY:
        flag(s, MR - 0.48, 0.5)
        t1(s, MR - 2.4, 0.62, 2.4, 0.3, "더불어민주당", 11, K["white"] if dark else K["cobalt"], FX, align="r",
           spc=-20, name="!!party")
    else:
        t1(s, MR - 3.0, 0.62, 3.0, 0.3, "AI 거버넌스 발제", 10.5, "D9ECFF" if dark else K["mute"], FE, align="r",
           name="!!party")


def foot(s, no, dark=False):
    meta = "D9ECFF" if dark else K["mute"]
    t1(s, ML, 7.0, 1, 0.25, f"{no}", 9, meta, FM, name="!!pageno")
    text(s, MR - 5, 6.98, 5, 0.3, [P(R(FOOT + "   ", 9, meta, FM),
                                    R(C.SPEAKER, 12, K["white"] if dark else K["cobalt"], FX, spc=-20), align="r")],
         name="!!sign")


def chrome(s, no, kicker, title):
    bg_solid(s, K["white"])
    t1(s, ML, 0.52, 8, 0.3, kicker, 11, K["cobalt"], FE, spc=10, name="!!kicker")
    size = fit(title, 28, FE, -60, 10.4)
    t1(s, ML, 0.86, 11.2, 0.7, title, size, K["ink"], FE, spc=-60, name="!!title")
    mark(s)
    foot(s, no)


def source(s, txt, y=6.62, x=ML, w=None):
    return t1(s, x, y, w or (MR - x), 0.25, txt, 8.5, K["mute"], FR)


def node(s, x, y, w, h, txt, fill="pale", color="cobalt", size=13, line="cobalt"):
    b = rect(s, x, y, w, h, fill=K[fill], line=line and K[line], lw=1.25)
    t = t1(s, x + 0.1, y, w - 0.2, h, txt, size, K[color], FX, align="c", anchor="m", ls=1.2, spc=-30)
    return [b, t]


# ════════════════════════════════════════════════════════════════════
def s01():
    s = prs.slides.add_slide(BLANK)
    bg_grad(s, K["cobalt"], K["sky"], 330)
    a = Anim()
    kick = ("더불어민주당 민주연구원 · 2026 민주청년지도자 양성과정 정책 발제" if PARTY
            else "정책 발제 · 국회 과학기술·AI 거버넌스")
    top = [t1(s, ML + (0.8 if PARTY else 0), 0.5, 9, 0.3, kick, 10.5, "E3F1FF", FM, name="!!kicker")]
    if PARTY:
        top += flag(s, ML, 0.62, seg=0.2, h=0.06)
    tag = sticker(s, ML, 1.85, "국회 상임위 구조 개혁 제안", 13, "white", "cobalt", FE)
    title = text(s, ML - 0.08, 2.2, 7.5, 1.9, [P(R("8 대 ", 112, K["white"], FX, spc=-300),
                                                R("1", 112, K["yellow"], FX, spc=-300))], name="!!title")
    hl = sticker(s, ML, 4.15, C.SUBTITLE, 25, "yellow", "ink", FE, padx=0.2, pady=0.09, name="!!headline")
    desc = t1(s, ML, 5.05, 7.6, 0.4, "과방위 분리  ·  기술영향 검토서  ·  국회 AI 펠로십", 14, "E3F1FF", FS, spc=-20)
    who = text(s, ML, 6.3, 7, 0.6, [P(R("발제  ", 11, "CFE6FF", FM), R(C.SPEAKER, 18, K["white"], FX, spc=-30)),
                                   P(R(C.SPEAKER_ROLE, 10, "CFE6FF", FR), sb=3)], name="!!sign")
    dt = t1(s, MR - 2.5, 6.62, 2.5, 0.3, C.DATE, 12, K["white"], FE, align="r", spc=20, name="!!pageno")
    ppl = []
    x0, y0, dx, dy = 9.05, 2.0, 1.05, 1.25
    for k in range(9):
        r, c = divmod(k, 3)
        ppl += person(s, x0 + c * dx, y0 + r * dy, True, "yellow" if k == 8 else "white", scale=1.75)
    cap = text(s, x0 - 0.05, 5.85, 3.6, 0.6, [
        P(R("AI·과학기술을 심사하는 상임위", 10.5, "E3F1FF", FS)),
        P(R("언론·방송 출신 8  ·  이공계 1", 10.5, K["white"], FX), sb=2)])
    a.add(top, "fade", dur=600, gap=0)
    a.add(ppl[:16], "fade", at=300, dur=300, gap=35)
    a.add(ppl[16:], "rise", dur=600, gap=0)
    a.add([cap], "fade", dur=400)
    a.add(tag, "rise", at=400, gap=40)
    a.add([title], "rise", at=550, dur=800)
    a.add(hl, "wipe-left", at=1200, dur=600, gap=0)
    a.add([desc], "rise", at=1500)
    a.add([who, dt], "fade", at=1800, dur=600)
    transition(s, "fade", 800)
    apply_anim(s, a)
    notes(s, 0)


def s02():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 2, "한 장 요약", "세 가지를 바꾸면, AI 법안이 멈추지 않습니다")
    a = Anim()
    cols = [("1", "분리", "과방위를\n둘로 나눈다",
             "국회법 제37조 개정. AI·과학기술위원회와 방송통신위원회. 2028년 23대 국회 원 구성부터."),
            ("2", "검토", "AI 법안에\n기술영향 검토서",
             "비용추계서(국회법 제79조의2)처럼 AI·과학기술 법안에 첨부. 심사보고서에 반영 여부를 적는다."),
            ("3", "사람", "청년 이공계를\n국회에 1년씩",
             "박사·현업 엔지니어를 상임위와 의원실에 1년 배치하는 국회 AI 펠로십. 미국은 1973년부터.")]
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
        P(R("원칙   ", 11, K["cobalt"], FX),
          R("특정 정당의 이익이 아니라, 국회의 실력에 관한 제안입니다", 12.5, K["ink"], FE, spc=-20))], anchor="m")
    a.add([band, bt], "fade", dur=500, gap=0)
    transition(s)
    apply_anim(s, a)
    notes(s, 1)


def s03():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 3, "배경", "정부는 AI 체제로 바뀌었습니다. 국회 상임위는 그대로입니다")
    a = Anim()
    y0 = 2.75
    xs = [1.25, 3.55, 5.85, 8.15, 10.45]
    base = rect(s, ML, y0, MR - ML, 0.025, fill=K["line"])
    prog = rect(s, ML, y0, xs[-1] - ML + 0.3, 0.025, fill=K["cobalt"])
    a.add([base], "fade", dur=300)
    a.add([prog], "wipe-left", dur=900)
    pts = [("2004. 9.", "과학기술부총리\n첫 도입", "cobalt"),
           ("2024. 5.", "21대 AI 기본법\n임기 만료 폐기", "coral"),
           ("2024. 12. 26.", "AI 기본법\n국회 통과", "cobalt"),
           ("2025. 9.", "과학기술부총리\n17년 만에 부활", "cobalt"),
           ("2026. 1. 22.", "AI 기본법\n시행", "cobalt")]
    for (d, body, c), x in zip(pts, xs):
        dot = circle(s, x, y0 + 0.012, 0.24, fill=c)
        dd = t1(s, x - 1.1, y0 - 0.62, 2.2, 0.35, d, 14, K[c], FX, align="c", spc=-30)
        bb = t1(s, x - 1.15, y0 + 0.3, 2.3, 1.0, body, 12, K["ink"], FE, align="c", ls=1.3, spc=-30)
        a.add([dot, dd, bb], "rise", gap=40)
    now = sticker(s, 11.25, y0 - 0.21, "국회는 그대로", 12, "yellow", "ink", FX)
    a.add(now, "fade", dur=400, gap=0)
    line = rect(s, ML, 4.55, MR - ML, 0.012, fill=K["line"])
    a.add([line], "fade", dur=300)
    st1 = text(s, ML, 4.75, 5.6, 1.5, [
        P(R("35.3조 원", 38, K["cobalt"], FX, spc=-100)),
        P(R("2026년 정부 R&D 예산(정부안). 과학기술부총리가 심의·조정", 11, K["sub"], FR, spc=-20), sb=4, ls=1.4)])
    st2 = text(s, 6.9, 4.75, 5.8, 1.5, [
        P(R("상임위 1곳", 38, K["coral"], FX, spc=-100)),
        P(R("AI·R&D·정보통신·방송을 한 상임위가 함께 심사", 11, K["sub"], FR, spc=-20), sb=4, ls=1.4)])
    a.add([st1, st2], "rise", gap=250)
    src = source(s, "국가법령정보센터(AI 기본법·시행령) · 뉴시스(2024. 12. 26. / 2025. 9. 30.) · 세계일보(2024. 7.)")
    a.add([src], "fade")
    transition(s)
    apply_anim(s, a)
    notes(s, 2)


def s04():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 4, "진단 · 사람", "AI를 심사하는 19명 가운데, 이공계 전문가는 1명")
    a = Anim()
    w8 = text_width("8", 96, FX, -200)
    wc = text_width(" : ", 70, FX, 0)
    big = text(s, ML, 1.85, 3, 1.6, [P(R("8", 96, K["cobalt"], FX, spc=-200), R(" : ", 70, K["mute"], FX))])
    one = sticker(s, ML + w8 + wc + 0.05, 2.12, "1", 80, "yellow", "ink", FX, padx=0.12, pady=0.0)
    hl1 = one[0]
    sub = text(s, 5.0, 2.1, 7.6, 1.2, [
        P(R("후반기 과방위원 19명", 15, K["ink"], FX, spc=-30)),
        P(R("언론·방송 분야 출신 7명 + 방송통신위원회 부위원장 출신 1명 = 8명", 12, K["sub"], FM, spc=-20), sb=4),
        P(R("기초과학·IT 전문가 1명  ·  전반기에는 20명 중 언론·방송 출신 12명", 12, K["sub"], FM, spc=-20), sb=2)])
    a.add([big] + one, "rise", dur=700, gap=0)
    a.add([sub], "fade", dur=500)
    ppl = []
    for k in range(19):
        c = "cobalt" if k < 8 else ("yellow" if k == 8 else "skylite")
        ppl += person(s, ML + k * 0.62, 3.85, True, c, scale=1.1)
    a.add(ppl, "fade", dur=200, gap=25)
    leg = text(s, ML, 4.9, 11, 0.3, [P(R("■ ", 11, K["cobalt"], FX), R("언론·방송 8     ", 11, K["sub"], FE),
                                     R("■ ", 11, "E5B800", FX), R("기초과학·IT 1     ", 11, K["sub"], FE),
                                     R("■ ", 11, K["skylite"], FX), R("법조·행정·기타 10", 11, K["sub"], FE))])
    a.add([leg], "fade")
    line = rect(s, ML, 5.55, MR - ML, 0.012, fill=K["line"])
    hl = sticker(s, ML, 5.78, "언론인 출신이 문제가 아니라, AI 전문성이 한 명에게 몰린 구조가 문제입니다", 14, "yellow",
                 "ink", FE)
    src = source(s, "한국경제 「후반기 과방위 위원 살펴보니…이공계 전문가 비중 줄었다」(2026. 8. 23.) · 정원은 매체에 따라 19~20명")
    a.add([line, src], "fade", dur=400)
    a.add(hl, "wipe-left", dur=600, gap=0)
    transition(s)
    apply_anim(s, a)
    notes(s, 3)


def s05():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 5, "진단 · 결과", "방송 싸움이 AI 법안을 멈춰 세웁니다")
    a = Anim()
    cols = [("21대 국회", "폐기", "AI 기본법 여야 합의안이 1년 넘게 전체회의에 머물다 임기 만료로 폐기", "세계일보, 2024. 7."),
            ("22대 전반기 첫 3개월", "18 : 0", "회의 18번, 과학기술 법안 논의 0건", "뉴데일리, 2024. 8."),
            ("2026. 8.", "무산", "방송 법안을 떼어 AI 심사를 지키려던 소위 3개 확대안, 반대·법률 문제로 무산", "MTN, 2026. 8. 5.")]
    cw = (MR - ML - 0.8) / 3
    for i, (when, big, body, src) in enumerate(cols):
        x = ML + i * (cw + 0.4)
        g = [rect(s, x, 1.95, cw, 0.03, fill=K["coral"]),
             t1(s, x, 2.15, cw, 0.35, when, 12.5, K["sub"], FE),
             t1(s, x - 0.03, 2.55, cw, 1.2, big, 54, K["coral"], FX, spc=-150),
             t1(s, x, 3.85, cw - 0.1, 1.2, body, 13, K["ink"], FE, ls=1.45, spc=-30),
             t1(s, x, 5.1, cw, 0.3, src, 9, K["mute"], FR)]
        a.add(g, "rise", at=200 + i * 380, gap=50)
    hl = sticker(s, ML, 5.78, "방송을 두고 싸우는 동안, AI 법안이 줄을 섭니다", 15, "yellow", "ink", FE)
    a.add(hl, "wipe-left", dur=600, gap=0)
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
    t1(s, ML, 0.52, 6, 0.3, "진단 → 처방", 11, K["cobalt"], FE, name="!!kicker")
    mark(s, dark=True)
    lh = text(s, ML, 1.25, 5.6, 1.3, [P(R("지금", 13, K["mute"], FE)),
                                      P(R("한 지붕, 한 명", 30, K["ink"], FX, spc=-80), sb=4)])
    rh = text(s, half + 0.75, 1.25, 5.6, 1.3, [P(R("제안 이후", 13, K["yellow"], FE)),
                                               P(R("두 위원회, 상시 전문성", 30, K["white"], FX, spc=-80), sb=4)])
    rows = [("구조", "AI·R&D·방송·통신을 한 상임위가", "AI·과학기술위 / 방송통신위"),
            ("전문성", "이공계 위원 1명", "상임위마다 AI 펠로우 배치"),
            ("심사", "법안마다 감과 공청회에 의존", "기술영향 검토서 + 심사보고서 반영")]
    a.add([lh], "rise")
    a.add([right], "wipe-left", at=200, dur=700)
    a.add([rh], "rise")
    for i, (lab, b, f) in enumerate(rows):
        y = 3.0 + i * 1.18
        g = [rect(s, ML, y, half - ML - 0.75, 0.012, fill=K["line"]),
             rect(s, half + 0.75, y, half - 0.75 - (W - MR), 0.012, fill="3D82EA"),
             t1(s, ML, y + 0.22, 1.0, 0.4, lab, 11, K["mute"], FE),
             t1(s, ML + 1.0, y + 0.18, 4.9, 0.8, b, 16, K["sub"], FS, spc=-30),
             t1(s, half + 0.75, y + 0.22, 1.0, 0.4, lab, 11, "BFE0FF", FE),
             t1(s, half + 1.75, y + 0.18, 4.4, 0.8, f, 16, K["white"], FE, spc=-30)]
        a.add(g, "rise", at=900 + i * 300, gap=40)
    badge = circle(s, half, 4.2, 0.95, fill="yellow", name="!!badge")
    bt = t1(s, half - 0.47, 3.73, 0.94, 0.94, "AI", 20, K["ink"], FX, align="c", anchor="m", spc=-40)
    a.add([badge, bt], "fade", dur=500, gap=0)
    t1(s, ML, 7.0, 1, 0.25, "6", 9, K["mute"], FM, name="!!pageno")
    text(s, MR - 5, 6.98, 5, 0.3, [P(R(FOOT + "   ", 9, "CFE6FF", FM),
                                    R(C.SPEAKER, 12, K["white"], FX, spc=-20), align="r")], name="!!sign")
    transition(s)
    apply_anim(s, a)
    notes(s, 5)


def s07():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 7, "제안 1 · 구조", "과방위를 AI·과학기술위와 방송통신위로 나눕니다")
    a = Anim()
    one = circle(s, 1.95, 3.85, 2.2, fill="gray", line="mute", lw=1.25)
    ot = text(s, 0.95, 3.25, 2.0, 1.2, [P(R("과방위", 18, K["ink"], FX, spc=-40), align="c"),
                                        P(R("과학기술·AI", 10, K["sub"], FM), align="c", sb=4),
                                        P(R("정보통신·방송", 10, K["sub"], FM), align="c")], anchor="m")
    a.add([one, ot], "rise", dur=600, gap=0)
    c1 = circle(s, 5.6, 2.85, 1.9, fill="cobalt")
    c1t = text(s, 4.75, 2.35, 1.7, 1.0, [P(R("AI·과학기술", 14, K["white"], FX, spc=-30), align="c"),
                                         P(R("위원회", 14, K["white"], FX, spc=-30), align="c"),
                                         P(R("과학·AI·R&D·정보통신", 8.5, "D9ECFF", FM), align="c", sb=3)], anchor="m")
    c2 = circle(s, 5.6, 5.0, 1.9, fill="pale", line="cobalt", lw=1.25)
    c2t = text(s, 4.75, 4.5, 1.7, 1.0, [P(R("방송통신", 14, K["cobalt"], FX, spc=-30), align="c"),
                                        P(R("위원회", 14, K["cobalt"], FX, spc=-30), align="c"),
                                        P(R("방송·미디어", 8.5, K["sub"], FM), align="c", sb=3)], anchor="m")
    a1 = arrow(s, 3.1, 3.5, 4.6, 3.0)
    a2 = arrow(s, 3.1, 4.25, 4.6, 4.8)
    a.add([a1, a2], "fade", dur=400, gap=0)
    a.add([c1, c1t], "rise", gap=0)
    a.add([c2, c2t], "rise", gap=0)
    rx = 7.35
    t1(s, rx, 1.85, 5.3, 0.3, "여야 · 업계 모두 같은 문제를 말했습니다", 11.5, K["cobalt"], FX)
    quotes = [("국민의힘 과방위 간사 · 2024. 7.", "\"AI과학기술정보통신위원회로 이름을 바꾸고 … 별도 상임위에서 다뤄야\""),
              ("민주당 과방위원 기자회견 · 2026. 7.", "\"과방위 멈추면 AI도 미래도 늦어져\""),
              ("업계 · 당시 네이버 AI 센터장 · 2024. 6.", "\"과학기술과 방송을 상임위에서 따로 떼어 분리하는 것이 반드시 필요\"")]
    for i, (who, q) in enumerate(quotes):
        y = 2.3 + i * 1.18
        g = [rect(s, rx, y, MR - rx, 0.012, fill=K["line"]),
             t1(s, rx, y + 0.12, MR - rx, 0.3, who, 10, K["sub"], FE),
             t1(s, rx, y + 0.42, MR - rx, 0.75, q, 12.5, K["ink"], FX, ls=1.3, spc=-50)]
        a.add(g, "rise", gap=40)
    hl = sticker(s, rx, 5.95, "국회법 제37조 개정 · 23대 국회 원 구성부터", 13, "yellow", "ink", FE)
    src = source(s, "세계일보(2024. 7.) · 헤럴드경제(2026. 7.) · 한국경제(2026. 8. 23.) — 보도 인용, 직함은 발언 당시")
    a.add(hl, "wipe-left", dur=500, gap=0)
    a.add([src], "fade")
    transition(s)
    apply_anim(s, a)
    notes(s, 6)


def s08():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 8, "제안 2 · 심사", "돈 드는 법안엔 비용추계서, AI 법안엔 기술영향 검토서")
    a = Anim()
    steps = [("AI·과학기술\n법안 발의", "pale", "cobalt"), ("기술영향 검토서\n입법조사처 · 미래연구원", "cobalt", "white"),
             ("상임위\n심사", "pale", "cobalt"), ("심사보고서에\n반영 여부 기재", "yellow", "ink")]
    bw, gap, y = 2.55, 0.5, 2.1
    for i, (txt, fill, color) in enumerate(steps):
        x = ML + i * (bw + gap)
        g = node(s, x, y, bw, 1.15, txt, fill, color, 13, None if fill != "pale" else "cobalt")
        a.add(g, "rise", gap=0)
        if i < 3:
            a.add([arrow(s, x + bw + 0.06, y + 0.575, x + bw + gap - 0.06, y + 0.575)], "fade", dur=250)
    cw = (MR - ML - 0.5) / 2
    blocks = [("국내 선례", "비용추계서", "예산·기금이 드는 의원발의 법안에 첨부(국회법 제79조의2). 국회예산정책처가 담당."),
              ("해외 선례", "미국 OTA → GAO STAA", "의회 기술평가국 1972년 설치, 1995년 폐지. 2019년 회계감사원 과학기술평가팀으로 부활(49명 → 100명 이상).")]
    for i, (k, h, b) in enumerate(blocks):
        x = ML + i * (cw + 0.5)
        g = [rect(s, x, 3.85, cw, 0.012, fill=K["line"]),
             t1(s, x, 3.98, cw, 0.3, k, 10.5, K["cobalt"], FX),
             t1(s, x, 4.3, cw, 0.4, h, 17, K["ink"], FX, spc=-40),
             t1(s, x, 4.78, cw, 0.8, b, 11.5, K["sub"], FR, ls=1.45, spc=-20)]
        a.add(g, "rise", gap=40)
    hl = sticker(s, ML, 5.85, "첨부만 하고 안 읽는 문서가 되지 않도록, '반영 여부'까지 한 묶음", 14, "yellow", "ink", FE)
    src = source(s, "국회예산정책처(비용추계 안내 · 심사 활용도 지적) · 미국 의회조사국 R46327 · AIP FYI(2019)")
    a.add(hl, "wipe-left", dur=500, gap=0)
    a.add([src], "fade")
    transition(s)
    apply_anim(s, a)
    notes(s, 7)


def s09():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 9, "제안 3 · 사람", "청년 이공계 인재를 국회에 1년씩 보냅니다")
    a = Anim()
    pw = 5.2
    panel = rect(s, ML, 1.85, pw, 4.0, fill=K["pale"])
    lt = text(s, ML + 0.35, 2.1, pw - 0.7, 3.6, [
        P(R("해외 선례 · 미국 과학진흥협회(AAAS)", 11, K["cobalt"], FX)),
        P(R("1,000명+", 54, K["cobalt"], FX, spc=-150), sb=8),
        P(R("1973년부터 의원실과 상임위에 1년씩 배치된 과학·공학 펠로", 12.5, K["ink"], FE, spc=-30), sb=4, ls=1.4),
        P(R("최근 AI 정책만 맡는 신속대응 기수를 따로 꾸렸다.", 11.5, K["sub"], FR, spc=-20), sb=10, ls=1.4)])
    a.add([panel], "fade", dur=400)
    a.add([lt], "rise")
    rx = ML + pw + 0.55
    t1(s, rx, 1.85, MR - rx, 0.3, "국회 AI 펠로십 — 설계안(제안)", 11.5, K["cobalt"], FX)
    rows = [("대상", "청년 이공계 박사 · 현업 엔지니어 · AI 연구자"),
            ("배치", "상임위와 의원실에 1년. 정당 무관 배정"),
            ("선발", "국회사무처와 학회 공동 선발, 공개 모집"),
            ("첫해", "AI 분야 시범. 규모는 국회사무처 예산 협의")]
    for i, (k, v) in enumerate(rows):
        y = 2.3 + i * 0.86
        g = [rect(s, rx, y, MR - rx, 0.012, fill=K["line"]),
             t1(s, rx, y + 0.2, 1.0, 0.4, k, 13, K["cobalt"], FX),
             t1(s, rx + 1.0, y + 0.2, MR - rx - 1.0, 0.6, v, 13, K["ink"], FE, spc=-30)]
        a.add(g, "rise", gap=40)
    hl = sticker(s, ML, 6.08, "의원을 바꾸는 건 선거의 몫, 의원 곁의 전문성은 국회가 오늘 바꿀 수 있습니다", 14, "yellow",
                 "ink", FE)
    src = source(s, "AAAS Science & Technology Policy Fellowships(Legislative Branch, AI cohort)", y=6.68)
    a.add(hl, "wipe-left", dur=500, gap=0)
    a.add([src], "fade")
    transition(s)
    apply_anim(s, a)
    notes(s, 8)


def s10():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 10, "로드맵", "마감선은 2028년 5월 30일, 23대 국회 원 구성")
    a = Anim()
    gw = 0.55
    bw = (MR - ML - 2 * gw) / 3
    y = 1.95
    stages = [("2027 상반기", "국회법 개정안 발의", "제37조 소관 분리, 기술영향 검토서 근거 조항", "pale"),
              ("2027", "두 개의 시범", "국회 AI 펠로십 시범 · AI 법안에 한정한 검토서 시범 첨부", "pale"),
              ("2028. 5. 30.", "두 위원회로 출발", "23대 국회 원 구성 때 AI·과학기술위 / 방송통신위", "yellow")]
    for i, (when, head, body, fill) in enumerate(stages):
        x = ML + i * (bw + gw)
        g = [rect(s, x, y, bw, 1.8, fill=K[fill]),
             t1(s, x + 0.22, y + 0.18, bw - 0.4, 0.3, when, 11.5, K["cobalt"] if fill == "pale" else K["ink"], FX),
             t1(s, x + 0.22, y + 0.52, bw - 0.4, 0.4, head, 17, K["ink"], FX, spc=-40),
             t1(s, x + 0.22, y + 1.0, bw - 0.4, 0.8, body, 11, K["sub"] if fill == "pale" else K["ink"], FM, ls=1.4,
                spc=-20)]
        a.add(g, "rise", gap=40)
        if i < 2:
            a.add([arrow(s, x + bw + 0.06, y + 0.9, x + bw + gw - 0.06, y + 0.9)], "fade", dur=250)
    t1(s, ML, 4.25, 6, 0.3, "무엇으로 확인하나 — 지표(제안)", 11.5, K["cobalt"], FX)
    kpis = [("계류 기간", "AI·과학기술 법안이 상임위에 머문 날 수", "줄어야 한다"),
            ("처리 건수", "AI·과학기술 법안 상임위 의결 건수", "늘어야 한다"),
            ("반영률", "검토서 의견이 심사보고서에 반영된 비율", "공개해야 한다")]
    kw = (MR - ML) / 3
    for i, (big, lab, cap) in enumerate(kpis):
        x = ML + i * kw
        g = [rect(s, x, 4.65, kw - 0.3, 0.012, fill=K["line"]),
             t1(s, x, 4.78, kw - 0.3, 0.55, big, 24, K["cobalt"], FX, spc=-60),
             t1(s, x, 5.38, kw - 0.3, 0.3, lab, 11.5, K["ink"], FE),
             t1(s, x, 5.7, kw - 0.3, 0.3, cap, 10, K["sub"], FR)]
        a.add(g, "rise", gap=40)
    hl = sticker(s, ML, 6.15, "이 시기를 놓치면, 다음 원 구성은 2030년 후반기입니다", 14, "yellow", "ink", FE)
    src = source(s, "22대 국회 임기 2024. 5. 30.~2028. 5. 29.(헌법 제42조). 일정·지표는 제안", y=6.68)
    a.add(hl, "wipe-left", dur=500, gap=0)
    a.add([src], "fade")
    transition(s)
    apply_anim(s, a)
    notes(s, 9)


def s11():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 11, "실행", "누가, 무엇을 하면 되는가")
    a = Anim()
    cols = [("국회의장 · 운영위원회", "국회법 개정", "제37조 상임위 소관 분리와 검토서 근거를 담은 개정안 심사"),
            ("각 당 원내지도부", "원 구성 합의", "23대 원 구성 협상에 '두 위원회' 배치를 처음부터 포함"),
            ("국회사무처", "펠로십 예산 · 선발", "2027 시범 예산 편성, 학회와 공동 공개 선발"),
            ("청년 · 연구자", "지원하고 지켜본다", "펠로십 지원, AI 법안 계류 기간을 분기마다 공개 추적")]
    cw = (MR - ML - 0.9) / 4
    for i, (who, act, body) in enumerate(cols):
        x = ML + i * (cw + 0.3)
        last = i == 3
        g = [rect(s, x, 1.95, cw, 0.03, fill=K["yellow"] if last else K["cobalt"]),
             t1(s, x, 2.15, cw, 0.6, who, 12, K["sub"], FE, ls=1.2),
             t1(s, x, 2.8, cw, 0.9, act, 19, K["ink"], FX, ls=1.15, spc=-50),
             t1(s, x, 3.75, cw - 0.05, 1.5, body, 11.5, K["sub"], FR, ls=1.5, spc=-20)]
        a.add(g, "rise", at=200 + i * 300, gap=40)
    hl = sticker(s, ML, 5.85, "제도를 바꾸는 쪽과 지켜보는 쪽이 함께 있어야, 바뀐 제도가 유지됩니다", 14, "yellow", "ink", FE)
    a.add(hl, "wipe-left", dur=500, gap=0)
    transition(s)
    apply_anim(s, a)
    notes(s, 10)


def s12():
    s = prs.slides.add_slide(BLANK)
    bg_solid(s, K["cobalt"])
    a = Anim()
    t1(s, ML, 0.52, 9, 0.3, "AI 시대의 국회", 11, K["yellow"], FE, name="!!kicker")
    mark(s, dark=True)
    head = t1(s, ML - 0.04, 1.7, 8, 2.3, "AI를 심사하는 국회를,\nAI 시대에 맞게", 52, K["white"], FX, spc=-150, ls=1.1,
              name="!!title")
    slogan = sticker(s, ML, 4.2, "8 대 1을, 함께 바꿉니다", 22, "yellow", "ink", FX, padx=0.2, pady=0.08,
                     name="!!headline")
    pledge = text(s, ML, 5.1, 7.4, 0.9, [
        P(R("과방위 분리 · 기술영향 검토서 · 국회 AI 펠로십", 14.5, K["white"], FS, spc=-30)),
        P(R("특정 정당이 아니라, 국회의 실력에 관한 제안", 11.5, "CFE6FF", FM), sb=5)])
    c1 = circle(s, 9.85, 3.55, 2.1, fill="yellow")
    c1t = t1(s, 8.85, 3.05, 2.0, 1.0, "AI·과학기술\n위원회", 14, K["ink"], FX, align="c", anchor="m", ls=1.15, spc=-30)
    c2 = circle(s, 11.55, 4.75, 1.6, line="white", lw=1.5)
    c2t = t1(s, 10.8, 4.3, 1.5, 0.9, "방송통신\n위원회", 12, K["white"], FX, align="c", anchor="m", ls=1.15, spc=-30)
    thanks = text(s, ML, 6.5, 6, 0.4, [P(R("감사합니다   ", 13, K["white"], FE), R(C.SPEAKER, 16, K["yellow"], FX))],
                  name="!!sign")
    a.add([head], "rise", dur=800)
    a.add(slogan, "wipe-left", dur=600, gap=0)
    a.add([pledge], "rise")
    a.add([c1, c1t], "rise", at=900, gap=0)
    a.add([c2, c2t], "rise", gap=0)
    a.add([thanks], "fade", dur=600)
    transition(s, "morph", 1100)
    apply_anim(s, a)
    notes(s, 11)


def s13():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 13, "부록", "출처")
    left = [("한국경제(2026. 8. 23.)", "후반기 과방위 위원 살펴보니…이공계 전문가 비중 줄었다"),
            ("국가법령정보센터", "인공지능 발전과 신뢰 기반 조성 등에 관한 기본법 · 시행령(대통령령 제36053호)"),
            ("뉴시스", "AI 기본법 국회 통과(2024. 12. 26.) · 과기부총리 17년 만에 부활(2025. 9. 30.)"),
            ("세계일보 · 뉴데일리", "21대 AI 기본법 폐기(2024. 7.) · 3개월 18회 회의, 과학기술법 논의 0(2024. 8.)"),
            ("MTN(2026. 8. 5.)", "과방위 소위 2개에서 3개 확대 추진…반대에 막혀 무산")]
    right = [("SBS Biz · 헤럴드경제(2026. 7.)", "민주당 과방위원 기자회견: 과방위 멈추면 AI도 늦어진다"),
             ("국회예산정책처", "법안 비용추계 안내(국회법 제79조의2) · 비용추계서 심사 활용도 자료"),
             ("미국 의회조사국 R46327 · AIP", "OTA 1972~1995 · GAO STAA 2019"),
             ("AAAS", "Science & Technology Policy Fellowships · AI cohort"),
             ("제안치 표기", "펠로십 규모·일정·지표는 제안이며 비용 추계 전")]
    cw = (MR - ML - 0.5) / 2
    for col, items in enumerate((left, right)):
        x = ML + col * (cw + 0.5)
        for i, (k, v) in enumerate(items):
            y = 1.9 + i * 0.9
            rect(s, x, y, cw, 0.012, fill=K["line"])
            t1(s, x, y + 0.12, cw, 0.3, k, 11.5, K["cobalt"], FX)
            t1(s, x, y + 0.42, cw, 0.45, v, 10, K["sub"], FR, ls=1.35, spc=-20)
    transition(s, "fade", 600)
    notes(s, 12)


def main():
    for fn in (s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13):
        fn()
    prs.core_properties.title = f"{C.TITLE} — {C.SUBTITLE}"
    prs.core_properties.author = C.SPEAKER
    prs.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
