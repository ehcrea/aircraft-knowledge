#!/usr/bin/env python3
"""Render the picture that shows up when a link to the site is shared: icons/og-image.png for English and
icons/og-image-<lang>.png for the other languages, 1200 x 630 px. The aircraft is the site's own narrow-body side view
(tools/drawings/narrowbody.py) and the line under the name is the page title in build.py.

    python3 tools/build.py          # first, for the titles
    python3 tools/make_og.py        # needs Google Chrome and the internet (for the fonts)
"""
import html
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "drawings"))
import narrowbody  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# the part number on the site, where it stands, the part it points at (units of the side view)
DOTS = [(2, 905, 140, 905, 200), (7, 720, 128, 720, 200), (9, 520, 118, 520, 190), (29, 190, 46, 150, 92), (16, 800, 304, 716, 268)]

svg = narrowbody.side()
svg = re.sub(r'<rect class="sk-bg".*?</rect>', "", svg)
svg = re.sub(r"<text[^>]*>[^<]*</text>", "", svg)   # the drawing's own words are English
svg = re.sub(r"<svg [^>]*>", '<svg class="plane" viewBox="0 20 1000 320">', svg, count=1)
dots = "".join(f'<path d="M{x},{y} L{px},{py}" stroke="#0B2233" stroke-width="1.6"></path><circle cx="{px}" cy="{py}" r="3.4" fill="#0B2233"></circle>'
               f'<circle cx="{x}" cy="{y}" r="15" fill="#B8441A" stroke="#FFFFFF" stroke-width="2.4"></circle>'
               f'<text x="{x}" y="{y + 5.5}" text-anchor="middle" font-family="Archivo" font-weight="700" font-size="16" fill="#FFFFFF">{n}</text>' for n, x, y, px, py in DOTS)
i = svg.rindex("</svg>")
svg = svg[:i] + dots + svg[i:]
icon = (ROOT / "icons" / "favicon.svg").read_text(encoding="utf-8")

PAGE = """<!DOCTYPE html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@700;800&family=Inter:wght@500;600&display=block" rel="stylesheet">
<style>*{box-sizing:border-box}body{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;background:linear-gradient(#BFD3DF,#EEF3F2 92%%);font-family:Inter}
.bar{position:absolute;left:0;top:0;width:1200px;height:214px;background:#0B2233;padding:44px 64px;color:#F3F0E8;display:flex;gap:30px;align-items:center}
.bar .ic{width:118px;height:118px;flex:none}.bar .ic svg{width:100%%;height:100%%}
h1{margin:0;font:800 68px/1 Archivo;letter-spacing:-.015em}p{margin:16px 0 0;font:500 31px/1.2 Inter;color:#C9D3DA}
.ground{position:absolute;left:0;bottom:0;width:1200px;height:88px;background:#C3CACC}
.plane{position:absolute;left:50px;top:226px;width:1100px;height:352px}</style>
<div class="bar"><div class="ic">%s</div><div><h1>Aircraft Knowledge</h1><p>%s</p></div></div><div class="ground"></div>%s"""

for lang in ("en", "tr", "nl", "de"):
    page = (ROOT / ("index.html" if lang == "en" else f"{lang}/index.html")).read_text(encoding="utf-8")
    line = html.unescape(re.search(r'<meta property="og:title" content="([^"]*)"', page).group(1)).split(" — ")[0]
    out = ROOT / "icons" / ("og-image.png" if lang == "en" else f"og-image-{lang}.png")
    with tempfile.TemporaryDirectory() as d:
        src = pathlib.Path(d) / "og.html"
        src.write_text(PAGE % (icon, html.escape(line), svg), encoding="utf-8")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--window-size=1200,630", "--virtual-time-budget=8000",
                        f"--user-data-dir={d}/profile", f"--screenshot={out}", src.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("wrote", out.relative_to(ROOT), line)
