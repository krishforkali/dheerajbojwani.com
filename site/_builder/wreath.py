"""Gold laurel wreaths for the highlight box on doctor pages, drawn here as SVG (own artwork, no stock pictures).
svg(style, mark) -> inline SVG; mark is a short text ("60+") or the name of an icon in MARKS."""
from math import cos, sin, radians

# leaf outlines along +x, length 1, half width 1 (scaled below); upper half and lower half get different golds
LEAF = {"laurel": "Q.45 {s}1.25 1 0", "olive": "Q.5 {s}1 1 0", "round": "C.15 {s}1.35 .8 {s}1.35 1 0", "tip": "C.1 {s}1.3 .55 {s}1.1 1 0", "wheat": "C.3 {s}1.4 .75 {s}.7 1 0"}
# n leaves a side, l/w leaf length and half width, out/inn angles away from the stem (None = no leaf on that side), b/t gap at bottom and top in degrees
STYLES = {
 "classic":  dict(leaf="laurel", n=9, l=17, w=4.2, out=34, inn=34, b=10, t=10),
 "bow":      dict(leaf="laurel", n=8, l=18, w=4.6, out=38, inn=30, b=16, t=16, foot="bow"),
 "full":     dict(leaf="tip", n=9, l=21, w=5.4, out=46, inn=28, b=12, t=20, foot="berries"),
 "victory":  dict(leaf="laurel", n=7, l=22, w=5.2, out=42, inn=36, b=12, t=52, foot="cross", berry=1),
 "branches": dict(leaf="tip", n=8, l=18, w=4.4, out=36, inn=30, b=26, t=28),
 "olive":    dict(leaf="olive", n=9, l=20, w=3.3, out=40, inn=34, b=12, t=16, berry=2, foot="cross"),
 "round":    dict(leaf="round", n=8, l=15, w=4.6, out=44, inn=40, b=14, t=14, foot="gem"),
 "star":     dict(leaf="laurel", n=8, l=19, w=5, out=30, inn=None, b=10, t=24, top="star", foot="berries"),
 "spray":    dict(leaf="tip", n=8, l=17, w=4.4, out=36, inn=32, b=14, t=14, foot="spray"),
 "beaded":   dict(leaf="laurel", n=9, l=18, w=4.4, out=32, inn=None, b=12, t=12, beads=1, foot="gem"),
 "wheat":    dict(leaf="wheat", n=11, l=14, w=3.6, out=26, inn=26, b=14, t=34, foot="bow"),
}
I = lambda d: f'<g fill="none" stroke="#8a6500" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" transform="translate(43.200 42.200) scale(1.4)">{d}</g>'
MARKS = {
 "cup": I('<path d="M7 4h10v5a5 5 0 0 1-10 0zM7 5.500H4V7a3 3 0 0 0 3.200 3M17 5.500h3V7a3 3 0 0 1-3.200 3M12 14v3.500M8.500 20.500h7M9.500 20.500c0-2 1-3 2.500-3s2.500 1 2.500 3"/>'),
 "medal": I('<circle cx="12" cy="15" r="5.500"/><path d="M8.500 10.500 5.500 3h4l2.500 5.500L14.500 3h4l-3 7.500M12 12.800v4.400"/>'),
 "clock": I('<circle cx="12" cy="13" r="8"/><path d="M12 8.500V13l3 2M9.500 2.500h5"/>'),
 "star": I('<path d="m12 3 2.700 5.600 6.100.8-4.500 4.200 1.100 6.100L12 16.800l-5.400 2.900 1.100-6.100-4.500-4.200 6.100-.8z"/>'),
 "shield": I('<path d="M12 3 5 5.500v5.500c0 4.500 3 7.800 7 9.500 4-1.700 7-5 7-9.500V5.500z"/><path d="m9 11.500 2.200 2.200L15.200 9.700"/>'),
 "book": I('<path d="M12 6.500C10 5 7 4.500 3.500 5v13c3.500-.5 6.500 0 8.500 1.500 2-1.500 5-2 8.500-1.500V5C17 4.500 14 5 12 6.500zM12 6.500v13"/>'),
 "brain": I('<path d="M12 5a3 3 0 0 0-5.600-1.400A3 3 0 0 0 4 7.500 3.500 3.500 0 0 0 3.500 13 3.500 3.500 0 0 0 6 18.500 3 3 0 0 0 12 19zM12 5a3 3 0 0 1 5.600-1.400A3 3 0 0 1 20 7.500a3.500 3.500 0 0 1 .5 5.500 3.500 3.500 0 0 1-2.500 5.500A3 3 0 0 1 12 19z"/>'),
 "cap": I('<path d="m2.500 9 9.500-4.500L21.500 9 12 13.500zM6.500 11v5c1.500 1.500 3.500 2.200 5.500 2.200s4-.7 5.500-2.200v-5M21.500 9v5.500"/>'),
}
R, C = 43, 60
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".") if "." in f"{v:.1f}" else f"{v:.1f}"


def svg(style, mark):
    s = STYLES[style]; o = []; dot = lambda x, y, r: f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="#d9a21b"/>'
    at = lambda a, r=R: (C + r * cos(radians(a)), C + r * sin(radians(a)))
    def leaf(x, y, rot, l, w):
        def half(sign, fill):
            p = LEAF[s["leaf"]].format(s=sign); n = []
            nums = p[1:].split(); n = [f(float(v) * (l if i % 2 == 0 else w)) for i, v in enumerate(nums)]
            return f'<path d="M0 0{p[0]}{" ".join(n)}z" fill="{fill}"/>'
        o.append(f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)})">{half("-", "url(#wg)")}{half("", "#b57f0a")}</g>')
    a0, a1 = 90 - s["b"], -90 + s["t"]; (x0, y0), (x1, y1) = at(a0 + 4), at(a1)
    o.append(f'<path d="M{f(x0)} {f(y0)}A{R} {R} 0 0 0 {f(x1)} {f(y1)}" fill="none" stroke="#a87408" stroke-width="1.300" stroke-linecap="round"/>')
    for i in range(s["n"]):
        k = i / (s["n"] - 1); a = a0 + (a1 + 12 - a0) * k; z = 1 - .28 * k; x, y = at(a)
        if s["inn"] is not None: leaf(x, y, a - 90 - s["inn"], s["l"] * z * .86, s["w"] * z * .92)
        leaf(x, y, a - 90 + s["out"], s["l"] * z, s["w"] * z)
        if s.get("berry") and i % (3 - s["berry"] % 2 * 0) == 1: o.append(dot(*at(a - 5, R + 8.5), 1.7)); o.append(dot(*at(a - 9, R + 10), 1.4))
        if s.get("beads"): o.append(dot(*at(a - 4, R - 6), 1.5))
    x, y = at(a1 + 2); leaf(x, y, a1 - 90, s["l"] * .72, s["w"] * .72)
    side = "".join(o); extra = ""; bx, by = C, C + R
    foot = s.get("foot")
    if foot == "bow": extra = f'<path d="M{bx} {by}c-5-7-15-6-15-1s10 6 15 1c5-7 15-6 15-1s-10 6-15 1z" fill="url(#wg)" stroke="#a87408" stroke-width=".8"/><path d="M{bx-1} {by+1}l-8 11 1.500-5M{bx+1} {by+1}l8 11-1.500-5" fill="none" stroke="#b57f0a" stroke-width="2" stroke-linecap="round"/><circle cx="{bx}" cy="{by}" r="2.600" fill="#8a6500"/>'
    if foot == "berries": extra = dot(bx, by - 1, 2.6) + dot(bx - 5, by + 3, 2) + dot(bx + 5, by + 3, 2) + dot(bx, by + 6, 1.7)
    if foot == "cross": extra = f'<path d="M{bx-9} {by-1.5}Q{bx} {by} {bx+9} {by+8}M{bx+9} {by-1.5}Q{bx} {by} {bx-9} {by+8}" fill="none" stroke="#a87408" stroke-width="1.700" stroke-linecap="round"/>'
    if foot == "gem": extra = f'<path d="M{bx} {by-6}l5 6-5 6-5-6z" fill="url(#wg)" stroke="#a87408" stroke-width=".8"/>' + dot(bx - 9, by, 1.5) + dot(bx + 9, by, 1.5)
    if foot == "spray":
        m = o[:]; o.clear()
        for i in range(4): leaf(bx + 3 + i * 6, by + 7 + i * .6, -24, 9, 2.6); leaf(bx + 3 + i * 6, by + 7 + i * .6, 30, 9, 2.6)
        side = "".join(m) + "".join(o); extra = dot(bx, by + 6, 2.4)
    if s.get("top") == "star": extra += '<path d="m60 9 2.600 5.400 5.900.8-4.300 4.100 1.100 5.900L60 22.400l-5.300 2.800 1.100-5.900-4.300-4.100 5.900-.8z" fill="url(#wg)" stroke="#a87408" stroke-width=".7"/>'
    mid = MARKS.get(mark) or f'<text x="60" y="61" text-anchor="middle" dominant-baseline="central" font-size="{25 if len(mark) < 4 else 21}" font-weight="700" fill="#7a5900">{mark}</text>'
    return ('<svg class="dp-wreath" viewBox="0 0 120 120" aria-hidden="true"><defs><linearGradient id="wg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe38a"/><stop offset=".5" stop-color="#eebc33"/><stop offset="1" stop-color="#cf960f"/></linearGradient>'
            f'<g id="wl">{side}</g></defs><use href="#wl"/><use href="#wl" transform="matrix(-1 0 0 1 120 0)"/>{extra}{mid}</svg>')
