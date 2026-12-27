"""Build procedure pages from content/*.json + pages/*.json + template/.

Usage:  python _procedures/build.py            (all pages)
        python _procedures/build.py <slug> ... (only these)
Writes  site/<category>/<slug>/index.html (category = first part of the PDF's "URL slug")
Never edit the output by hand: change content, config or this script and rebuild.
"""
import html, json, re, sys
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "site"
TPL = HERE / "template"
PREFIX = "../../"
DOMAIN = "https://www.dheerajbojwani.com"
esc = lambda t: html.escape(t, quote=True)
CITE = re.compile(r"\s*\[\d+(?:\s*[,–-]\s*\d+)*\]")   # owner: no bracket numbers on the page

# One entry per first folder of the PDF's "URL slug". "options" replaces the spine list in the enquiry form.
CATEGORIES = {
    "spine-surgery": {"name": "Spine Surgery in India", "link": "/spine-surgery-India-low-cost-benefits.html"},
    "neurosurgery": {
        "name": "Neurosurgery in India", "link": "/neurosurgery-India-low-cost-benefits.html",
        "options": ["Brain Tumour Surgery", "Brain Aneurysm Surgery", "Epilepsy Surgery", "Deep Brain Stimulation",
                    "Spine Surgery", "Other Brain or Nerve Problem"],
        "cond_icons": ["hi-neurology", "hi-nerve", "hi-neuro-surgery"],
        "section_icons": {"hx-s3": "hi-neurology", "hx-s9": "hi-neuro-surgery"},
        "types_label": "Types and techniques"},
}


def category(doc):
    parts = doc["seo"]["URL slug"].replace(" ", "").strip("/").split("/")
    name = parts[0] if len(parts) > 1 else "neurosurgery" if "NEURO" in doc["series"].upper() else "spine-surgery"
    if name not in CATEGORIES:
        raise SystemExit(f"new category '{name}': add it to CATEGORIES in build.py")
    return name


SMALL = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "of", "on", "or", "the",
         "to", "versus", "vs", "with"}


def soft_breaks(page):
    """Very long medical words may break (with a hyphen) after a word part, only when they do not fit."""
    parts = r"(encephalo|duro|arterio|myo|syn|electro|stereo|ventriculo|cisterno|thrombo|radio|neuro|oligo|lipo|meningo|amygdalo)(?=[a-z]{4})"
    def text(m):
        return re.sub(r"[A-Za-z]{19,}", lambda w: re.sub(parts, "\\1&shy;", w[0], flags=re.I), m[0])
    start, end = page.index("<main"), page.index("</main>")
    return page[:start] + re.sub(r">[^<]+<", text, page[start:end]) + page[end:]


def title_case(text):
    words, out = text.split(), []
    for i, w in enumerate(words):
        boundary = i == 0 or i == len(words) - 1 or words[i - 1].endswith(":")
        if w.lower() in SMALL and not boundary:
            out.append(w.lower())
        elif re.search(r"[A-Z]", w[1:]):                      # ACDF, OPLL, C3–C7
            out.append(w)
        else:
            out.append("-".join(p[:1].upper() + p[1:] for p in w.split("-")))
    return " ".join(out)


def two_tone(text, short):
    """Blue + yellow heading: yellow part is the procedure name, else the last words."""
    text = title_case(text)
    m = re.search(re.escape(title_case(short)), text, re.I)
    if m and m.group(0) != text:
        a, b = m.start(), m.end()
    elif ":" in text:
        a, b = text.index(":") + 2, len(text)
    else:
        w = text.split()
        n = 3 if len(w) > 3 and w[-2].lower() in SMALL else 2
        a, b = len(" ".join(w[:-n])) + 1, len(text)
    return f"{esc(text[:a])}<span>{esc(text[a:b])}</span>{esc(text[b:])}"


# ---------------------------------------------------------------- content helpers
def paras(blocks):
    return [b["x"] for b in blocks if b["t"] == "p"]


def drop_staff_note(text):
    """The PDFs end with a note for staff ("clinical review is recommended before website publication"). Not for patients."""
    keep = []
    for s in re.split(r"(?<=[.!?]) +", text):
        if re.search(r"\bbefore (?:website )?publication\b", s, re.I):
            new = re.sub(r"\bbefore (?:website )?publication and ", "before ", s)
            new = re.sub(r" and (?:qualified )?clinical review before (?:website )?publication are\b", " is", new)
            new = re.sub(r"(?:;| and (?:should receive|requires)\b)[^;]*\bbefore (?:website )?publication\.?$", ".", new)
            s = "" if re.search(r"\bbefore (?:website )?publication\b", new, re.I) else new
        if s:
            keep.append(s)
    return " ".join(keep)


def table(blocks):
    return next((b for b in blocks if b["t"] == "table"), None)


def split(blocks):
    """(blocks before the first h3, [(h3, [blocks under it])])"""
    lead, groups = [], []
    for b in blocks:
        if b["t"] == "h3":
            groups.append((b["x"], []))
        elif groups:
            groups[-1][1].append(b)
        else:
            lead.append(b)
    return lead, groups


def p(t, cls=""):
    return f'<p class="{cls}">{esc(t)}</p>' if cls else f"<p>{esc(t)}</p>"


def tbl(t):
    head = "".join(f"<th>{esc(c)}</th>" for c in t["head"])
    rows = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>\n" for r in t["rows"])
    return f'<div class="ds-tw"><table class="ds-tbl"><thead><tr>{head}</tr></thead><tbody>\n{rows}</tbody></table></div>'


def prose(blocks):
    """Generic, order-keeping renderer. Used whenever a section has no special shape."""
    out, buf = [], []

    def flush():
        if buf:
            out.append(f'<div class="ds-prose">{"".join(buf)}</div>')
            buf.clear()

    for b in blocks:
        if b["t"] == "table":
            flush()
            out.append(tbl(b))
        elif b["t"] == "h3":
            buf.append(f'<h3 class="ds-sub">{esc(b["x"])}</h3>')
        else:
            buf.append(p(b["x"]))
    flush()
    return "".join(out)


def alert(title, blocks):
    return (f'<aside class="ds-alert"><i class="ds-i t2 "><svg viewBox="0 0 48 48" fill="currentColor" aria-hidden="true">'
            f'<use href="#hi-neurology"/></svg></i><div><h3>{esc(title_case(title))}</h3>'
            f'{"".join(p(x) for x in paras(blocks))}</div></aside>')


def is_warning(title):
    return bool(re.search(r"urgent|warning|emergency", title, re.I))


class Page:
    def __init__(self, slug):
        self.slug = slug
        self.doc = json.loads((HERE / "content" / f"{slug}.json").read_text(encoding="utf-8"))
        for sec in self.doc["sections"]:                         # a line that is only a reference number, like "[2]"
            sec["blocks"] = [b for b in sec["blocks"] if b["t"] != "p" or CITE.sub("", b["x"]).strip(" .")]
        cfg_path = HERE / "pages" / f"{slug}.json"
        if not cfg_path.exists():
            raise SystemExit(f"missing config {cfg_path} (run tools/new_page.py)")
        self.cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        self.short = self.cfg["short_name"]
        self.ask = self.short if re.search(r"surgery|therapy|resection|reoperation|\bLITT\b", self.short, re.I) else f"{self.short} surgery"
        self.cat_id = category(self.doc)
        self.cat = CATEGORIES[self.cat_id]
        self.icons = json.loads((TPL / "icons.json").read_text(encoding="utf-8"))
        self.missing = []

    def icon(self, group, i):
        lst = self.icons[group]
        return lst[i % len(lst)]

    def figure(self, name, width, height, cls="ds-fig", eager=False, caption=None):
        meta = self.cfg["images"][name]
        rel = f"assets/procedure/{self.slug}/{name}.webp"
        if not (SITE / rel).exists():
            self.missing.append(rel)
            rel = "assets/procedure/placeholder.svg"
        cap = meta.get("caption") if caption is None else caption
        load = 'fetchpriority="high"' if eager else 'loading="lazy"'
        cap_html = f"<figcaption>{esc(cap)}</figcaption>" if cap else ""
        return (f'<figure class="{cls}"><img src="{rel}" width="{width}" height="{height}" '
                f'alt="{esc(meta["alt"])}" {load} decoding="async">{cap_html}</figure>')

    def section(self, sid, tone, kick, sec, body):
        heading = self.cfg.get("headings", {}).get(str(sec["n"])) or two_tone(sec["title"], self.short)
        return (f'<section id="{sid}" class="ds ds--{tone} "><div class="mk-w"><header class="ds-head">'
                f'<i class="ds-i t{(sec["n"] % 3) + 1} ds-i--lg"><svg viewBox="0 0 48 48" fill="currentColor" '
                f'stroke="none" aria-hidden="true" focusable="false"><use href="#hx-{sid}"/></svg></i>'
                f'<div class="ds-ht"><p class="ds-kick">{kick}</p><h2>{heading}</h2></div></header>'
                f'<div class="ds-body">{body}</div></div></section>\n')

    # ------------------------------------------------------------ sections
    def hero(self):
        title = self.doc["title"]
        head, sep, tail = title.partition(" in India ")
        h1 = f"{esc(head)} <em>in India {esc(tail)}</em>" if sep else esc(title)
        sub = self.doc["subtitle"].split("|")[0].strip()
        wa = self.wa_link()
        ticks = "".join(f'<li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
                        f'aria-hidden="true"><path d="M5 12l5 5L19 7"/></svg>{esc(t)}</li>'
                        for t in ("Specialist opinions", "NABH- / JCI-accredited options", "Individualised planning"))
        return (f'<section class="sf-hero3 sf-hbk"><div class="sf-w sf-h3Grid"><div class="sf-h3Txt">'
                f'<p class="sf-h3Kick">{esc(title_case(self.doc["series"].split("/")[0].strip().lower()))}</p>'
                f'<h1>{h1}</h1><p class="sf-h3Sub">{esc(sub)}</p><p class="sf-h3Btns">'
                f'<a class="n-btn gold" href="#enquiry">Request an Opinion<i class="ar">&rarr;</i></a>'
                f'<a class="sf-h3Wa" href="{wa}" target="_blank" rel="noopener">WhatsApp Us</a></p>'
                f'<ul class="sf-h3Ticks">{ticks}</ul></div>'
                + self.figure("hero", 900, 900, "sf-h3Media sf-h3Plate", eager=True, caption="")
                + "</div></section>\n")

    def overview(self, sec):
        text = paras(sec["blocks"])
        heading = self.cfg.get("headings", {}).get("1") or two_tone(sec["title"], self.short)
        form = (TPL / "enquiry.html").read_text(encoding="utf-8").replace(
            "ACDF (Cervical Discectomy &amp; Fusion)", esc(self.short))
        if "options" in self.cat:
            form = re.sub(r"(<option>" + re.escape(esc(self.short)) + r"</option>)(?:<option>[^<]*</option>)+",
                          lambda m: m[1] + "".join(f"<option>{esc(o)}</option>" for o in self.cat["options"]), form)
        return (f'<section class="sf-sec" id="overview"><div class="sf-w sf-ov"><div><div class="sf-h">'
                f'<p class="sf-eye">Overview</p><h2>{heading}</h2></div>{p(text[0], "sf-p")}'
                + self.figure("surgical", 1560, 650, "ac-box ac-figIn")
                + "".join(f'<h3 class="sf-ovH">{esc(b["x"])}</h3>' if b["t"] == "h3" else p(b["x"], "sf-p")
                          for b in sec["blocks"] if b["t"] in ("p", "h3") and b["x"] != text[0])
                + f"</div>{form}</div></section>\n")

    def facts(self, sec):
        t, pills = table(sec["blocks"]), self.cfg.get("fact_pills", [])
        if len(pills) != len(t["rows"]):
            raise SystemExit(f"{self.slug}: fact_pills has {len(pills)} items, facts table has {len(t['rows'])} rows")
        rows = "".join(
            f'<tr><th scope="row"><i class="ac-c{i % 2 + 1}">{self.icon("facts", i)}</i>{esc(r[0])}</th>'
            f'<td>{esc(r[1])}</td><td class="ac-ftC"><span class="ac-pill ac-c{i % 2 + 1}">{esc(pills[i])}</span></td></tr>'
            for i, r in enumerate(t["rows"]))
        lead = "".join(p(x, "sf-lead") for x in paras(sec["blocks"]))
        n = len(t["rows"])                                    # phone header says "12 Total" unless told otherwise
        total = "" if n == 12 else f' data-total="{n}"'
        heading = self.cfg.get("headings", {}).get("2") or two_tone(sec["title"], self.short)
        return (f'<section class="sf-sec sf-tint" id="facts"><div class="sf-w"><div class="sf-h">'
                f'<p class="sf-eye">At a glance</p><h2>{heading}</h2>{lead}</div><div class="ac-ftW">'
                f'<table class="ac-ft"><caption class="sr">{esc(sec["title"])}</caption><thead><tr{total}>'
                f'<th scope="col">{esc(t["head"][0])}</th><th scope="col">{esc(t["head"][1])}</th>'
                f'<th scope="col" class="ac-ftC"><span class="sr">In short</span></th></tr></thead>'
                f'<tbody>{rows}</tbody></table></div></div></section>\n')

    def anatomy(self, sec):
        lead, groups = split(sec["blocks"])
        acc = "".join(
            f'<details class="ds-acc"><summary><i class="acc-i t{i % 2 + 1}"><svg viewBox="0 0 48 48" fill="currentColor" '
            f'aria-hidden="true"><use href="#{"hi-nerve" if i % 2 == 0 else "hi-neurology"}"/></svg></i>'
            f'<h3>{esc(title_case(h))}</h3><span class="acc-t"><span class="mo">Read more</span>'
            f'<span class="ml">Read less</span></span></summary>{"".join(p(x) for x in paras(bs))}</details>'
            for i, (h, bs) in enumerate(groups))
        text = paras(lead)
        tables = [b for b in sec["blocks"] if b["t"] == "table"]         # a table needs the full width, below both columns
        wide = f'<div style="margin-top:34px">{prose(tables)}</div>' if tables else ""
        return self.section("s3", "alt", "Anatomy", sec,
                            f'<div class="ds-two"><div>{self.figure("before", 736, 494)}</div><div class="ds-stack">'
                            + "".join(p(x, "ds-lede") for x in text) + acc + "</div></div>" + wide)

    def conditions(self, sec):
        t = table(sec["blocks"])
        words = [("disc", "hc1"), ("degenerat", "hc2"), ("stenosis", "hc3"), ("myelopathy", "hc4"),
                 ("ossification|OPLL", "hc5"), ("spondylo|instability", "hc6"), ("deformity|kyphosis", "hc7"),
                 ("trauma|fracture", "hc8"), ("tumour|infection", "hc9")]
        cards = ""
        for i, r in enumerate(t["rows"]):
            ic = next((s for w, s in words if re.search(w, r[0], re.I)), f"hc{i % 9 + 1}")
            if "cond_icons" in self.cat:
                ic = self.cat["cond_icons"][i % len(self.cat["cond_icons"])]
            cards += (f'<div class="ds-cond"><svg viewBox="0 0 48 48" fill="currentColor" aria-hidden="true">'
                      f'<use href="#{ic}"/></svg><div><b>{esc(r[0])}</b><span>{esc(r[1])}</span></div></div>')
        notes = "".join(p(x, "ds-note") for x in paras(sec["blocks"]))
        n = len(t["rows"])                                    # 3 columns only when the rows come out full
        layout = 'class="ds-conds"' if n % 3 == 0 else f'class="ds-conds ds-conds--2" style="--rows:{(n + 1) // 2}"'
        return self.section("s4", "plain", "Conditions", sec, f'<div {layout}>{cards}</div>{notes}')

    def candidate(self, sec):
        lead, groups = split(sec["blocks"])
        body = prose(lead) + "".join(alert(h, bs) if is_warning(h) else prose([{"t": "h3", "x": h}] + bs)
                                     for h, bs in groups)
        return self.section("s5", "alt", "Candidacy", sec, body)

    def procedure(self, sec):
        lead, groups = split(sec["blocks"])
        after = []
        lead = [b for b in lead if b["t"] != "p" or CITE.sub("", b["x"]).strip(" .")]
        if not groups and len(lead) > 1 and all(b["t"] == "p" for b in lead):     # steps written as plain lines
            named = [re.match(r"([A-Z][^:.;]{3,60}): *(\S.*)", x, re.S) for x in paras(lead)]
            if not any(named):                                                   # "Planning. The team ..." in every line
                dots = [re.match(r"([A-Z][^:.;]{3,45})\. +([A-Z].*)", x, re.S) for x in paras(lead)]
                named = dots if all(dots) else named
            last = max((i for i, m in enumerate(named) if m), default=len(lead))
            for i, (m, b) in enumerate(zip(named, lead)):
                if m:
                    groups.append((m[1], [{"t": "p", "x": m[2][0].upper() + m[2][1:]}]))
                elif i > last:                                                   # a closing line below the steps
                    after.append(b)
                else:
                    groups.append(("", [b]))
            lead = []
        shots = ""
        for i, s in enumerate(self.cfg["step_shots"], 1):
            fig = self.figure(f"step-{i}", 346, 310, "x", caption="")
            img = fig[fig.index("<img"): fig.index("</figure>")]
            n, label = (s["first_step"], s["label"]) if self.cat_id == "spine-surgery" else (i, f"Picture {i}")
            shots += (f'<li data-n="{n}">{img}<span><em>{esc(label)}</em>'
                      f'{esc(s["caption"])}</span></li>')
        steps = "".join("<li>" + (f'<b>{esc(re.sub(r"^(?:Step|Stage|Phase) +[0-9]+ *[–—-] *", "", h))}</b>' if h else "") +
                        f'{"".join(p(x) for x in paras(bs))}</li>' for h, bs in groups)
        return self.section("s8", "plain", "Procedure", sec,
                            f'{prose(lead)}<ul class="ds-shots">{shots}</ul><ol class="ds-steps">{steps}</ol>{prose(after)}')

    def types(self, sec):
        lead, groups = split(sec["blocks"])
        fig, t = self.figure("after", 792, 494), table(sec["blocks"])
        note = ""
        if t and groups and table(groups[-1][1]) is t:       # table sits after the last type (doc 006 shape)
            last_h, last_bs = groups[-1]
            i = last_bs.index(t)
            groups[-1] = (last_h, last_bs[:i])
            after = last_bs[i + 1:]
            side = tbl(t)
            note = "".join(p(x, "ds-note") for x in paras(after))   # full width, under both columns
            cards, extra = groups, []
        else:                                                # table first, notes under h3 (doc 007 shape)
            side = tbl(t) if t else ""
            cards, extra = [], groups
        arts = "".join(f'<article class="ds-type"><h3>{esc(title_case(h))}</h3>{"".join(p(x) for x in paras(bs))}</article>'
                       for h, bs in cards)
        if t in lead:                                        # text before the table stays above, text after it below
            at = lead.index(t)
            body = prose(lead[:at])
            note = "".join(p(x, "ds-note") for x in paras(lead[at + 1:]))
        else:
            body = prose(lead)
        if arts:
            body += f'<div class="ds-types">{arts}</div>'
        body += (f'<div class="ds-two ds-two--fig"><div>{fig}'
                 + "".join(f'<h3 class="ds-sub">{esc(title_case(h))}</h3>{"".join(p(x) for x in paras(bs))}' for h, bs in extra)
                 + f"</div><div>{side}</div></div>{note}")
        return self.section("s9", "alt", self.cat.get("types_label", "Types and implants"), sec, body)

    def complex_(self, sec):
        lead, groups = split(sec["blocks"])
        if len(groups) == 1:                                 # one card alone looks empty: plain text with a sub-heading
            return self.section("s11", "alt", "Complex cases", sec, prose(sec["blocks"]))
        cards = "".join(f'<div class="ds-card"><i class="ds-i t{i % 3 + 1} ">{self.icon("s11", i)}</i>'
                        f'<h3>{esc(title_case(h))}</h3>{"".join(p(x) for x in paras(bs))}</div>'
                        for i, (h, bs) in enumerate(groups))
        return self.section("s11", "alt", "Complex cases", sec, prose(lead) + (f'<div class="ds-duo">{cards}</div>' if groups else ""))

    def recovery(self, sec):
        lead, groups = split(sec["blocks"])
        t = table(lead)
        line = "".join(f'<li><i class="ds-i t{i % 3 + 1} ">{self.icon("s14", i)}</i><b>{esc(r[0])}</b>'
                       f'<span>{esc(r[1])}</span></li>' for i, r in enumerate(t["rows"]))
        after = "".join(p(x) for x in paras(lead))
        for h, bs in groups:                                 # other sub-headings join the text column
            if not is_warning(h):
                after += f'<h3 class="ds-sub">{esc(h)}</h3>' + "".join(p(x) for x in paras(bs))
        warn = "".join(alert(h, bs) for h, bs in groups if is_warning(h))
        if not warn:                                         # nothing for the second column: use the full width
            return self.section("s14", "plain", "Recovery", sec,
                                f'<ol class="ds-time">{line}</ol><div class="ds-prose" style="margin-top:44px">{after}</div>')
        return self.section("s14", "plain", "Recovery", sec,
                            f'<ol class="ds-time">{line}</ol><div class="ds-duo ds-duo--after"><div class="ds-prose">{after}</div>{warn}</div>')

    def why(self, sec):
        lead, groups = split(sec["blocks"])
        cards = "".join(f'<div class="ds-glass"><i class="ds-i t4 ">{self.icon("s15", i)}</i><h3>{esc(title_case(h))}</h3>'
                        f'{"".join(p(x) for x in paras(bs))}</div>' for i, (h, bs) in enumerate(groups))
        return self.section("s15", "navy", "Why India", sec,
                            "".join(p(x, "ds-lede") for x in paras(lead)) + f'<div class="ds-why{"" if len(groups) % 3 == 0 else " ds-why--rows"}">{cards}</div>')

    def cost(self, sec):
        t = table(sec["blocks"])
        if not t:                                             # a few PDFs describe the cost in sentences only
            return self.section("s16", "plain", "Cost", sec, prose(sec["blocks"]))
        at = sec["blocks"].index(t)
        tick = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
                'aria-hidden="true"><path d="M5 12l5 5L19 7"/></svg>')
        cols = ""
        for i, cls in enumerate(("in", "out")):
            items = "".join(f"<li>{tick}{esc(r[i])}</li>" for r in t["rows"])
            cols += (f'<div class="ds-card ds-cost--{cls}"><h3><i class="ds-i t{3 - i} ">{self.icon("s16", i)}</i>'
                     f'{esc(title_case(t["head"][i]))}</h3><ul>{items}</ul></div>')
        return self.section("s16", "plain", "Cost", sec,
                            prose(sec["blocks"][:at]) + f'<div class="ds-duo ds-cost">{cols}</div>'
                            + "".join(p(x, "ds-note") for x in paras(sec["blocks"][at + 1:])))

    def choosing(self, sec):
        text = paras(sec["blocks"])
        body = (f'<div class="ds-callout"><i class="ds-i t2 ds-i--lg"><svg viewBox="0 0 48 48" fill="currentColor" '
                f'aria-hidden="true"><use href="#hc-steth"/></svg></i><div>{p(text[0], "ds-lede")}'
                f'{"".join(p(x) for x in text[1:])}</div></div>')
        return self.section("s17", "alt", "Choosing", sec, body)

    def journey(self, sec):
        lead, groups = split(sec["blocks"])
        items = "".join(f'<li><span class="ds-jn">{i + 1}</span><div class="ds-card"><i class="ds-i t{i % 3 + 1} ">'
                        f'{self.icon("s18", i)}</i><h3>{esc(title_case(h))}</h3>{"".join(p(x) for x in paras(bs))}</div></li>'
                        for i, (h, bs) in enumerate(groups))
        return self.section("s18", "plain", "Your journey", sec, prose(lead) + (f'<ol class="ds-journey">{items}</ol>' if groups else ""))

    def advantages(self, sec):
        # "advantages" in pages/<slug>.json = wording the owner approved in place of the PDF text
        text = self.cfg.get("advantages") or paras(sec["blocks"])
        body = p(text[0], "ds-lede") + prose([{"t": "p", "x": x} for x in text[1:-1]]) + p(text[-1], "ds-key")
        return self.section("s19", "alt", "Our support", sec, body)

    def faq(self, sec):
        _, groups = split(sec["blocks"])
        qs = "".join(f'<details{" open" if i == 0 else ""}><summary>{esc(re.sub(r"^[0-9]+[.] *", "", h))}</summary>'
                     f'{"".join(p(x) for x in paras(bs))}</details>' for i, (h, bs) in enumerate(groups))
        return (f'<section id="s20" class="ds ds--plain "><div class="mk-w"><header class="ds-head ds-head--c">'
                f'<p class="ds-kick">FAQ&#39;s</p><h2>Frequently Asked <span>Questions</span> <small>About {esc(self.short)}</small></h2>'
                f'</header><div class="ds-faq">{qs}</div></div></section>\n')

    def cta(self, sec):
        text = [b["x"] for b in sec["blocks"] if b.get("x")]     # a bold line in the PDF is text here, not a heading
        heading = self.cfg.get("headings", {}).get(str(sec["n"])) or two_tone(sec["title"], self.short)
        body, last = [drop_staff_note(x) for x in (text[:-1] or text)], drop_staff_note(text[-1]) if len(text) > 1 else ""
        note = p(last, "ds-ctaNote") if last else ""
        return (f'<section id="s21" class="ds-cta"><div class="mk-w ds-ctaGrid">'
                f'<p class="ds-kick" style="justify-content:center;color:#fff;margin:0 0 12px">Expert Opinion</p>'
                f'<h2>{heading}</h2>{"".join(p(x) for x in body if x)}<p class="ds-ctaBtns">'
                f'<a class="n-btn gold" href="#enquiry">Request an Opinion<i class="ar">&rarr;</i></a>'
                f'<a class="ds-ctaWa" href="{self.wa_link()}" target="_blank" rel="noopener">WhatsApp Us</a></p>'
                f'{note}</div></section>\n')

    def refs(self, sec):
        items = "".join(f'<li>{esc(r["text"])} <a href="{esc(r["url"])}" target="_blank" '
                        f'rel="noopener nofollow">View reference</a></li>\n' for r in self.doc["refs"])
        out = self.section("s22", "plain", "References", sec,
                           f'<ol class="ds-refs" style="--rows:{(len(self.doc["refs"]) + 1) // 2}">\n{items}</ol>')
        return out.replace('href="#hx-s22"', 'href="#hx-s21"')     # the approved references icon

    def wa_link(self):
        msg = f"Hello,\n\nI want a medical opinion for {self.ask} in India.\n\nThank you"
        return "https://api.whatsapp.com/send?phone=919860755000&amp;text=" + quote(msg)

    # ------------------------------------------------------------ page
    # (title keyword, renderer, fixed section id, background, label). First match wins.
    KINDS = [
        (r"frequently", "faq"), (r"references", "refs"), (r"personalised medical opinion", "cta"),
        (r"^overview", "overview"), (r"facts", "facts"), (r"advantages", "advantages"),
        (r"planning.*journey", "journey"), (r"choosing", "choosing"), (r"^cost", "cost"),
        (r"why choose", "why"), (r"recovery", "recovery"), (r"performed", "procedure"),
        (r"complex|revision", "complex_"), (r"^understanding", "anatomy"),
        (r"conditions (treated|considered)|clinical situations", "conditions"), (r"candidate", "candidate"),
        (r"^types", "types"),
        (r"alternative|non-surgical", ("s6", "plain", "Alternatives")),
        (r"diagnos|investigation", ("s7", "alt", "Diagnosis")),
        (r"technolog", ("s10", "plain", "Technology")),
        (r"success|outcome", ("s12", "plain", "Outcomes")),
        (r"risk|safety", ("s13", "alt", "Safety")),
    ]

    # every document has these 22 sections in this order, so the number decides; titles are only used for other documents
    ORDER = ["overview", "facts", "anatomy", "conditions", "candidate", "alternative", "diagnos", "procedure", "types",
             "technolog", "complex_", "outcome", "risk", "recovery", "why", "cost", "choosing", "journey", "advantages",
             "faq", "cta", "refs"]

    @classmethod
    def kind(cls, doc, sec):
        """The layout for one section, or None."""
        if len(doc["sections"]) == len(cls.ORDER):
            name = cls.ORDER[sec["n"] - 1]
            return name if hasattr(cls, name) else next(how for p, how in cls.KINDS if name in p)
        return next((how for p, how in cls.KINDS if re.search(p, sec["title"], re.I)), None)

    def render(self, sec):
        out = self._render(sec)
        for old, new in self.cat.get("section_icons", {}).items():
            out = out.replace(f'href="#{old}"', f'href="#{new}"')
        return out

    def _render(self, sec):
        how = self.kind(self.doc, sec)
        if isinstance(how, str):
            return getattr(self, how)(sec)
        if how:
            sid, tone, label = how
            return self.section(sid, tone, label, sec, prose(sec["blocks"]))
        print(f"  note: {self.slug}: section {sec['n']} '{sec['title']}' used the plain layout")
        return self.section("s13", "plain", "Guide", sec, prose(sec["blocks"]))

    def head(self):
        seo = self.doc["seo"]
        title, desc = seo["Meta title"], seo["Meta description"]
        url = f"{DOMAIN}/{self.cat_id}/{self.slug}/"
        keys = ", ".join([seo.get("Primary keyword", "")] + re.split(r"[;,] *", seo.get("Secondary keywords", "")))
        robots = "index,follow" if self.cfg.get("publish") else "noindex,nofollow"
        schema = {"@context": "https://schema.org", "@graph": [
            {"@type": "MedicalWebPage", "name": seo["H1"], "url": url, "description": desc,
             "about": {"@type": "MedicalProcedure", "name": self.short}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
                {"@type": "ListItem", "position": 2, "name": self.cat["name"],
                 "item": DOMAIN + self.cat["link"]},
                {"@type": "ListItem", "position": 3, "name": self.short, "item": url}]}]}
        meta = lambda kind, name, val: f'<meta {kind}="{name}" content="{esc(val)}">'
        return "\n".join([
            f"<title>{esc(title)}</title>", meta("name", "description", desc), meta("name", "keywords", keys),
            meta("name", "robots", robots), meta("name", "author", "Dr. Dheeraj Bojwani"),
            meta("property", "og:url", url), meta("property", "og:title", title),
            meta("property", "og:description", desc), meta("property", "og:type", "article"),
            meta("property", "og:image", f"{DOMAIN}/assets/procedure/{self.slug}/hero.webp"),
            meta("name", "twitter:card", "summary"), f'<link rel="canonical" href="{url}">',
            '<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False) + "</script>"])

    def build(self):
        top = (TPL / "top.html").read_text(encoding="utf-8").replace("{{HEAD}}", self.head())
        bottom = (TPL / "bottom.html").read_text(encoding="utf-8")
        bottom = bottom.replace("Free Opinion", "Expert Opinion")
        for old in ("ACDF%20surgery", "Cervical%20Spine%20Surgery"):
            bottom = bottom.replace(old, quote(self.ask))
        sections = self.doc["sections"]
        first = [s for s in sections if re.search(r"^overview|facts", s["title"], re.I)]
        rest = [s for s in sections if s not in first]
        crumb = (f'<div class="n-crumb" role="navigation" aria-label="Breadcrumb"><ol class="n-wrap"><li><a href="/">Home</a></li>'
                 f'<li><a href="{self.cat["link"]}">{self.cat["name"]}</a></li>'
                 f'<li aria-current="page">{esc(self.short)}</li></ol></div>')
        body, in_body = [], False
        for s in rest:
            if re.search("personalised medical opinion|references", s["title"], re.I) and in_body:
                pass                                          # CTA + references stay in the same wrapper
            in_body = True
            body.append(self.render(s))
        main = (f'<main>\n{crumb}\n<div class="mk">\n{self.hero()}{"".join(self.render(s) for s in first)}'
                f'<div class="mk-body ds-root"><div class="ds-wrap">{"".join(body)}</div></div></div>\n</main>')
        main = re.sub(r"<p>\s*\.?\s*</p>", "", CITE.sub("", main))    # a line that held only a bracket number
        top = top.replace('href="assets/procedure/procedure.css" rel="stylesheet">',
                          'href="assets/procedure/procedure.css" rel="stylesheet">\n'
                          '<link href="assets/procedure/pages.css" rel="stylesheet">\n'
                          '<script src="assets/procedure/pages.js" defer></script>')
        page = top + main + bottom

        used = set(re.findall(r'href="#([\w-]+)"', page))
        symbols = re.findall(r"<symbol .*?</symbol>", (TPL / "symbols.svg").read_text(encoding="utf-8"), re.S)
        keep = "".join(s for s in symbols if re.search(r'id="([^"]+)"', s)[1] in used)
        page = page.replace("{{SPRITE}}", f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{keep}</defs></svg>')

        # pages live two folders deep, so relative links need ../../
        page = re.sub(r'\b(href|src|action)="(?!https?:|//|/|#|mailto:|tel:|data:|javascript:|\.\./)([^"]+)"',
                      rf'\1="{PREFIX}\2"', page)
        out = SITE / self.cat_id / self.slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(soft_breaks(page), encoding="utf-8")
        print(f"built {out.relative_to(SITE.parent)}  ({len(page) // 1024} KB, {len(self.missing)} images missing)")


def placeholder():
    (SITE / "assets" / "procedure" / "placeholder.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600"><rect width="800" height="600" fill="#F6F9FC"/>'
        '<rect x="12" y="12" width="776" height="576" fill="none" stroke="#B9CBE0" stroke-width="3" stroke-dasharray="14 12"/>'
        '<text x="400" y="312" text-anchor="middle" font-family="Inter,Arial" font-size="36" fill="#48607D">Image coming soon</text></svg>',
        encoding="utf-8")


if __name__ == "__main__":
    placeholder()
    slugs = sys.argv[1:] or [f.stem for f in sorted((HERE / "content").glob("*.json"))]
    failed = []
    for slug in slugs:
        try:
            Page(slug).build()
        except (SystemExit, Exception) as e:                 # one bad page must not stop a batch
            failed.append(slug)
            print(f"ERROR {slug}: {e!r}")
    sys.exit(1 if failed else 0)
