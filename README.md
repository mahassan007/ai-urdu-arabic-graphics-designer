# AI Urdu & Arabic Graphics Designer

An Antigravity skill for reference-guided Urdu/Arabic social graphics with real Unicode text, preserved portrait assets, accurate right-to-left layout, editable HTML and high-resolution PNG/PDF exports.

## Quick start

1. Clone this repository into your Antigravity workspace.
2. Install Python dependencies: `pip install -r requirements.txt`.
3. Install Playwright's Chromium: `python -m playwright install chromium`.
4. Run `python scripts/setup_fonts.py` to inspect local fonts and optionally download permitted open-license Google Fonts.
5. Put transparent portraits in `assets/personalities/<slug>/`, references in `inspiration/`, and design details in a JSON job file.
6. Run `python scripts/render.py --job examples/sample-job.json`.

Read [SKILL.md](SKILL.md) for the full agent workflow. Open a generated HTML file to adjust text, coordinates and style before exporting.

**Note:** Font availability and accurate Quran/Hadith quotations must be verified; no restricted fonts or real people's photos are redistributed in this repository.

## V2 freeform reference workflow
Run `python scripts/scene.py --job examples/scene.json --pdf`. See `docs/reference-workflow.md`. Edit scene JSON to change individual layers. Run `python -m unittest discover -s tests`. Geometry checks flag clipping and broken assets; visual review remains mandatory. The sample uses placeholder names and no building photograph. Custom calligraphy requires approved vector artwork or manual composition; no automatic glyph-outline engine is included.
