# -*- coding: utf-8 -*-
"""humanlint — 한국어 산출물의 'AI 티'를 잡는 점검기.

python3 tools/humanlint.py <파일 또는 폴더 ...>     # .md .txt .html .py(문자열) .docx .pptx
python3 tools/humanlint.py --strict <...>          # 경고도 실패로 처리(납품 직전)

판정 기준은 docs/HUMAN_TOUCH.md 3장. 일부러 둔 '나쁜 예'는 humanlint:off … humanlint:on 주석으로 감싼다. 걸린 문장을 기계적으로 바꾸지 말고, 왜 걸렸는지 보고 다시 쓴다.
"""
import os
import re
import statistics
import sys
import zipfile

# (분류, 정규식, 등급, 고치는 방향)
RULES = [
    ("번역투", r"에 있어서", "high", "빼거나 '~에서'로"),
    ("번역투", r"(을|를) 통해서?", "mid", "'~으로', '~해서', 주어를 바꿔 다시 쓰기"),
    ("번역투", r"에 대(한|해서?)\s", "low", "동사로 바로 잇기('~을 검토한다')"),
    ("번역투", r"(으)?로 하여금", "high", "주어를 앞으로"),
    ("번역투", r"(으)?로 인(해|하여)", "mid", "'~때문에', '~해서'"),
    ("이중 피동", r"(되어지|보여지|생각되어지|만들어지게 되|여겨지게 되)", "high", "능동으로"),
    ("상투어", r"(혁신적|획기적|역대급|게임\s?체인저|패러다임|시너지|여정|극대화|원활한)", "high", "구체적 숫자·고유명사로"),
    ("상투어", r"(매우 중요|필수적|핵심적인 역할|중요한 역할|다양한|효과적으로|시사점|현대 사회)", "mid", "무엇이 왜 중요한지 한 문장으로"),
    ("부정 대구", r"단순(히|한)\s?\S{1,20}\s?(이|가)?\s?아니라", "high", "Y만 말한다"),
    ("부정 대구", r"뿐만 아니라", "low", "두 문장으로 나누기"),
    ("교훈 마무리", r"(결론적으로|요약하자면|종합하면|정리하자면|결국 중요한 것은)", "mid", "결론을 첫 문장으로 올리고 이 말은 지운다"),
    ("과잉 공손", r"(하실 수 있습니다|드릴 수 있습니다|도움이 되(셨|었)으면)", "mid", "할 일을 바로 말한다"),
    ("가능 남발", r"할 수 있(을 것)?입니다", "low", "'합니다'로 단정하거나 조건을 밝힌다"),
    ("기호", r"(\^\^|!!|ㅎㅎ|ㅋㅋ)", "high", "공식 문서에서 뺀다"),
    ("이모지", "[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2705\u274C]", "high", "글자로"),
]
DASH_PER_1000 = 4.0      # 줄표(—) 1,000자당 허용치
TRIAD_PER_1000 = 1.5     # 'A, B, 그리고 C' 1,000자당 허용치
CV_MIN = 0.35            # 문장 길이 변동계수 하한(리듬이 너무 고르면 기계적)


def text_of(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf-8")
        return re.sub(r"<[^>]+>", " ", xml.replace("</w:p>", "\n"))
    if ext == ".pptx":
        out = []
        with zipfile.ZipFile(path) as z:
            for n in sorted(z.namelist()):
                if re.match(r"ppt/(slides|notesSlides)/\w+\.xml$", n):
                    xml = z.read(n).decode("utf-8")
                    out.append(re.sub(r"<[^>]+>", " ", xml.replace("</a:p>", "\n")))
        return "\n".join(out)
    raw = open(path, encoding="utf-8", errors="ignore").read()
    raw = re.sub(r"humanlint:off.*?humanlint:on", " ", raw, flags=re.S)  # 일부러 둔 '나쁜 예'
    if ext == ".py":
        return "\n".join(re.findall(r"\"([^\"\n]{8,})\"", raw))
    if ext == ".html":
        js = " ".join(re.findall(r"[\"`]([^\"`\n]{8,})[\"`]", " ".join(re.findall(r"<script[^>]*>(.*?)</script>", raw, re.S))))
        raw = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S)
        return re.sub(r"<[^>]+>|\$\{[^}]*\}", " ", raw + " " + js)
    return re.sub(r"```.*?```", " ", raw, flags=re.S)


def sentences(t):
    parts = re.split(r"(?<=[다요음함됨임니까\.\?!])[\.\?!]?\s+|\n+", t)
    return [p.strip() for p in parts if len(re.sub(r"\W", "", p)) >= 8]


def lint(path):
    t = text_of(path)
    n = max(len(t), 1)
    hits = []
    for cat, pat, lvl, fix in RULES:
        for m in re.finditer(pat, t):
            if t[m.start() - 1:m.start()] in "\"'“‘「" and t[m.end():m.end() + 1] in "\"'”’」":
                continue  # 따옴표 안 예시(금지어 목록 등)는 건너뛴다
            s = max(0, m.start() - 18)
            ctx = t[s:m.end() + 18].replace("\n", " ").strip()
            hits.append((lvl, cat, m.group(0), ctx, fix))
    dash = t.count("—") / n * 1000
    triad = len(re.findall(r"\S+, \S+,? 그리고 \S+", t)) / n * 1000
    lens = [len(x) for x in sentences(t)]
    cv = statistics.pstdev(lens) / statistics.mean(lens) if len(lens) >= 8 else None
    metrics = []
    if dash > DASH_PER_1000:
        metrics.append(("mid", "줄표 남발", f"{dash:.1f}/1000자", "쉼표·마침표로 끊는다"))
    if triad > TRIAD_PER_1000:
        metrics.append(("mid", "셋 묶음", f"{triad:.1f}/1000자", "둘이나 넷으로, 혹은 하나만"))
    if cv is not None and cv < CV_MIN:
        metrics.append(("mid", "리듬 균일", f"변동계수 {cv:.2f}", "짧은 문장을 섞는다"))
    return hits, metrics, n


def main(argv):
    strict = "--strict" in argv
    targets = [a for a in argv if not a.startswith("--")]
    files = []
    for a in targets:
        if os.path.isdir(a):
            for r, _, fs in os.walk(a):
                files += [os.path.join(r, f) for f in fs if f.endswith((".md", ".txt", ".html", ".docx", ".pptx"))]
        else:
            files.append(a)
    worst = 0
    for f in files:
        hits, metrics, n = lint(f)
        hi = sum(1 for h in hits if h[0] == "high") + sum(1 for m in metrics if m[0] == "high")
        mid = sum(1 for h in hits if h[0] == "mid") + len([m for m in metrics if m[0] == "mid"])
        print(f"\n■ {f}  ({n:,}자)  high {hi} · mid {mid} · low {sum(1 for h in hits if h[0] == 'low')}")
        for lvl, cat, val, fix in metrics:
            print(f"  [{lvl}] {cat}: {val} → {fix}")
        for lvl, cat, word, ctx, fix in [h for h in hits if h[0] != "low"][:12]:
            print(f"  [{lvl}] {cat} '{word}' … {ctx} → {fix}")
        worst = max(worst, 2 if hi else (1 if mid else 0))
    if worst == 2 or (strict and worst):
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
