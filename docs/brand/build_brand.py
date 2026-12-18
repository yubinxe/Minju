# -*- coding: utf-8 -*-
"""브랜드 북 빌드: 원본 HTML의 글자만 골라 마루부리·나눔스퀘어 네오를 잘라(woff2) 인라인한다.

python3 docs/brand/build_brand.py <MaruBuri ttf 폴더> <출력 html>
마루부리: npm pack @kfonts/maruburi (OFL). 나눔스퀘어 네오: presentation/fonts.
"""
import base64
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
maru, out = sys.argv[1], sys.argv[2]
html = open(os.path.join(HERE, "brand_book_src.html"), encoding="utf-8").read()
neo = os.path.join(ROOT, "presentation", "fonts")
faces = [("Buri", 400, f"{maru}/MaruBuri-Regular.ttf"), ("Buri", 600, f"{maru}/MaruBuri-SemiBold.ttf"),
         ("Neo", 400, f"{neo}/NanumSquareNeo-bRg.ttf"), ("Neo", 700, f"{neo}/NanumSquareNeo-cBd.ttf"),
         ("Neo", 800, f"{neo}/NanumSquareNeo-dEb.ttf"), ("Neo", 900, f"{neo}/NanumSquareNeo-eHv.ttf")]
with tempfile.TemporaryDirectory() as td:
    chars = os.path.join(td, "chars.txt")
    open(chars, "w", encoding="utf-8").write("".join(sorted(set(html))) + "0123456789")
    css = []
    for fam, w, path in faces:
        o = os.path.join(td, f"{fam}{w}.woff2")
        subprocess.run(["pyftsubset", path, f"--text-file={chars}", "--flavor=woff2", f"--output-file={o}",
                        "--layout-features=*", "--no-hinting"], check=True)
        b64 = base64.b64encode(open(o, "rb").read()).decode()
        css.append(f"@font-face{{font-family:{fam};font-weight:{w};font-display:swap;"
                   f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
open(out, "w", encoding="utf-8").write(html.replace("/*FONTS*/", "\n".join(css)))
print("saved", out)
