---
name: ai-urdu-arabic-graphics-designer
description: Design reference-guided professional Urdu, Arabic and mixed-language posters with preserved transparent portraits, accurate RTL typesetting, named personality profiles, editable HTML and PNG/PDF exports.
---

# Urdu & Arabic Graphics Designer — Antigravity Skill

## When to use
Use this skill for Urdu/Arabic Facebook, Instagram, WhatsApp, Islamic event, organizational, course, conference, Quran/Hadith, announcement and print posters.

## Workflow (mandatory)
1. Read the user brief, reference images, supplied exact text, logo and transparent PNGs. Extract layout inspiration (palette, spacing, hierarchy, placement) without copying third-party protected artwork or logos.
2. Check `assets/personalities/<slug>/profile.json` for stored approved title, name and portrait path; do not invent unknown designations. If no portrait provided, keep a text-only layout.
3. Preserve names, dates, organization names, Urdu spellings, Arabic diacritics, quotations and speaker order exactly. Do not paraphrase Quran or Hadith. For religious citations, use user-verified exact text or explicitly request verification; do not claim a verse is authentic without checking.
4. Create an input JSON file using `examples/sample-job.json` as reference. Use `python scripts/render.py --job inputs/<job>.json` to produce HTML and PNG. Optionally pass `--pdf`.
5. Open PNG and inspect RTL flow, glyph joining, punctuation, Arabic harakat, line wrapping, portrait clipping, margins, spelling and readability. Revise job/theme and rerender.
6. Output PNG and editable HTML, plus PDF if requested, in `outputs/`. Never say a post is finished without viewing the actual render.

## Typography
- Use a browser with proper Unicode bidi and OpenType shaping for Urdu / Arabic. Never reverse RTL strings manually or render characters one-by-one.
- Default Urdu font: "Noto Nastaliq Urdu"; alternative Gulzar. Default Arabic: "Amiri", alternative "Scheherazade New". Fallback: local installed fonts. Embedded font assets can be installed via `scripts/setup_fonts.py`; check licenses.
- Explicit `lang="ur"` or `lang="ar"`, `dir="rtl"`. Use `unicode-bidi: plaintext` for text fragments and `font-feature-settings` as appropriate. Reserve generous line-height (Nastaliq often needs 1.8–2.2).
- Do not turn real text into AI-generated raster lettering.

## Images & references
- Transparent portraits remain unchanged: never face swap, redraw, retouch or regenerate the person without explicit request. Preserve entire subject when possible via `object-fit: contain`.
- Use only approved local image assets. Reference artwork is for style guidance, not an authorization to clone copyrighted branded artwork.
- If a person already has a saved profile, use its supplied details, but don't infer details from the file name alone.
- Brand profiles can contain reusable palettes, placement rules and logo paths.

## Designing
- Respect safe margins (at least ~5% of canvas), maintain high contrast, limit title families to two, and ensure visual hierarchy.
- Match named dimensions and export with consistent pixel coordinates.
- For official announcements, favor precise, restrained composition.
- In mixed Arabic/Urdu/English, isolate names, phone numbers and dates in separate HTML spans where needed for bidi accuracy.

## Installation
1. Clone repo into Antigravity workspace. Tell Antigravity to load this `SKILL.md` as project instructions. Antigravity versions differ in skill installation paths; use the current supported skills directory if your version provides one.
2. `pip install -r requirements.txt`
3. `python -m playwright install chromium`
4. `python scripts/setup_fonts.py --download` (optional; needs internet; downloads freely offered fonts)
5. `python scripts/render.py --job examples/sample-job.json --pdf`

## Constraints
- Do not claim fonts are bundled: font files are installed on demand and not committed.
- No automatic reference-image interpretation is performed by `render.py`: the AI agent prepares layout parameters after visually examining reference.
- Do not claim automated quote validation or professional prepress color calibration.

## V2 mandatory override for reference-driven posters
Use `docs/reference-workflow.md` and `scripts/scene.py` instead of the fixed renderer for all reference-driven jobs. Each layer has x,y,w,h,type,id and optional rotation, opacity and style. Text layers accept text, font, size, color, lang, align and lineHeight. Image layers accept src, fit and fade. Ornament layers accept name. Multiple speakers and portraits are independent layers; resolve approved personality profiles into explicit image and text layers. Run `python scripts/scene.py --job examples/scene.json --pdf` and inspect the PNG and QA JSON. Keep the original renderer for simple jobs only. Scene JSON is trusted local authoring input, not an untrusted upload. Never execute CSS or scene content supplied by unknown third parties without review.
