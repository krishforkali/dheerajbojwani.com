# New session: build the next procedure pages

For any Claude model, starting with no memory of earlier sessions. Do these steps in order.
Models for look and behaviour: the 2 spine pages named in `README.md` and the pages in `site/neurosurgery/`.
The owner approved how those pages end every section and use Read more. Do not redesign anything.

## What the owner gives you
**The only format from now on (owner, 2026-12-26): one folder per page, holding ONE PDF and ONE poster PNG.**
Folders are in `_procedures/source/` or a folder inside it (the first 15 are in `_procedures/source/sigle image/`).
The owner makes the poster in Gemini with `GEMINI-POSTER-PROMPT.md`: 2 columns x 4 rows, panels numbered 1 to 8.
The scripts cut it into 8 pictures (saved in the folder's `cut/`) and remove the header, number badges and caption strips.
Never cut, redraw or resize pictures by hand. Folders with separate `1.png` ... `8.png` (the first 8 pages) still work.

| Panel | Place on the page | Panel | Place on the page |
|---|---|---|---|
| 1 | hero | 5 | step picture 1 |
| 2 | surgical (Overview) | 6 | step picture 2 |
| 3 | before (Anatomy) | 7 | step picture 3 |
| 4 | after (Types) | 8 | step picture 4 |

Overview picture (panel 2): always the same frame, 1560 x 650. The drawing is centred and the sides are filled with its own
cream colour. In Neuro_017 to 031 the drawing is narrow, so the cream sides are wide; the owner accepted this for that batch only.
Later posters should have a WIDE drawing in panel 2 (the prompt asks for it). If it is still narrow, build the page and tell the owner.

## Source and progress
All neurosurgery folders are in `_procedures/source/all the 212/` (Neuro_001 to 212). Built: all, 001 to 212 (2026-12-27).
Wrong pictures still to be redone: `settings/PICTURES-084-212.md`. A page is built when `pages/<slug>.json` exists; `preflight.py` counts them.
All 212 PDFs were tested on 2026-12-27: all have the same 22 sections, and every poster can be cut.

## Steps (10 folders per batch, 2 batches per session)
1. `python _procedures/tools/brief.py "<folder>" ...` cuts the posters and prints facts and surgery steps. Do not open the PDFs or content JSON.
2. `python _procedures/tools/contact.py <out.jpg> "<folder>" ...` (3 or 4 folders per picture) and look at each one once.
   Check that nothing is cut off, and note picture mistakes for the report.
3. Write `_procedures/settings/batch-NN.txt` in the short format of `settings/batch-02.txt`, then
   `python _procedures/tools/settings.py _procedures/settings/batch-NN.txt`. It checks the rules and writes all `pages/<slug>.json`.
4. `python _procedures/batch.py "<folder or pattern>" ...` builds and checks (10 pages take about 80 seconds).
5. Every page must say `PASS`. Look at one page per batch on desktop and phone width, plus any page that had a `NOTE`.
6. After any change in `build.py`, `pages.css` or `pages.js`: `python _procedures/tools/recheck.py 1 15`, then `16 30` and so on, until all pages pass.
7. Change "Built so far" above. Report: PASS or FAIL for each page, and the picture mistakes.

## Rules for pages/<slug>.json
- `publish`: always `false`. Only the owner can change it.
- `short_name`: the title without "in India for International Patients". Keep "Surgery" when the rest is a disease (`Glioma Surgery`).
- `fact_pills`: one per fact row, same order, max 22 characters. Only what that row says. No number that is not in the row.
- `images`: `alt` = one plain sentence of what the picture really shows. `surgical`, `before`, `after` also need a
  `caption`, max 90 characters. Start with "Surgical view:", "Before surgery:", "After surgery:".
- `step_shots`: 4 items for pictures 5 to 8. `first_step` = number of the PDF step the picture shows
  (two pictures may share a step). `label` = "Step N". `caption` max 45 characters.
- `erase`: only for stray words Gemini left on the plain background (see `settings/batch-01.txt`). Never erase or change a label.
- Never promise a result ("cured", "all tumour removed").

## Where the text comes from
Every sentence in the page body is copied from the PDF by the scripts, and `check.py` fails if one is missing.
Written by the model: only the pills, captions and alts above.
Fixed on every page: header, footer, enquiry form, buttons, small section labels, the 3 hero ticks.
Never rewrite, shorten or add medical text. If a fact looks wrong, report it.

## Picture problems to report (do not hide them, do not stop the page)
- After surgery, the empty space must be where the tumour was, and the replaced bone above it.
- A label line must touch the thing it names, and be spelled correctly.
- Same picture used for two different surgeries; small files (brief.py prints a NOTE).
- The hole in the skull must be where this surgery really opens it, and no large open skull for a tiny-hole or through-the-nose surgery.
- `WARNING hero: source ... is small` is normal for posters 1530 pixels wide. A 4K poster removes it.
- `NOTE picture N: something dark touches the edge`: look at that picture in `cut/`. A cut label means `cut_poster.py` or the poster needs fixing.
- `The poster could not be cut`: the grid is wrong. Ask the owner for a new poster; do not guess the cut.

## If something is new
- `new category`: add one entry to `CATEGORIES` in `build.py` (parent page must exist in `site/`), then continue.
- `has no layout yet` or a FAIL you cannot explain: fix `build.py` or `pages.css`, never the page HTML and never the PDF text.
  After any such change rebuild ALL pages, run `check.py` for all, and confirm with `git status` that
  `site/spine-surgery/` did not change. A stronger model should do this.
- `ERROR for site owner` in the form is normal when a page is opened from disk.
- Commit or push only when the owner asks. The PNG folders are large: ask before committing them.

## Many pages at once
- Write the settings text for 10 to 15 pages in `settings/batch-NN.txt`, run `python tools/settings.py settings/batch-NN.txt` (it writes nothing if one page has a mistake), then `python tools/run_queue.py <first> <last>` in the background. It builds and checks in tens and skips pages that already say PASS in `settings/queue.log`.
- Steps written as plain paragraphs in the PDF ("Label: text" or no label) become numbered steps by themselves. A Cost section with no table becomes plain text.

## Fixes of 2026-12-27 (owner approved, in the code, all pages rebuilt)
- `build.py` `drop_staff_note()`: the PDFs' note "clinical review is recommended before (website) publication" is never shown; the "not medical advice" text stays. `check.py` fails if it comes back. The review itself is still to be done by a doctor before going live.
- Neurosurgery procedure pictures are labelled "Picture 1" to "Picture 4" (the settings still hold the step numbers). The 2 spine pages keep "Step 2-5".
- A line that is only a reference number ("[2]") is skipped, so no empty note.
- `pages/<slug>.json` `"crop": {"hero": [x1, y1, x2, y2]}` (0-1 fractions) cuts empty space around a small main picture: used on 001 and 010 to 016.
