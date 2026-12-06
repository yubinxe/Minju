# -*- coding: utf-8 -*-
"""민주 스카이(v2) 스타일 시안 — 다음 작업부터 쓰는 밝은 톤의 기준 장표 5장.

python3 presentation/src/build_style_frames.py → presentation/style-frames/민주스카이_스타일시안.pptx
"""
import os
import sys

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build_deck as bd  # noqa: E402  (도형·텍스트·애니메이션 헬퍼 재사용)
from build_deck import Anim, P, R, apply_anim, rect, t1, text, transition  # noqa: E402
from content import DATE, SPEAKER  # noqa: E402

OUT_DIR = os.path.join(ROOT, "style-frames")
OUT = os.environ.get("OUT") or os.path.join(OUT_DIR, "민주스카이_스타일시안.pptx")

# ── 민주 스카이 팔레트 ────────────────────────────────────────────────
K = dict(
    cobalt="0A5FE0",   # 주 색. 밝은 민주 블루 — 네이비 대신
    sky="2EA8FF",      # 면·그라데이션 끝
    skylite="BFE3FF",
    pale="EAF5FF",     # 옅은 패널
    white="FFFFFF",
    ink="141B2D",      # 본문 글자 전용(면으로 쓰지 않음)
    sub="4B5565",
    mute="8A93A3",
    line="DCE6F2",
    yellow="FFD43B",   # 하이라이트 스티커
    coral="FF5A4E",    # 문제·경고 수치 전용
    purple="7A3FD6",   # PI 삼색 깃발(근사값)
    green="18B26B",    # PI 삼색 깃발(근사값)
    gray="F2F4F7",
)
# 서체 — 나눔스퀘어 네오(네이버, OFL). Pretendard 사용 금지
# 비교용 대안: FONTSET=mix|line (LINE Seed Sans KR)
FONTSETS = {
    "neo": ("NanumSquare Neo Heavy", "NanumSquare Neo ExtraBold", "NanumSquare Neo Bold",
            "NanumSquare Neo Bold", "NanumSquare Neo Regular", "NanumSquare Neo Regular"),
    "mix": ("LINE Seed Sans KR Bold", "LINE Seed Sans KR Bold", "NanumSquare Neo Bold",
            "NanumSquare Neo Bold", "NanumSquare Neo Regular", "NanumSquare Neo Regular"),
    "line": ("LINE Seed Sans KR Bold", "LINE Seed Sans KR Bold", "LINE Seed Sans KR Bold",
             "LINE Seed Sans KR Bold", "LINE Seed Sans KR Regular", "LINE Seed Sans KR Regular"),
}
FX, FE, FB, FS, FM, FR = FONTSETS[os.environ.get("FONTSET", "neo")]
W, H, ML, MR = 13.333, 7.5, 0.65, 12.68
EVENT_SHORT = "2026 민주청년지도자 양성과정"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]


def rgb(h):
    return RGBColor.from_string(h)


def bg_solid(s, c):
    f = s.background.fill
    f.solid()
    f.fore_color.rgb = rgb(c)


def bg_grad(s, c1, c2, angle=315):
    f = s.background.fill
    f.gradient()
    f.gradient_angle = angle
    st = f.gradient_stops
    st[0].color.rgb, st[0].position = rgb(c1), 0.0
    st[1].color.rgb, st[1].position = rgb(c2), 1.0


def flag(s, x, y, seg=0.16, h=0.05, prefix="!!flag"):
    """PI 삼색 깃발 인용(파랑·보라·초록). 공식 값 확인 전 근사색."""
    return [rect(s, x + i * seg, y, seg, h, fill=K[c], name=f"{prefix}{i}")
            for i, c in enumerate(("cobalt", "purple", "green"))]


FONT_FILES = {
    "NanumSquare Neo Light": "NanumSquareNeo-aLt.ttf",
    "NanumSquare Neo Regular": "NanumSquareNeo-bRg.ttf",
    "NanumSquare Neo Bold": "NanumSquareNeo-cBd.ttf",
    "NanumSquare Neo ExtraBold": "NanumSquareNeo-dEb.ttf",
    "NanumSquare Neo Heavy": "NanumSquareNeo-eHv.ttf",
}


def text_width(txt, size, face, spc=0):
    """실제 서체 파일로 글자 폭(인치)을 잰다. spc는 1/100pt 단위 자간."""
    from PIL import ImageFont
    path = os.path.join(ROOT, "fonts", FONT_FILES.get(face, "NanumSquareNeo-dEb.ttf"))
    f = ImageFont.truetype(path, 1000)
    return (f.getlength(txt) / 1000 * size + spc / 100 * len(txt)) / 72


def sticker(s, x, y, txt, size=14, fill="yellow", color="ink", face=FE, padx=0.16, pady=0.07, w=None, name=None):
    """형광펜 스티커 — 글자 폭에 맞춘 단색 띠 위에 굵은 글자."""
    est = w or (text_width(txt, size, face, -20) + padx * 2 + 0.06)
    hh = size / 72 * 1.45 + pady * 2
    r = rect(s, x, y, est, hh, fill=K[fill], name=name)
    t = t1(s, x + padx, y, est - padx * 2, hh, txt, size, K[color], face, bold=False, anchor="m", spc=-20)
    return [r, t]


def arrow(s, x1, y1, x2, y2, color="cobalt", w=1.75):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(K[color])
    c.line.width = Pt(w)
    ln = c.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")
    st = c._element.find(qn("p:style"))
    if st is not None:
        c._element.remove(st)
    return c


def circle(s, cx, cy, d, fill=None, line=None, lw=1.5, name=None):
    return rect(s, cx - d / 2, cy - d / 2, d, d, fill=fill and K[fill], line=line and K[line], lw=lw,
                shape=MSO_SHAPE.OVAL, name=name)


def person(s, x, y, filled, color="cobalt", scale=1.0):
    """사람 픽토그램(머리 + 몸통). 비어 있으면 옅은 면."""
    c = K[color] if filled else K["skylite"]
    hd = 0.2 * scale
    head = rect(s, x + (0.36 * scale - hd) / 2, y, hd, hd, fill=c, shape=MSO_SHAPE.OVAL)
    body = rect(s, x, y + hd + 0.04 * scale, 0.36 * scale, 0.38 * scale, fill=c, shape=MSO_SHAPE.ROUND_2_SAME_RECTANGLE)
    try:
        body.adjustments[0] = 0.5
    except Exception:
        pass
    return [head, body]


def bubble(s, x, y, w, h, txt, tail=(-0.3, 0.85), fill="white", line="cobalt", color="ink", size=13):
    b = rect(s, x, y, w, h, fill=K[fill], line=line and K[line], lw=1.5, shape=MSO_SHAPE.ROUNDED_RECTANGULAR_CALLOUT)
    b.adjustments[0], b.adjustments[1] = tail
    b.adjustments[2] = 0.35
    t = t1(s, x + 0.15, y, w - 0.3, h, txt, size, K[color], FE, align="c", anchor="m", spc=-30)
    return [b, t]


def chrome(s, no, kicker, title, dark=False):
    fg = K["white"] if dark else K["ink"]
    meta = "D9ECFF" if dark else K["mute"]
    if not dark:
        bg_solid(s, K["white"])
    kk = t1(s, ML, 0.52, 8, 0.3, kicker, 11, K["yellow"] if dark else K["cobalt"], FE, spc=10, name="!!kicker")
    tt = t1(s, ML, 0.86, 11, 0.7, title, 28, fg, FE, spc=-60, name="!!title")
    flag(s, MR - 0.48, 0.5)
    t1(s, MR - 2.4, 0.62, 2.4, 0.3, "더불어민주당", 11, K["white"] if dark else K["cobalt"], FX, align="r",
       spc=-20, name="!!party")
    t1(s, ML, 7.0, 1, 0.25, f"{no}", 9, meta, FM, name="!!pageno")
    text(s, MR - 5, 6.98, 5, 0.3, [P(R(EVENT_SHORT + "   ", 9, meta, FM),
                                    R(SPEAKER, 12, K["white"] if dark else K["cobalt"], FX, spc=-20), align="r")],
         name="!!sign")
    return kk, tt


# ════════════════════════════════════════════════════════════════════
def f1_cover():
    s = prs.slides.add_slide(BLANK)
    bg_grad(s, K["cobalt"], K["sky"], 330)
    a = Anim()
    top = [*flag(s, ML, 0.62, seg=0.2, h=0.06),
           t1(s, ML + 0.8, 0.5, 9, 0.3, "더불어민주당 민주연구원 · 2026 민주청년지도자 양성과정 정책발표회", 10.5,
              "E3F1FF", FM, name="!!kicker")]
    tag = sticker(s, ML, 1.95, "생활권 문화기본권 정책제안", 13, "white", "cobalt", FE)
    title = t1(s, ML - 0.06, 2.4, 8, 1.6, "동네문화 UP", 88, K["white"], FX, spc=-250, name="!!title")
    hl = sticker(s, ML, 4.05, "층을 올리면, 동네가 켜집니다", 26, "yellow", "ink", FE, padx=0.2, pady=0.09,
                 name="!!headline")
    desc = t1(s, ML, 4.95, 8, 0.4, "노후 동주민센터 수직 증축 · 생활권 복합문화센터 확충", 14, "E3F1FF", FS)
    who = text(s, ML, 6.35, 7, 0.6, [P(R("발표  ", 11, "CFE6FF", FM), R(SPEAKER, 18, K["white"], FX, spc=-30)),
                                    P(R("서울시 시민공약평가단 · 서초청년네트워크 9기 부위원장", 10, "CFE6FF", FR), sb=3)],
               name="!!sign")
    dt = t1(s, MR - 2.5, 6.6, 2.5, 0.3, DATE, 12, K["white"], FE, align="r", spc=20, name="!!pageno")

    # 건물: 기존 3개 층은 흰 선, 증축 2개 층은 흰 면 + 노란 창
    x, gnd, w, fh = 8.95, 6.2, 3.2, 0.62
    floors, wins = [], []
    for i in range(5):
        y = gnd - (i + 1) * fh + 0.06
        new = i >= 3
        f = rect(s, x, y, w, fh - 0.06, fill=K["white"] if new else None, line=None if new else K["white"], lw=1.75,
                 name=f"!!fl{i + 1}")
        floors.append(f)
        for k in range(5):
            wx = x + 0.28 + k * 0.58
            win = rect(s, wx, y + 0.17, 0.36, fh - 0.4, fill=K["yellow"] if new else None,
                       line=None if new else "D9ECFF", lw=1.0)
            wins.append(win)
    ground = rect(s, x - 0.7, gnd, w + 1.4, 0.03, fill=K["white"], name="!!ground")
    up = sticker(s, x + w + 0.15, gnd - 5 * fh + 0.12, "+2층", 12, "yellow", "ink", FX, w=0.72)

    a.add(top, "fade", dur=600, gap=0)
    a.add([ground], "wipe-left", at=200, dur=600)
    a.add(floors[:3] + wins[:15], "fade", dur=500, gap=0)
    a.add([floors[3], floors[4]], "wipe-up", dur=500, gap=200)
    a.add(wins[15:] + up, "fade", dur=400, gap=0)
    a.add(tag, "rise", at=300, gap=40)
    a.add([title], "rise", at=420, dur=800)
    a.add(hl, "wipe-left", at=1000, dur=600, gap=0)
    a.add([desc], "rise", at=1300)
    a.add([who, dt], "fade", at=1600, dur=600)
    transition(s, "fade", 800)
    apply_anim(s, a)


# ════════════════════════════════════════════════════════════════════
def f2_people():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 2, "진단 · 사람", "가고 싶은 열다섯 분 중, 실제로 가신 분은 한 분")
    a = Anim()
    rows = [
        ("일반 시민", "가고 싶다 49.9%  →  실제로 갔다 18.1%", 5, "cobalt", "3명 중 1명", 2.05),
        ("장애인 시민", "가고 싶다 35.2%  →  실제로 갔다 2.4%", 1, "coral", "15명 중 1명", 4.05),
    ]
    for lab, cap, filled, color, big, y in rows:
        head = text(s, ML, y, 9, 0.4, [P(R(lab + "   ", 15, K["ink"], FE, spc=-20), R(cap, 11.5, K["sub"], FM))])
        ppl = []
        for k in range(15):
            ppl += person(s, ML + k * 0.6, y + 0.55, k < filled, color)
        stat = text(s, 9.95, y + 0.4, 2.8, 1.1, [P(R(big, 34, K[color], FX, spc=-80)),
                                                 P(R("가고 싶은 사람 중 실제 참여", 10, K["mute"], FM), sb=2)])
        a.add([head], "fade", dur=400)
        a.add(ppl, "fade", dur=250, gap=35)
        a.add([stat], "rise", dur=600)
        a.pause(120)
    line = rect(s, ML, 5.9, MR - ML, 0.012, fill=K["line"])
    hl = sticker(s, ML, 6.08, "마음이 없는 게 아니라, 갈 곳과 갈 시간이 없는 겁니다", 15, "yellow", "ink", FE)
    src = t1(s, 8.0, 6.15, MR - 8.0, 0.3, "서울문화재단 「2024 서울시민 문화향유 실태조사」", 9, K["mute"], FR, align="r")
    a.add([line, src], "fade", dur=400)
    a.add(hl, "wipe-left", dur=600, gap=0)
    transition(s)
    apply_anim(s, a)


# ════════════════════════════════════════════════════════════════════
def f3_flow():
    s = prs.slides.add_slide(BLANK)
    chrome(s, 3, "해법 · 운영", "주민센터 하나에, 세 사람의 저녁이 걸려 있다")
    a = Anim()
    cx, cy = 6.55, 4.25
    core = circle(s, cx, cy, 2.3, fill="cobalt")
    core_t = text(s, cx - 1.1, cy - 0.6, 2.2, 1.2, [P(R("동주민센터", 17, K["white"], FE, spc=-30), align="c"),
                                                    P(R("+2개 층", 26, K["yellow"], FX, spc=-60), align="c", sb=2)],
                  anchor="m")
    nodes = [
        ((2.0, 4.25), "퇴근한\n직장인", "22시 북라운지", "퇴근하면 갈 데가 없어요", (0.65, 2.15, 3.0), (-0.05, 1.55)),
        ((11.2, 2.85), "지역\n예술인", "80석 무대 · 공정 출연료", "설 무대가 없어요", (7.95, 1.85, 2.4), (0.62, 0.55)),
        ((11.2, 5.6), "휠체어\n이용 주민", "단차 0mm · 전화 예약", "계단 앞에서 돌아서요", (7.6, 6.08, 2.75), (0.57, -0.85)),
    ]
    a.add([core, core_t], "rise", dur=700, gap=80)
    for (nx, ny), who, via, voice, (bx, by, bw), tail in nodes:
        n = circle(s, nx, ny, 1.45, fill="pale", line="cobalt", lw=1.5)
        nt = t1(s, nx - 0.7, ny - 0.5, 1.4, 1.0, who, 13, K["cobalt"], FE, align="c", anchor="m", ls=1.15, spc=-30)
        # 화살표: 사람 → 주민센터
        dx, dy = cx - nx, cy - ny
        dist = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / dist, dy / dist
        ar = arrow(s, nx + ux * 0.8, ny + uy * 0.8, cx - ux * 1.22, cy - uy * 1.22)
        mx, my = (nx + cx) / 2, (ny + cy) / 2
        lb = sticker(s, mx - 0.95, my - 0.2, via, 10.5, "yellow", "ink", FE, w=1.95)
        bb = bubble(s, bx, by, bw, 0.62, voice, tail=tail)
        a.add([n, nt], "rise", gap=60)
        a.add([ar], "fade", dur=400)
        a.add(lb, "fade", dur=300, gap=0)
        a.add(bb, "rise", dur=500, gap=0)
    note = t1(s, ML, 6.62, 6, 0.25, "말풍선은 이해를 돕기 위한 예시 문장입니다.", 9, K["mute"], FR)
    a.add([note], "fade")
    transition(s)
    apply_anim(s, a)


# ════════════════════════════════════════════════════════════════════
def f4_split():
    s = prs.slides.add_slide(BLANK)
    bg_solid(s, K["white"])
    a = Anim()
    half = W / 2
    left = rect(s, 0, 0, half, H, fill=K["gray"])
    right = rect(s, half, 0, half, H, fill=K["cobalt"], name="!!panel")
    kk = t1(s, ML, 0.52, 6, 0.3, "진단 → 해법", 11, K["cobalt"], FE, name="!!kicker")
    flag(s, MR - 0.48, 0.5)
    t1(s, MR - 2.4, 0.62, 2.4, 0.3, "더불어민주당", 11, K["white"], FX, align="r", spc=-20, name="!!party")
    lh = text(s, ML, 1.25, 5.6, 1.3, [P(R("지금", 13, K["mute"], FE)),
                                      P(R("18시면 불이 꺼진다", 30, K["ink"], FX, spc=-80), sb=4)])
    rh = text(s, half + 0.75, 1.25, 5.6, 1.3, [P(R("동네문화 UP 이후", 13, K["yellow"], FE)),
                                               P(R("22시까지 동네가 켜진다", 30, K["white"], FX, spc=-80), sb=4)])
    rows = [
        ("공간", "문화회관 지을 땅이 없다", "주민센터 위 2개 층으로 도보 15분 거점"),
        ("시간", "저녁 6시 청사 소등", "평일 22시 · 주말 개방"),
        ("성과", "같은 사람도 매번 새로 세는 연인원", "생애 첫 참여자 40%로 검증"),
    ]
    a.add([lh], "rise")
    a.add([right], "wipe-left", at=200, dur=700)
    a.add([rh], "rise")
    for i, (lab, b, f) in enumerate(rows):
        y = 3.0 + i * 1.18
        g = [
            rect(s, ML, y, half - ML - 0.75, 0.012, fill=K["line"]),
            rect(s, half + 0.75, y, half - 0.75 - (W - MR), 0.012, fill="3D82EA"),
            t1(s, ML, y + 0.22, 1.0, 0.4, lab, 11, K["mute"], FE),
            t1(s, ML + 1.0, y + 0.18, 4.9, 0.8, b, 17, K["sub"], FS, spc=-30),
            t1(s, half + 0.75, y + 0.22, 1.0, 0.4, lab, 11, "BFE0FF", FE),
            t1(s, half + 1.75, y + 0.18, 4.4, 0.8, f, 17, K["white"], FE, spc=-30),
        ]
        a.add(g, "rise", at=900 + i * 300, gap=40)
    badge = circle(s, half, 4.2, 0.95, fill="yellow", name="!!badge")
    badge_t = t1(s, half - 0.47, 3.73, 0.94, 0.94, "UP", 20, K["ink"], FX, align="c", anchor="m", spc=-40)
    a.add([badge, badge_t], "fade", dur=500, gap=0)
    t1(s, ML, 7.0, 1, 0.25, "4", 9, K["mute"], FM, name="!!pageno")
    text(s, MR - 5, 6.98, 5, 0.3, [P(R(EVENT_SHORT + "   ", 9, "CFE6FF", FM),
                                    R(SPEAKER, 12, K["white"], FX, spc=-20), align="r")], name="!!sign")
    transition(s)
    apply_anim(s, a)


# ════════════════════════════════════════════════════════════════════
def f5_close():
    s = prs.slides.add_slide(BLANK)
    bg_solid(s, K["cobalt"])
    a = Anim()
    kk = t1(s, ML, 0.52, 9, 0.3, "더불어민주당 생활권 문화기본권 프로젝트", 11, K["yellow"], FE, name="!!kicker")
    flag(s, MR - 0.48, 0.5)
    t1(s, MR - 2.4, 0.62, 2.4, 0.3, "더불어민주당", 11, K["white"], FX, align="r", spc=-20, name="!!party")
    head = t1(s, ML - 0.04, 1.75, 8, 2.3, "층을 올리면,\n동네가 켜집니다", 58, K["white"], FX, spc=-160, ls=1.08,
              name="!!title")
    slogan = sticker(s, ML, 4.25, "평가해 본 세대가 설계합니다", 22, "yellow", "ink", FX, padx=0.2, pady=0.08,
                     name="!!headline")
    pledge = text(s, ML, 5.15, 7.4, 0.9, [
        P(R("동주민센터를 한 층 더 올려, 시민의 문화기본권을 실현하겠습니다.", 15, K["white"], FS, spc=-30)),
        P(R("국회 입법과 지역구 시범사업으로 증명하는 유능한 민주당의 생활정치", 11.5, "CFE6FF", FM), sb=5)])
    x, gnd, w, fh = 8.95, 6.2, 3.2, 0.62
    bld = []
    for i in range(5):
        y = gnd - (i + 1) * fh + 0.06
        f = rect(s, x, y, w, fh - 0.06, fill=K["white"], name=f"!!fl{i + 1}")
        bld.append(f)
        for k in range(5):
            bld.append(rect(s, x + 0.28 + k * 0.58, y + 0.17, 0.36, fh - 0.4, fill=K["yellow"]))
    rect(s, x - 0.7, gnd, w + 1.4, 0.03, fill=K["white"], name="!!ground")
    thanks = text(s, ML, 6.55, 6, 0.4, [P(R("감사합니다   ", 13, K["white"], FE), R(SPEAKER, 16, K["yellow"], FX))],
                  name="!!sign")
    a.add([head], "rise", dur=800)
    a.add(slogan, "wipe-left", dur=600, gap=0)
    a.add([pledge], "rise")
    a.add(bld, "fade", at=900, dur=350, gap=25)
    a.add([thanks], "fade", dur=600)
    transition(s, "morph", 1100)
    apply_anim(s, a)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for fn in (f1_cover, f2_people, f3_flow, f4_split, f5_close):
        fn()
    prs.core_properties.title = "민주 스카이 스타일 시안"
    prs.core_properties.author = SPEAKER
    prs.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
