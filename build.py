"""Build index.html and en.html (self-contained files) from source/. Run: python3 build.py"""
import base64
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "source"


def b64(path):
    return base64.b64encode(path.read_bytes()).decode()


def image(name):
    return "data:image/webp;base64," + b64(SRC / "images" / f"{name}.webp")


def video(name, kind):
    return f"data:video/{kind};base64," + b64(SRC / "video" / f"{name}.{kind}")


SIZES = json.loads((SRC / "images" / "sizes.json").read_text())
# each object: image, real width and height, width on screen
OBJ = json.dumps([[image(f"objects/{o['file']}"), o["width"], o["height"], o["show"]] for o in SIZES["objects"]])

html = (SRC / "index.src.html").read_text(encoding="utf-8")
css = (SRC / "fonts" / "fonts.css").read_text(encoding="utf-8")
css = re.sub(r"url\(([^)]+)\)", lambda m: f"url(data:font/woff2;base64,{b64(SRC / 'fonts' / m[1])})", css)

html = html.replace("/*FONTS*/", css)
html = html.replace("<!--LOGO-->", (SRC / "logo.svgfrag").read_text(encoding="utf-8"))
html = html.replace(
    "<script>\nconst PHONE",
    f'<script>\nconst CERT_AR="{image("cert-ar")}",CERT_EN="{image("cert-en")}";\nconst OBJ={OBJ};\nconst PHONE',
).replace('src="certar.webp"', "")
for name in ("crise", "rise"):
    for kind in ("webm", "mp4"):
        html = html.replace(f'src="{name}.{kind}"', f'src="{video(name, kind)}"')
for name in ("hero", "off", "codes", "cta"):
    html = html.replace(f"{name}.webp", image(name))
for i in range(1, 8):
    html = html.replace(f'src="c{i}.png"', f'src="{image(f"c{i}")}" style="--w:{SIZES["clientLogoWidths"][i - 1]}"')

english = (
    html.replace('<html lang="ar" dir="rtl">', '<html lang="en" dir="ltr">')
    .replace('content="ar_IQ"', 'content="en_GB"')
    .replace('content="https://alhadeethaiq.com/"', 'content="https://alhadeethaiq.com/en.html"')
    .replace("https://alhadeethaiq.com/og.jpg", "https://alhadeethaiq.com/og-en.jpg")
)
HEAD = {
    r'<title>.*?</title>':'<title>Proficiency testing for laboratories in Iraq | Al Hadeetha</title>',
    r'(<meta name="description" content=")[^"]*':r'\1Proficiency testing for laboratories in Iraq, accredited to ISO/IEC 17043:2023 (PT 001). Nine fields, from oil to medical tests.',
    r'(property="og:title" content=")[^"]*':r'\1Al Hadeetha | Accredited proficiency testing for laboratories in Iraq',
    r'(property="og:description" content=")[^"]*':r'\1Know your lab’s accuracy before anyone asks. Iraqi accreditation PT 001, ISO/IEC 17043:2023, nine fields.',
}
for pattern, replacement in HEAD.items():
    english, count = re.subn(pattern, replacement, english, count=1)
    assert count == 1, pattern

(ROOT / "index.html").write_text(html, encoding="utf-8")
(ROOT / "en.html").write_text(english, encoding="utf-8")
print(f"index.html and en.html: {len(html) // 1024} KB each")
