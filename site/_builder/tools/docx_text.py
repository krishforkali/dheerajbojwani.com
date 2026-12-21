"""docx -> list of (kind, text). kind: H (heading-ish), P (paragraph), T (table row, cells joined by ' | ')."""
import zipfile, re, html
def read(path):
    x = zipfile.ZipFile(path).read("word/document.xml").decode("utf8")
    body = x[x.index("<w:body>"):]
    out = []
    # walk top-level blocks in order: tables and paragraphs
    for m in re.finditer(r"<w:tbl>.*?</w:tbl>|<w:p[ >].*?</w:p>", body, re.S):
        b = m.group(0)
        if b.startswith("<w:tbl>"):
            for tr in re.findall(r"<w:tr[ >].*?</w:tr>", b, re.S):
                cells = []
                for tc in re.findall(r"<w:tc>.*?</w:tc>", tr, re.S):
                    cells.append(html.unescape(" ".join("".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", p, re.S)) for p in re.findall(r"<w:p[ >].*?</w:p>", tc, re.S))).strip())
                out.append(("T", " | ".join(cells)))
        else:
            t = html.unescape("".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", b, re.S))).strip()
            if not t: continue
            st = re.search(r'<w:pStyle w:val="([^"]+)"', b)
            hd = bool(st and st.group(1).lower().startswith(("heading", "title")))
            out.append(("H" if hd else "P", t))
    return out
