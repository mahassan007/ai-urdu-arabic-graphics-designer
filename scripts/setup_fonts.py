#!/usr/bin/env python3
"""Install selected libre Google Fonts into the workspace. Requires internet."""
import argparse
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONTS = {
    "Noto Nastaliq Urdu": ("Noto+Nastaliq+Urdu", "urdu"),
    "Gulzar": ("Gulzar", "urdu"),
    "Amiri": ("Amiri", "arabic"),
    "Scheherazade New": ("Scheherazade+New", "arabic"),
    "Noto Naskh Arabic": ("Noto+Naskh+Arabic", "arabic"),
    "Cairo": ("Cairo", "arabic"),
    "Tajawal": ("Tajawal", "arabic"),
    "Inter": ("Inter", "english"),
}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--download", action="store_true", help="Download permitted font files from Google Fonts CSS")
    args = p.parse_args()
    for name, (family, category) in FONTS.items():
        dest = ROOT / "fonts" / category
        dest.mkdir(parents=True, exist_ok=True)
        print(f"{name}: {category}")
        if not args.download:
            continue
        css_url = "https://fonts.googleapis.com/css2?family=" + family + "&display=swap"
        req = urllib.request.Request(css_url, headers={"User-Agent": "Mozilla/5.0 Chrome/120.0 Safari/537.36"})
        try:
            css = urllib.request.urlopen(req, timeout=25).read().decode("utf-8")
            links = list(dict.fromkeys(re.findall(r"url\\((https://[^)]+)\\)", css)))
            if not links:
                raise ValueError("No downloadable URLs returned")
            # Save CSS with remote asset URLs rewritten to local font files.
            for i, url in enumerate(links):
                ext = ".woff2" if ".woff2" in url else ".ttf" if ".ttf" in url else ".woff"
                filename = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + f"-{i}{ext}"
                blob = urllib.request.urlopen(url, timeout=40).read()
                (dest / filename).write_bytes(blob)
                css = css.replace(url, "../fonts/" + category + "/" + filename)
            # CSS URLs are relative to generated HTML in outputs/; fonts are in sibling ../fonts/.
            (ROOT / "fonts" / (re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + ".css")).write_text(css, encoding="utf-8")
            print(f"  downloaded {len(links)} font subset(s)")
        except Exception as exc:
            print(f"  failed: {exc}", file=sys.stderr)
    print("Font directory:", ROOT / "fonts")
    if not args.download:
        print("Run with --download to fetch libre Google Fonts. Other proprietary fonts are not distributed.")

if __name__ == "__main__":
    main()
