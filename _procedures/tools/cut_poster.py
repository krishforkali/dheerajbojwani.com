"""Cut one poster (2 columns x 4 rows, numbered panels) into 8 clean pictures.

Two grids are known. "Shaped" (Neuro_041 and later): bordered panels that already have the shape of their place on the
page (square hero, wide surgical view). "Equal" (Neuro_017 to 040): 8 panels of one size.

Usage:  python _procedures/tools/cut_poster.py <poster.png> <output folder>
Writes  1.png ... 8.png. Header, number badges and caption strips are removed; nothing is redrawn.
Stops with a message when the grid is not the expected one.
"""
import sys
from pathlib import Path
import cv2
import numpy as np


def edges(area, axis):
    """How strongly each row (axis 0) or column (axis 1) differs from the next one, over its whole length."""
    return np.median(np.abs(np.diff(area.astype(int), axis=axis)), axis=1 - axis)


def nearest(score, level):
    hits = np.flatnonzero(score >= level)
    return int(hits[0]) if len(hits) else None


def common(values, name, pick):
    """All panels have the same size: take the agreed value, not one odd measurement."""
    good = [v for v in values if v is not None]
    if len(good) < 4:
        raise SystemExit(f"cannot find the {name} of the panels")
    best = max(good, key=lambda v: (sum(abs(v - w) <= 6 for w in good), pick * v))
    return pick * max(pick * v for v in good if abs(v - best) <= 6)


def badges(img):
    h, w = img.shape[:2]
    _, _, st, ce = cv2.connectedComponentsWithStats((img.max(2) < 95).astype(np.uint8))
    s = w / 1530
    b = [(int(c[0]), int(c[1])) for t, c in zip(st[1:], ce[1:])
         if 34 * s <= t[2] <= 62 * s and abs(t[2] - t[3]) <= 5 * s and t[4] > .5 * t[2] * t[3] and c[1] > .055 * h]
    left = sorted((x for x in b if x[0] < .11 * w), key=lambda x: x[1])
    right = sorted((x for x in b if .487 * w < x[0] < .585 * w), key=lambda x: x[1])
    if len(left) != 4 or len(right) != 4:
        raise SystemExit(f"expected 4 + 4 number badges, found {len(left)} + {len(right)}")
    return [p for pair in zip(left, right) for p in pair]


# the shaped grid at 1530 pixels wide: x, y, width, height of panels 1 to 8, caption strip included
SHAPED = [(76, 110, 642, 677), (779, 277, 710, 343), (42, 805, 710, 510), (779, 805, 710, 510),
          (88, 1332, 617, 652), (826, 1332, 617, 652), (88, 2001, 617, 652), (826, 2001, 617, 652)]


def shaped(img):
    """The 8 bordered panels of the shaped grid with their caption line, or None when this poster has another grid."""
    c = img.astype(int)
    grey = ((c.max(2) < 205) & (c.max(2) - c.min(2) < 40)).astype(np.uint8)
    across = cv2.morphologyEx(grey, cv2.MORPH_OPEN, np.ones((1, 300), np.uint8))
    down = cv2.morphologyEx(grey, cv2.MORPH_OPEN, np.ones((200, 1), np.uint8))
    _, _, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(across | down, np.ones((3, 3), np.uint8)))
    found = []
    for want in SHAPED:
        near = [t[:4] for t in st[1:] if max(abs(int(a) - b) for a, b in zip(t[:4], want)) <= 60]
        if len(near) != 1:
            return None
        x, y, w, h = map(int, near[0])
        zone = across[y + int(h * .80): y + h - 14, x + 8:x + w - 8].mean(1)
        line = np.flatnonzero(zone > .8)
        if len(line):
            end = y + int(h * .80) + int(line[0])
        else:                                                # caption below the panel, or its line is too pale to see
            end = y + h - (0 if h < want[3] - 25 else 36)
        found.append((x, y, w, end))
    return found


def cut_shaped(img, small, scale, panels, out):
    out.mkdir(parents=True, exist_ok=True)
    m = 5                                                    # stay clear of the border line
    for n, (x, y, w, line) in enumerate(panels, 1):
        area = small[y:y + 60, x:x + 60].max(2) < 110
        _, _, st, ce = cv2.connectedComponentsWithStats(area.astype(np.uint8))
        disc = [(c, t) for t, c in zip(st[1:], ce[1:]) if 18 <= t[2] <= 44 and abs(t[2] - t[3]) <= 5]
        (cx, cy), t = min(disc, key=lambda d: abs(d[0][0] - 23) + abs(d[0][1] - 24), default=((23, 24), (0, 0, 32)))
        a, b, c, d = (round(v * scale) for v in (x + m, x + w - m, y + m, line - 3))
        part = img[c:d, a:b].copy()
        mask = np.zeros(part.shape[:2], np.uint8)
        cv2.circle(mask, (round((x + cx) * scale) - a, round((y + cy) * scale) - c), round((t[2] / 2 + 4) * scale), 255, -1)
        cv2.imencode(".png", cv2.inpaint(part, mask, 5, cv2.INPAINT_TELEA))[1].tofile(str(out / f"{n}.png"))
    print("  cut: 8 shaped pictures")


def cut(poster, out):
    img = cv2.imdecode(np.fromfile(str(poster), np.uint8), cv2.IMREAD_COLOR)
    H, W = img.shape[:2]
    wide = W / 1530
    same = img if W == 1530 else cv2.resize(img, (1530, round(H / wide)), interpolation=cv2.INTER_AREA)
    panels = shaped(same)
    if panels:
        return cut_shaped(img, same, wide, panels, Path(out))
    if W > 1530:                                             # larger posters: detect at the known scale
        scale = W / 1530
        small = cv2.resize(img, (1530, round(H / scale)), interpolation=cv2.INTER_AREA)
    else:
        scale, small = 1, img
    g = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    h, pts = g.shape[0], badges(small)
    col = pts[1][0] - pts[0][0]
    row = min(pts[i + 2][1] - pts[i][1] for i in range(0, 6))
    bottoms, tops, lefts, rights = [], [], [], []
    for x, y in pts:
        a = y + int(row * .70)
        s = edges(g[a:min(h - 1, y + int(row * .94)), x + 40:x + col - 110], 0)
        k = nearest(s, max(2.5, .10 * s.max()))
        bottoms.append(None if k is None else a + k - y)
        s = edges(g[max(0, y - 62):y - 21, x + 60:x + col - 130], 0)[::-1]
        k = nearest(s, max(2.5, .25 * s.max()))
        tops.append(None if k is None else 21 + k)
        s = edges(g[y + 40:y + int(row * .68), max(0, x - 62):x - 21], 1)[::-1]
        k = nearest(s, max(2.5, .25 * s.max()))
        lefts.append(None if k is None else 21 + k)
        a = x + int(col * .86)
        s = edges(g[y + 40:y + int(row * .68), a:min(1529, x + col - 24)], 1)
        k = nearest(s, max(2.5, .25 * s.max()))
        rights.append(None if k is None else a + k - x)
    bottom, top = common(bottoms, "caption strip", -1), common(tops, "top edge", -1)
    left, right = common(lefts, "left edge", -1), common(rights, "right edge", -1)
    top = min(top, left + 2)                                 # the badge sits equally far from both edges
    rows = [max((v for v in bottoms[i:i + 2] if v), default=bottom) for i in range(0, 8, 2)]
    rows = [v if v >= bottom - 6 else bottom for v in rows]  # one row may be taller than the others
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    sizes = []
    for n, (x, y) in enumerate(pts, 1):
        m = 6                                                # stay clear of the border line
        x0, x1, y0, y1 = x - left + m, x + right - 2, y - top + m, y + rows[(n - 1) // 2] - m
        a, b, c, d = (round(v * scale) for v in (max(0, x0), x1, max(0, y0), y1))
        part = img[c:d, a:b].copy()
        mask = np.zeros(part.shape[:2], np.uint8)
        cv2.circle(mask, (round(x * scale) - a, round(y * scale) - c), round(27 * scale), 255, -1)
        part = cv2.inpaint(part, mask, 5, cv2.INPAINT_TELEA)
        dark = part.max(2) < 90
        for side, line in (("left", dark[:, :3]), ("right", dark[:, -3:]), ("bottom", dark[-3:]), ("top", dark[:3])):
            if line.any(axis=1 if side in ("left", "right") else 0).sum() > 4:
                print(f"  NOTE picture {n}: something dark touches the {side} edge, look for a cut label")
        ok, data = cv2.imencode(".png", part)
        data.tofile(str(out / f"{n}.png"))
        sizes.append(part.shape[1::-1])
    print(f"  cut: 8 pictures of about {sizes[0][0]} x {sizes[0][1]}")
    if not (1.05 < sizes[0][0] / sizes[0][1] < 1.6):
        raise SystemExit("panel shape looks wrong, check the poster")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    cut(sys.argv[1], sys.argv[2])
