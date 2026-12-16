# Patient story converter

This folder turns the old English testimonial pages in `site/` into the new story design. The two finished pages are the design reference:

- Video story: `site/cost-effective-spinal-treatment-India-surgeons.html`
- Photo story: `site/iraq-patient-success-story-arthroscopic-knee-surgery-india.html`

Scripts do all the HTML work. The AI's only job is to write one small JSON file per page (`fields/<page>.json`), and the scripts check that file.

| Step | Who | Command |
|---|---|---|
| 1. Extract the old pages | script | `python -X utf8 stories/extract.py` (already done, run it once) |
| 2. Read the briefs | AI | `python -X utf8 stories/brief.py --todo 10` |
| 3. Write the fields files | AI | one `stories/fields/<page>.json` per page |
| 4. Build the pages | script | `python -X utf8 stories/build.py <page.html> ...` |
| 5. Check the pages | script | `python -X utf8 stories/check.py <page.html> ...` |
| 6. Commit | AI | see "Batch routine" |

Run every command from the repo root `d:\dheerajbojwani-site`, on git branch `stories-redesign`. Python needs `beautifulsoup4` (installed).

## Batch routine (for Antigravity or any AI tool)

Repeat until `brief.py --todo 10` prints nothing:

1. Run `python -X utf8 stories/brief.py --todo 10`. It prints 10 pages that have no fields file yet. For each one you get the facts already known, the story text in numbered paragraphs, and an empty JSON skeleton.
2. For each page, write `stories/fields/<page-name-without-.html>.json` by following the rules below. Read the story text; never guess.
3. Run `python -X utf8 stories/build.py` followed by the 10 file names.
4. Run `python -X utf8 stories/check.py` followed by the same 10 file names.
5. If a page says FAIL, fix only its fields file, then build and check that page again. Do not edit the scripts, CSS, or any HTML file by hand. If a page still fails after 3 attempts, delete its fields file, add its name and the reason to `stories/needs-human.txt`, then run `git checkout -- site/<page>.html` to restore the old page.
6. After every 50 pages that pass, run:
   `python -X utf8 stories/stage.py` (it stages only the fields files and the pages that passed the check), then
   `git commit -m "Testimonial redesign: batch N"` and `git push origin stories-redesign`.
   Never use `git add .` or `git add site`: `site/ar-cervical-spine-surgery-hospitals-Chennai-India-treatment-reasonable-price.html` holds the owner's own unfinished work and must not be committed.

Never push to `main`. The owner reviews the branch preview first.

## Field rules

Look at the ten finished examples in `stories/fields/` before you start. For example, `american-patient-experience-cancer-surgery-india.json` (photo) and `certified-neuro-surgeons-brain-surgery-India.json` (video).

| Field | Rule |
|---|---|
| `patient` | Name as shown on the page, with title if the page uses one: "Mr. Chika Uko", "Mrs. Joan". Use the SIGN-OFF or VIDEO HEADER line. |
| `first_name` | Used in "X’s Path to …". First name ("Chika"). If only a title and surname are known, keep the title ("Mrs. Austin"). If the treatment was for a relative, name the person treated ("Mr. Zang"). |
| `country` | Country only: "Nigeria", "USA", "UK". |
| `pronoun` | `his`, `her` or `their`, for the writer of the story (used in "In His Own Words", "Watch Her Video"). |
| `treatment` | Short treatment name in Title Case: "Hip Replacement Surgery". |
| `category` | Exactly one of: spine, neuro, joint, heart, cancer, cosmetic, dental, eye, obesity, urology, gynae, kidney, liver, transplant, fertility, general, other. |
| `h1_em` | The last 2–5 words of the H1, copied exactly. They are shown in yellow. |
| `hero_lead` | 1–2 plain sentences (60–260 characters), third person: who, from where, what treatment, what the page shows. No hype. |
| `photo_quote` | Photo pages only. One short sentence copied **word for word** from the story. |
| `pull_quote` | One strong sentence copied **word for word** from the story, best from the middle or end. |
| `own_words` | 3–9 words copied **word for word** from the story, the best single line about the result. Max 60 characters. |
| `own_words_hl` | The last 1–4 words of `own_words`, shown in yellow. |
| `journey_hl` | 2–5 words, Title Case, the outcome: "a Pain-Free Back", "New Confidence". |
| `steps` | Exactly 5 items, in time order: `{"t": "Title Case, max 32 chars", "d": "One plain sentence, max 115 chars."}`. Only facts from the story. |
| `glance` | One row: `{"label": "Hospital" or "Care Team" or "Procedure", "value": "…"}`, from facts in the story. If the story names no hospital, use "A leading hospital in <city>, India" when the city is known. |
| `cta_treatment` | Treatment name for "Get a No-Obligation expert medical opinion for ___ in India". Use OLD CTA TREATMENT when the brief shows it. |

Writing rules:

- **Copy quotes exactly.** `check.py` compares them with the story text and fails the page if a single word differs. Fixing the spelling inside a quote is not allowed.
- Never invent facts, numbers, hospital names, doctor names, dates or results.
- Never use "free" as an offer ("free quote", "free opinion"). Say "expert medical opinion" or "no-obligation medical opinion".
- Use Title Case for step titles, `journey_hl` and `treatment`. Use normal sentence case for `hero_lead` and step text.
- Write JSON in UTF-8. Curly quotes (’ “ ”) are fine.

## What the scripts do

- `extract.py` copies each old page into `originals/` before anything else, then writes `data/<page>.json`: meta tags, canonical, JSON-LD, H1, breadcrumb, YouTube ID or photo, the story paragraphs (cleaned), and the sign-off. Pages that are not single patient stories are marked `skip` or `manual` in `data/_index.json`.
- `build.py` makes the page from the two templates. The story text comes from `data/` unchanged; long paragraphs are only split at sentence ends. The "In His Own Words" badge shows the patient's initials. The slider shows the same "Stories from International Patients" cards as the templates, same treatment area first.
- `check.py` checks the fields rules, that no story words were lost, that the title, description and canonical are unchanged, that images exist, that no `<!--#include` is left, and that the HTML is balanced.
- `shots.py` takes desktop and phone screenshots into `shots/` (local server must be running on port 8000 from `site/`).

To undo one page: `git checkout -- site/<page>.html` (or copy it back from `stories/originals/`).
