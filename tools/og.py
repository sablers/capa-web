#!/usr/bin/env python3
"""Renders the link-preview images (1200 x 630) for every language:

  site/assets/og/<lang>.png         home and other pages
  site/assets/og/invite-<lang>.png  /invite/ links

Run after changing the copy: python3 tools/og.py
Needs Google Chrome (or Chromium) and the fonts from npm, unpacked once:

  mkdir -p /tmp/fonts && cd /tmp/fonts
  for p in nunito noto-sans-kr noto-sans-jp noto-sans-sc noto-sans-tc; do
    npm pack -q @fontsource/$p && mkdir -p $p && tar xzf fontsource-$p-*.tgz -C $p; done

The mascot comes from capa-design (brand/mascot-layers), tinted like the app does.
"""
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
SITE = HERE.parent / "site"
OUT = SITE / "assets" / "og"
FONTS = Path(os.environ.get("OG_FONTS", "/tmp/fonts"))
CHROME = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium") or "/opt/pw-browsers/chromium"

# Rendered by tools/build.py's loader so the copy stays in one place.
import build  # noqa: E402  (runs the site build too, which is cheap and keeps both in step)

FONT_FAMILY = {
    "ko": "'Nunito', 'Noto Sans KR'",
    "ja": "'Nunito', 'Noto Sans JP'",
    "zh_hans": "'Nunito', 'Noto Sans SC'",
    "zh_hant": "'Nunito', 'Noto Sans TC'",
}

# Short line under the invite headline.
INVITE_SUB = {
    "en": "Make your first photo and you both get 50 credits",
    "ko": "첫 사진을 만들면 둘 다 50 크레딧",
    "ja": "初めての写真を作ると、ふたりに50クレジット",
    "zh_hans": "做出第一张照片，你们各得 50 点数",
    "zh_hant": "做出第一張照片，你們各得 50 點數",
    "es": "Haz tu primera foto y ambos reciben 50 créditos",
    "fr": "Faites votre première photo : 50 crédits chacun",
    "de": "Mach dein erstes Foto: Ihr bekommt beide 50 Credits",
    "pt_br": "Faça sua primeira foto e vocês dois ganham 50 créditos",
}

TEMPLATE = """<!doctype html><html lang="{tag}"><head><meta charset="utf-8">
{fonts}
<style>
html,body{{margin:0;width:1200px;height:630px;overflow:hidden}}
body{{background:#FCF3E9;color:#1C1C1B;font-family:{family},sans-serif;position:relative;
  -webkit-font-smoothing:antialiased;word-break:{wb};line-break:strict}}
h1,p{{text-wrap:balance}}
:lang(ja) h1,:lang(ja) p{{word-break:auto-phrase}}
h1.nowrap{{white-space:nowrap}}
.blob{{position:absolute;right:-140px;bottom:-190px;width:720px;height:540px;border-radius:50%;background:#F6EADD}}
.seal{{position:absolute;right:56px;bottom:80px;width:440px}}
.col{{position:absolute;left:80px;top:72px;bottom:66px;width:{w}px;display:flex;flex-direction:column}}
.brand{{font-weight:800;font-size:32px;display:flex;align-items:baseline;gap:14px}}
.brand span{{color:#786C62;font-weight:700;font-size:24px}}
.mid{{flex:1;display:flex;flex-direction:column;justify-content:center;gap:22px}}
h1{{margin:0;font-weight:800;font-size:{h1size}px;line-height:1.16;letter-spacing:{ls}}}
p{{margin:0;font-size:28px;line-height:1.4;color:#625950;font-weight:600}}
.url{{align-self:flex-start;font-size:24px;font-weight:800;color:#FCF3E9;background:#2B2622;border-radius:999px;padding:12px 26px}}
</style></head><body>
<div class="blob"></div>
<img class="seal" src="{mascot}">
<div class="col">
<div class="brand">{name}<span>AI Photo Studio</span></div>
<div class="mid"><h1 id="h" class="{mode}">{h1}</h1><p>{sub}</p></div>
<div class="url">heycapa.com</div>
</div>
<script>
// Shrink the headline until it fits in three lines.
// Headlines with their own line breaks stay on those lines and shrink to fit the width.
var h=document.getElementById('h'),s=parseFloat(getComputedStyle(h).fontSize),W=h.parentNode.clientWidth;
if(h.className==='nowrap'){{while(h.scrollWidth>W&&s>40){{s-=1;h.style.fontSize=s+'px';}}if(h.scrollWidth>W)h.className='';}}
while(h.getBoundingClientRect().height>s*1.16*3.05&&s>36){{s-=2;h.style.fontSize=s+'px';}}
</script>
</body></html>"""


def font_links(mod):
    names = ["nunito"] + {"ko": ["noto-sans-kr"], "ja": ["noto-sans-jp"], "zh_hans": ["noto-sans-sc"], "zh_hant": ["noto-sans-tc"]}.get(mod, [])
    links = []
    for n in names:
        pkg = next(FONTS.glob(f"*{n}*/package"), None) or (FONTS / n / "package")
        if not pkg.exists():
            sys.exit(f"missing font {n} in {FONTS} (see the docstring)")
        for w in ("600", "700", "800"):
            if (pkg / f"{w}.css").exists():
                links.append(f'<link rel="stylesheet" href="{(pkg / f"{w}.css").as_uri()}">')
    return "\n".join(links)


def render(html_text, out):
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "og.html"
        src.write_text(html_text, encoding="utf-8")
        subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=1", "--window-size=1200,630",
                        "--virtual-time-budget=4000", f"--screenshot={out}", src.as_uri()],
                       check=True, capture_output=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    mascot = (OUT.parent / "mascot.png").as_uri()
    for mod, tag, prefix, _ in build.LANGS:
        c = build.C[mod]
        cjk = mod in FONT_FAMILY
        common = dict(tag=tag, fonts=font_links(mod), family=FONT_FAMILY.get(mod, "'Nunito'"),
                      wb="keep-all" if mod == "ko" else "normal", ls="-0.01em" if cjk else "-0.02em",
                      mascot=mascot, name=html.escape(c["name"]))
        kinds = [re.sub(r"<[^>]+>", "", k) for k, _ in c["home"]["kinds"][:3]]
        sub = " · ".join(kinds)
        h1 = c["home"]["h1"]
        render(TEMPLATE.format(**common, h1=h1, h1size=66 if cjk else 64, w=640, sub=sub, mode='nowrap' if '<br>' in h1 else ''), OUT / f"{prefix or 'en'}.png")
        title = build.INVITE[mod][0]
        render(TEMPLATE.format(**common, h1=html.escape(title), h1size=64 if cjk else 62, w=620, mode='',
                               sub=html.escape(INVITE_SUB[mod])), OUT / f"invite-{prefix or 'en'}.png")
        print("og", prefix or "en")


if __name__ == "__main__":
    main()
