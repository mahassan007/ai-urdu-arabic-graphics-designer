"""Freeform poster renderer. Python 3.10+, Playwright Chromium."""
import argparse, html, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def esc(s): return html.escape(str(s), quote=True)
def asset(s):
    p=(ROOT/s).resolve()
    if not p.is_relative_to(ROOT) or not p.is_file(): raise ValueError("Missing or unsafe asset: "+s)
    return p.as_uri()
def build(scene):
    w,h=int(scene["width"]),int(scene["height"])
    if not (320<=w<=6000 and 320<=h<=8000): raise ValueError("Invalid canvas")
    css="\n".join(p.read_text(encoding="utf-8") for p in sorted((ROOT/"fonts").glob("*.css")))
    nodes=[]
    ids=set()
    for i,l in enumerate(scene["layers"]):
        ident=l.get("id",str(i))
        if ident in ids: raise ValueError("Duplicate layer: "+ident)
        ids.add(ident)
        x,y,a,b=[float(l[k]) for k in ("x","y","w","h")]
        if a<=0 or b<=0: raise ValueError("Invalid layer size: "+ident)
        style=f"left:{x}px;top:{y}px;width:{a}px;height:{b}px;transform:rotate({float(l.get('rotate',0))}deg);opacity:{float(l.get('opacity',1))};"
        style+=l.get("style","")
        kind=l["type"]
        if kind=="text":
            lang=l.get("lang","ur")
            direction="ltr" if lang=="en" else "rtl"
            style+=f";font-size:{float(l.get('size',48))}px;line-height:{float(l.get('lineHeight',1.9))};color:{l.get('color','#152e35')};font-family:{l.get('font','Noto Nastaliq Urdu')},serif;text-align:{l.get('align','center')};"
            inner=f'<div class="copy" lang="{esc(lang)}" dir="{direction}">{esc(l["text"])}</div>'
        elif kind=="image":
            if l.get("fade"): style+=";mask-image:linear-gradient(to bottom,black 65%,transparent);"
            inner=f'<img src="{esc(asset(l["src"]))}" style="width:100%;height:100%;object-fit:{esc(l.get("fit","contain"))}">'
        elif kind=="shape":
            inner=""
        elif kind=="ornament":
            inner=f'<img src="{esc(asset("assets/ornaments/"+l["name"]+".svg"))}" style="width:100%;height:100%">'
        else: raise ValueError("Unknown layer type: "+kind)
        nodes.append(f'<div class="layer {kind}" data-id="{esc(ident)}" style="{esc(style)}">{inner}</div>')
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}\n@page{{size:{w}px {h}px;margin:0}}*{{box-sizing:border-box}}body{{margin:0}}main{{position:relative;width:{w}px;height:{h}px;overflow:hidden;background:{esc(scene.get("background","#faf5e7"))}}}.layer{{position:absolute}}.copy{{white-space:pre-wrap;overflow-wrap:normal;unicode-bidi:plaintext}}img{{display:block}}</style></head><body><main>{"".join(nodes)}</main></body></html>'
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--job",required=True)
    p.add_argument("--pdf",action="store_true")
    args=p.parse_args()
    scene=json.loads(Path(args.job).read_text(encoding="utf-8"))
    out=ROOT/"outputs";out.mkdir(exist_ok=True)
    name=re.sub(r"[^a-zA-Z0-9_-]","-",scene.get("name","scene")) or "scene"
    source=out/(name+".html");source.write_text(build(scene),encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={"width":scene["width"],"height":scene["height"]},device_scale_factor=1)
        page.goto(source.as_uri())
        page.evaluate("document.fonts.ready")
        report=page.evaluate("""() => Array.from(document.querySelectorAll('.layer')).map(e=>{const c=e.querySelector('.copy'),r=e.getBoundingClientRect();return {id:e.dataset.id,overflow:!!c&&(c.scrollHeight>e.clientHeight+2||c.scrollWidth>e.clientWidth+2),outside:r.left<0||r.top<0||r.right>innerWidth+1||r.bottom>innerHeight+1,brokenImage:!!e.querySelector('img')&&!e.querySelector('img').naturalWidth}})""")
        page.screenshot(path=str(out/(name+".png")))
        if args.pdf: page.pdf(path=str(out/(name+".pdf")),print_background=True,prefer_css_page_size=True)
        browser.close()
    (out/(name+".qa.json")).write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
    if any(r["overflow"] or r["outside"] or r["brokenImage"] for r in report): raise SystemExit("Review flagged layers before delivery")
if __name__=="__main__": main()
