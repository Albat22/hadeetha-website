"""Build index.html (one self-contained file) from source/. Run: python3 build.py"""
import base64
import re
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "source"


def b64(path):
    return base64.b64encode(path.read_bytes()).decode()


def image(name):
    return "data:image/webp;base64," + b64(SRC / "images" / f"{name}.webp")


html = (SRC / "index.src.html").read_text(encoding="utf-8")
css = (SRC / "fonts" / "fonts.css").read_text(encoding="utf-8")
css = re.sub(r"url\(([^)]+)\)", lambda m: f"url(data:font/woff2;base64,{b64(SRC / 'fonts' / m[1])})", css)

html = html.replace("/*FONTS*/", css)
html = html.replace("<!--LOGO-->", (SRC / "logo.svgfrag").read_text(encoding="utf-8"))
html = html.replace("<script>\nconst PHONE", f'<script>\nconst EMPTY="{image("empty")}";\nconst PHONE')
for name in ("hero", "kg"):
    html = html.replace(f"{name}.webp", image(name))
html = html.replace("url(shelf.webp)", "var(--shelf)")
html = html.replace(":root{", f":root{{--shelf:url({image('shelf')});", 1)
for i in range(1, 8):
    html = html.replace(f'src="c{i}.png"', f'src="{image(f"c{i}")}"')

(ROOT / "index.html").write_text(html, encoding="utf-8")
print(f"index.html: {len(html) // 1024} KB")
