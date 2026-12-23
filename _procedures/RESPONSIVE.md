# Mobile and tablet rules

Every page shares one template and one stylesheet, so layout is already responsive.
**You do not write CSS when making pages.** You only check.

## The check
`python _procedures/check.py <slug>` measures 320, 375, 768 and 1440 px (needs Chrome or Edge).
It fails on sideways scrolling and on cut-off headings, facts or references.

## Look at it
From the repo root:

    .claude/skills/impeccable/scripts/impeccable shot site/spine-surgery/<slug>/index.html --viewport 375x812,1440x900 --full --out <temp folder>

The full-page picture stops at 20000px, so the bottom (FAQ, button box, references) may be missing.
For a batch, look at the first page, any page that failed, and one page in ten.

| Place | On a phone it must |
|---|---|
| Hero | title, two buttons and picture visible, no text over the picture |
| Facts | one card per row with its short label, not a squeezed table |
| Steps | zig-zag timeline, pictures not stretched |
| Tables | two columns readable, text wraps |
| Anatomy cards | open and close with "Read more" |
| Bottom bar | appears only after scrolling past "At a Glance" |
| References | every "View reference" visible |

## If something is broken (stronger model only)
- Fix in `site/assets/procedure/pages.css`, never in the page HTML and never in `procedure.css`
  (it is regenerated).
- Wrap long text (`white-space: normal`); never hide it with `overflow: hidden`.
- In grids use `minmax(0, 1fr)`, not `1fr`, so long words cannot widen the page.
- Phone breakpoint: `max-width: 767px`. Two columns from `900px`.
- Buttons and links: at least 44px tall on phones. Body text: at least 13px.
- After any CSS change run `check.py` for **all** pages.

## Card groups (handled automatically, do not fix per page)
- `pages.css` makes card rows fill the width for any number of cards.
- `pages.js` cuts long card text at one level (max 4 lines) with "Read more", so cards end level.
- A new kind of card section: add its selector to `GROUPS` in `pages.js`.
- `pages.js` keeps section headings on one line on desktop (smaller text, minimum 22px).
- No card is ever alone in a row (CSS in `pages.css`), and the section icon sits level with the heading.
- Side-by-side columns (`.ds-two`) end level: trailing paragraphs of the longer side go under Read more.
- Why India: 3 or 6 points show as cards (as ACDF); other counts show as rows (heading left, text right).
