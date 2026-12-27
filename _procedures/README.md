# Procedure page generator: how to make pages

For whoever runs this (person or any Claude model). Follow the steps in order. Do not improvise.

## Normal way (no AI model needed)
Follow `GEMINI-PROMPT.md`, then run `python _procedures/make.py "<pdf>"`.
Use Claude only when `make.py` or `check.py` reports a problem. The steps below are the manual way.

## Starting a new session?
Read `NEW-SESSION.md`. It is all you need for a normal batch.

## The standard
Every new page must look and behave like these two (owner approved 2026-12-24):
`site/spine-surgery/cervical-laminectomy-and-fusion-in-india/` and
`site/spine-surgery/posterior-cervical-instrumented-fusion-in-india/`.
Long text is handled by **Read more** (`site/assets/procedure/pages.js`). Do not change that behaviour.
The ACDF page was the first try: do not use it as the model for new pages.
Pages may be built before their pictures exist; pictures are added later.

## Labelled folder (PDF + pictures together)
Put the PDF and ONE poster PNG (8 numbered panels, see `GEMINI-POSTER-PROMPT.md`) in one folder under `_procedures/source/`, then run
`python _procedures/make.py "_procedures/source/<folder>"`.
It needs `page.json` in the folder (from Gemini) or an existing `pages/<slug>.json`.
The page goes to `site/<category>/<slug>/`; the category is the first part of the PDF's "URL slug".
A new category must be added to `CATEGORIES` in `build.py` once (name, parent page, form options, icons).
If the name is a disease (Glioma), keep "Surgery" in `short_name`.
Several folders can run at the same time, at most 3.

## Rules that are never broken
1. **Never write or edit page HTML by hand.** `site/spine-surgery/**` and `site/neurosurgery/**` are output; it gets overwritten.
2. **Never rewrite, shorten or "improve" medical text.** It is copied from the PDF by `parse.py`.
3. **Never edit `content/*.json`** to make a check pass.
4. **Never edit** `build.py`, `check.py`, `tools/`, `template/`, `procedure.css` during a batch. If they seem wrong, stop and report.
5. **Never set `"publish": true`** unless the site owner asks. It lets Google index the page.
6. **Never commit or push** unless asked.
7. A page is done only when `check.py` prints `PASS`. Report `FAIL` and `WAIT` honestly.

## Steps (batch of up to 25 pages)
All commands run from the repo root.

1. Put the PDFs in `_procedures/source/`.
2. Read them: `python _procedures/tools/parse.py _procedures/source/NEW_FILE.pdf`
   - `OK` → continue. The name printed is the **slug**.
   - `CHECK` → **stop for that file**. Report the printed lines. Do not fix the JSON.
3. Create the blanks: `python _procedures/tools/new_page.py <slug>`
4. Fill every `TODO` (next section).
5. `python _procedures/tools/make_prompts.py <slug>`
6. `python _procedures/build.py <slug>`
7. `python _procedures/check.py <slug>`
8. Give the owner `_procedures/prompts/<slug>.json`. They generate the images (see IMAGES.md).
9. After images arrive: `prepare_images.py <slug>`, then `build.py <slug>`, then `check.py <slug>`.
10. Look at the page once (RESPONSIVE.md, "Look at it").

If `build.py` prints `note: ... used the plain layout`, report it: that document has a new section type.

## Filling the TODOs
Worked example to copy the style from: `pages/posterior-cervical-instrumented-fusion-in-india.json`
and `prompts/scenes/posterior-cervical-instrumented-fusion-in-india.json`.

`pages/<slug>.json`
- `short_name`: the procedure name only, e.g. `Cervical Laminectomy and Fusion`. No "Surgery", no "in India".
- `fact_pills`: one per row, **same order**, maximum 22 characters. Summarise only what that row says.
  Never add a number that is not in the row. Read the row in `_fact_rows_for_reference`.
- `alt`: one plain sentence saying what the picture shows.
- `caption`: one sentence under 90 characters.
- `step_shots`: four pictures. `first_step` = the step number from `_steps_for_reference`
  that the picture shows. `caption` under 45 characters.

`prompts/scenes/<slug>.json`
- `scene`: what is in the picture, using only facts from the document. Always say the viewing side
  (front or back of the neck or spine). Say which levels.
- `labels`: up to 5 short anatomy labels. Only for `surgical`, `before`, `after`.
- `checks`: two things a person must verify, the ones an image tool is most likely to get wrong.
- If the document does not tell you how something looks, write it in your report instead of guessing.

## When to stop and ask
- `parse.py` says `CHECK`.
- The document is not about the spine, or has a very different section list.
- `check.py` fails twice for the same reason.
- A fact in the PDF looks wrong or contradicts itself. Report it; do not correct it.

## Final report format
For each slug: PASS or FAIL, images waiting, anything you were unsure about.

## Changing the design (stronger model, not during batches)
Edit `site/acdf-surgery-in-india-mock.html`, run `tools/extract_template.py`, then `build.py` and `check.py`
for all pages. Page-only fixes go in `site/assets/procedure/pages.css`.

## Owner-approved wording
`"advantages": [..]` in `pages/<slug>.json` replaces that one section. Only add it when the owner asks. Keep the word count, promise no outcomes, list only services the PDF names.
