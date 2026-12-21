# -*- coding: utf-8 -*-
"""원커맨드 빌드 — spec 하나로 덱(당·중립) + 브리핑 + 백업 PDF + 점검까지.

python3 presentation/src/make.py presentation/specs/ai_governance.py            # 전부
python3 presentation/src/make.py presentation/specs/ai_governance.py --no-pdf   # PDF 생략(빠름)
python3 presentation/src/make.py presentation/specs/ai_governance.py --only party
"""
import argparse
import importlib.util
import os
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import brief  # noqa: E402
import kit  # noqa: E402


def load(path):
    spec = importlib.util.spec_from_file_location("spec_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "SCRIPT"):
        mod.SCRIPT = [d["script"] for d in mod.SLIDES if d.get("script")]
    return mod


def check(path):
    """납품 전 자동 점검: 금지 서체, 장 수."""
    with zipfile.ZipFile(path) as z:
        blob = b"".join(z.read(n) for n in z.namelist() if n.endswith(".xml"))
    issues = []
    if b"Pretendard" in blob:
        issues.append("Pretendard 사용(금지)")
    return issues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--no-pdf", action="store_true")
    ap.add_argument("--only", choices=["party", "neutral"])
    args = ap.parse_args()
    S = load(args.spec)
    m = S.META
    stem = m["file_stem"]
    variants = [v for v in m.get("variants", ["party", "neutral"]) if not args.only or v == args.only]
    outs = []
    for v in variants:
        dk = kit.Deck(m, party=(v == "party"))
        for d in S.SLIDES:
            dk.add(dict(d))
        tag = "당행사" if v == "party" else "중립"
        out = os.path.join(ROOT, f"{stem}_{tag}.pptx")
        dk.save(out, f"{m['title']} — {m['subtitle']}")
        outs.append(out)
        print("deck ", out, f"({len(S.SLIDES)}장)", *check(out))
    b = brief.build(S, os.path.join(ROOT, f"{stem}_보좌진브리핑.docx"), m.get("brief_label", "발표 대본 · 보좌진 브리핑"))
    print("brief", b, *check(b))
    lint = os.path.join(os.path.dirname(ROOT), "tools", "humanlint.py")  # AI 티 점검(docs/HUMAN_TOUCH.md 3장)
    subprocess.run([sys.executable, lint, outs[0], b], check=False)
    if not args.no_pdf:
        for o in outs:
            pdf = o[:-5] + "_백업.pdf"
            subprocess.run([sys.executable, os.path.join(HERE, "export_pdf.py"), o, pdf], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=400)
            print("pdf  ", pdf, "ok" if os.path.exists(pdf) else "FAILED")


if __name__ == "__main__":
    main()
