"""Freeze the approved ACDF page into a reusable template.

Run only when the DESIGN changes:  python _procedures/tools/extract_template.py
Reads  site/acdf-surgery-in-india-mock.html
Writes _procedures/template/*.html and site/assets/procedure/procedure.css
"""
import json, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
TPL = ROOT / "_procedures" / "template"
ASSETS = SITE / "assets" / "procedure"
TPL.mkdir(parents=True, exist_ok=True)
ASSETS.mkdir(parents=True, exist_ok=True)

html = (SITE / "acdf-surgery-in-india-mock.html").read_text(encoding="utf-8")

# 1. All inline CSS -> one shared file (document order is kept).
css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S))
shutil.copy(SITE / "assets/acdf/acdf-hero-skull-bg.webp", ASSETS / "hero-skull-bg.webp")
css = css.replace("assets/acdf/acdf-hero-skull-bg.webp", "hero-skull-bg.webp")
css = css.replace("url(assets/home/", "url(../home/")
(ASSETS / "procedure.css").write_text(css, encoding="utf-8")

first_style = html.index("<style")
html = re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.S)
html = html[:first_style] + '<link href="assets/procedure/procedure.css" rel="stylesheet">\n' + html[first_style:]

# 2. Sprites -> own file (build.py keeps only the icons a page uses).
sprites = re.findall(r'<svg width="0" height="0"[^>]*>.*?</defs></svg>', html, re.S)
symbols = "".join(re.findall(r"<symbol .*?</symbol>", "".join(sprites), re.S))
(TPL / "symbols.svg").write_text(symbols, encoding="utf-8")
for s in sprites:
    html = html.replace(s, "")
html = html.replace("<header class=\"h-head\">", "{{SPRITE}}\n<header class=\"h-head\">", 1)

# 3. Enquiry form.
a = html.index('<aside class="sf-enq"')
b = html.index("</aside>", a) + len("</aside>")
(TPL / "enquiry.html").write_text(html[a:b], encoding="utf-8")

# 4. Page shell: everything before <main> and after </main>.
top = html[: html.index("<main>")]
bottom = html[html.index("</main>") + len("</main>"):]
head_meta = re.search(r"<title>.*?<link rel=\"canonical\"[^>]*>", top, re.S).group(0)
top = top.replace(head_meta, "{{HEAD}}")
(TPL / "top.html").write_text(top, encoding="utf-8")
(TPL / "bottom.html").write_text(bottom, encoding="utf-8")

# 5. Small card icons, per section, so build.py can reuse the approved ones.
def icons(section_id):
    i = html.index(f'id="{section_id}"')
    block = html[i: html.index("</section>", i)]
    return re.findall(r'<svg viewBox="0 0 24 24".*?</svg>', block, re.S)

ids = ["facts", "s5", "s10", "s11", "s14", "s15", "s16", "s18", "s19"]
(TPL / "icons.json").write_text(json.dumps({i: icons(i) for i in ids}), encoding="utf-8")

print("template written:", ", ".join(p.name for p in TPL.iterdir()))
print("css:", ASSETS / "procedure.css", f"{len(css)//1024} KB")
