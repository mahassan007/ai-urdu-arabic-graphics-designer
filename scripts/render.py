#!/usr/bin/env python3
"""Offline RTL poster compositor: JSON brief -> editable HTML and PNG/PDF."""
import argparse
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"

def resolve_file(path):
    if not path:
        return None
    p = (ROOT / path).resolve()
    if not p.is_relative_to(ROOT) or not p.is_file():
        raise ValueError(f"Asset must be an existing file inside the repository: {path}")
    return p

def esc(value):
    return html.escape(str(value or ""), quote=True)

def get_file_uri(path):
    p = resolve_file(path)
    return p.as_uri() if p else ""

def load_json(file):
    return json.loads(file.read_text(encoding="utf-8"))

def build(job):
    w, h = int(job.get("width", 1080)), int(job.get("height", 1350))
    if not (320 <= w <= 6000 and 320 <= h <= 8000):
        raise ValueError("Invalid poster dimensions")
    brand = load_json(resolve_file(job.get("theme", "brand-profiles/default.json")))
    portrait = job.get("portrait")
    if job.get("personality"):
        person = load_json(resolve_file(job["personality"]))
        profile_dir = Path(job["personality"]).parent
        if not portrait and person.get("portrait"):
            portrait = (profile_dir / person["portrait"]).as_posix()
        job.setdefault("speaker_name", person.get("name_ur", ""))
        job.setdefault("designation", person.get("designation_ur", ""))
    portrait_url = get_file_uri(portrait)
    logo_url = get_file_uri(job.get("logo"))
    font_css = ""
    for f in sorted((ROOT / "fonts").glob("*.css")):
        font_css += f.read_text(encoding="utf-8") + "\n"
    font_css = font_css.replace("../fonts/", "../fonts/")
    bg, fg, accent = (brand.get(k, d) for k,d in [("background","#092c2a"),("foreground","#ffffff"),("accent","#d9b66f")])
    def safe_color(c):
        return c if re.fullmatch(r"#[0-9a-fA-F]{3,8}", str(c)) else "#ffffff"
    bg, fg, accent = map(safe_color, (bg,fg,accent))
    urdufont = esc(brand.get("font_urdu", "Noto Nastaliq Urdu"))
    arabicfont = esc(brand.get("font_arabic", "Amiri"))
    # For agent-controlled Arabic text, include optional arabic_quote without corrupting diacritics.
    ar = f'<div class="arabic" lang="ar" dir="rtl">{esc(job["arabic_quote"])}</div>' if job.get("arabic_quote") else ""
    logo = f'<img class="logo" src="{logo_url}" alt="Logo">' if logo_url else ""
    portrait_html = f'<img class="portrait" src="{portrait_url}" alt="Portrait">' if portrait_url else ""
    return f"""<!DOCTYPE html>
<html lang="ur" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
{font_css}
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0;width:{w}px;height:{h}px;overflow:hidden}}
body{{font-family:'{urdufont}','Gulzar',serif;background:{bg};color:{fg};}}
.poster{{width:{w}px;height:{h}px;position:relative;overflow:hidden;background:radial-gradient(circle at 16% 15%,#ffffff17,transparent 38%),linear-gradient(145deg,{bg},#061a19);}}
.poster::before{{content:'';position:absolute;inset:3.4%;border:2px solid {accent}77;border-radius:20px;pointer-events:none}}
.poster::after{{content:'';position:absolute;top:5%;right:6%;width:22%;height:1%;background:{accent};border-radius:100px}}
.content{{position:absolute;inset:7% 7% 7% 7%;text-align:center;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;z-index:2}}
.logo{{width:12%;max-height:10%;object-fit:contain;margin-bottom:1%}}
.eyebrow{{font-size:{int(w*.034)}px;color:{accent};line-height:2.2;unicode-bidi:plaintext}}
.title{{font-size:{int(w*.077)}px;line-height:2.0;font-weight:700;color:{accent};margin:1% 0;unicode-bidi:plaintext}}
.subtitle{{font-size:{int(w*.044)}px;line-height:2.1;max-width:96%;unicode-bidi:plaintext}}
.arabic{{font-family:'{arabicfont}',serif;line-height:1.8;font-size:{int(w*.044)}px;unicode-bidi:plaintext;max-width:94%;margin:1% 0}}
.body{{font-size:{int(w*.031)}px;line-height:2;max-width:90%;unicode-bidi:plaintext}}
.person{{margin-top:auto;margin-bottom:13%;position:relative;z-index:4;text-shadow:0 3px 14px #071917;}}
.speaker{{font-size:{int(w*.044)}px;line-height:1.85;color:{accent};font-weight:700}}
.designation{{font-size:{int(w*.026)}px;line-height:1.7}}
.portrait{{position:absolute;bottom:10%;left:5%;height:40%;width:36%;object-fit:contain;object-position:bottom;z-index:3;filter:drop-shadow(0 14px 20px #0007)}}
.has-portrait .person{{align-self:flex-start;width:59%;margin-left:0;margin-right:auto;margin-bottom:19%;}}
.bottom{{position:absolute;bottom:7%;right:9%;left:9%;text-align:center;z-index:5;background:#071a19d9;border:1px solid {accent}66;border-radius:14px;padding:1% 2%}}
.date{{color:{accent};font-size:{int(w*.035)}px;line-height:1.8}}
.footer{{font-size:{int(w*.023)}px;line-height:1.9}}
</style></head>
<body><main class="poster {'has-portrait' if portrait_url else ''}">
<section class="content">{logo}<div class="eyebrow">{esc(job.get('eyebrow'))}</div><h1 class="title">{esc(job.get('title'))}</h1>
<div class="subtitle">{esc(job.get('subtitle'))}</div>{ar}<div class="body">{esc(job.get('body'))}</div>
<div class="person"><div class="speaker">{esc(job.get('speaker_name'))}</div><div class="designation">{esc(job.get('designation'))}</div></div></section>
{portrait_html}<section class="bottom"><div class="date">{esc(job.get('date'))}</div><div class="footer">{esc(job.get('footer'))}</div></section>
</main></body></html>"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--job", required=True)
    parser.add_argument("--pdf", action="store_true")
    args = parser.parse_args()
    jobfile = resolve_file(args.job)
    job = load_json(jobfile)
    slug = re.sub("[^a-zA-Z0-9_-]+", "-", str(job.get("name", "poster"))).strip("-") or "poster"
    OUT.mkdir(exist_ok=True)
    page_html = OUT / f"{slug}.html"
    page_html.write_text(build(job), encoding="utf-8")
    from playwright.sync_api import sync_playwright
    w, h = int(job.get("width", 1080)), int(job.get("height", 1350))
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width":w,"height":h},device_scale_factor=1)
        page.goto(page_html.as_uri(), wait_until="load")
        page.evaluate("document.fonts.ready")
        page.screenshot(path=str(OUT/f"{slug}.png"), full_page=True)
        if args.pdf:
            page.pdf(path=str(OUT/f"{slug}.pdf"),width=f"{w}px",height=f"{h}px",print_background=True,prefer_css_page_size=False)
        browser.close()
    print(f"Created: {page_html} and {OUT/(slug+'.png')}")
    if args.pdf: print(f"Created: {OUT/(slug+'.pdf')}")

if __name__ == "__main__":
    main()
