# Hospital content spec (for the writing step)

Input per hospital (all under `d:/dheerajbojwani-site/site/_builder/`):
- `work/<key>.txt`  full source document text (the ONLY source of facts)
- `hospitals/<key>.json`  skeleton; read `_photo_names` (the doctor photo names you may use) and `slug`
- Gold example of finished content: `hospitals/wockhardt-mumbai-central.json` (copy its tone, lengths and structure)

Output per hospital: write `work/content/<key>.json` (JSON only, UTF-8) with exactly these fields:

| field | rule |
|---|---|
| `name` | display name, e.g. "Lilavati Hospital Mumbai" or "Apollo Hospitals Navi Mumbai" (include the city/area) (Title Case, max 50 chars, from the document's own name) |
| `short` | short brand name used in questions, e.g. "Lilavati Hospital" |
| `accreditations` | subset of ["jci","nabh","nabl"]. Include ONLY what the document explicitly states the hospital holds (e.g. "NABH accredited", "JCI accredited", "NABL-accredited laboratory"). If unsure, leave it out. |
| `specialities` | exactly 6 DISTINCT keys from: cardiac, cancer, ortho, neuro, kidney, gi, spine, liver, bariatric, urology, womens, eye, pulmo, robotic, ent. Choose the hospital's strongest areas per the document, most prominent first. |
| `tagline` | 3 short phrases joined by " | " (each max 28 chars) naming real strengths |
| `lede` | 1-2 sentences, max 230 chars, hero intro, mentions the hospital name, may mention beds/city if stated |
| `about` | max 520 chars, 3 sentences: what it is + location/address if stated + verified numbers (beds, specialities, doctors, OTs) + international team sentence |
| `why` | exactly 6 strings, each max 120 chars, each a concrete fact from the document |
| `facts` | exactly 5 strings, each max 55 chars, in this order: online opinion, medical visa, language, accommodation/stay, follow-up after treatment |
| `cards` | exactly 6 strings, each max 90 chars, in this order: online medical opinion, travel assistance, medical visa guidance, language assistance, accommodation, post-treatment follow-up |
| `faq` | exactly 8 [question, answer] pairs, answer max 300 chars, from the document's FAQ/services (reports review, cost estimate, visa, airport pickup + accommodation, interpreters, one hospital-specific technology/programme, transplant or main specialty, follow-up) |
| `doctors` | 6 to 8 objects `{"name","role","note"}`. `name` must EXACTLY equal one entry of `_photo_names` AND the doctor must appear in the document with a role. `role` max 38 chars (department / designation from the document). `note` optional, max 60 chars, ONLY a fact stated in the document (e.g. "28 years of experience"). First two = featured (most senior/prominent). Mix departments. |
| `estimate_note` | optional: only if the document states estimate timing or payment terms; max 330 chars |
| `costs` | ALWAYS `null` unless the document itself prints hospital prices in USD (then `[["Treatment","US$a \u2013 b"],...]`, ranges only) |
| `review_notes` | list of strings: anything conflicting, unclear or worth a human check (conflicting numbers, doctor in the document without a photo, missing sections). `[]` if none. |

Hard rules
1. Every fact, number and name must come from that hospital's `work/<key>.txt`. Never invent beds, years, awards, accreditation, prices, technology or doctor roles. Never copy facts between hospitals.
2. If the document gives two conflicting numbers, use neither and add a `review_notes` entry.
3. No superlatives or promises ("best", "No.1", "guaranteed", "world-class") unless quoted as the hospital's own claim.
4. Plain British English, no em dashes, no emojis. Short sentences.
5. Do not use text that mentions a doctor's photo, or tells the reader to "contact us"; keep to facts.
6. Output only valid JSON files; no commentary inside them.
7. Self-check loop (required): after writing a content file run, from `d:/dheerajbojwani-site/site/_builder`:
   `python tools/merge.py <key>` then `python tools/validate.py <key>`; fix your content file and repeat until it prints `ok`.
   Do NOT edit any file other than your own `work/content/<key>.json` (merge.py is allowed to update `hospitals/<key>.json` for your own keys). Do not run build.py.

Extra speciality keys for women-and-children hospitals: maternity, highrisk, neonatal, paeds, fertility, gynae.

If a hospital has only 5 doctor photos, return 5 doctors (5 to 8 allowed).
