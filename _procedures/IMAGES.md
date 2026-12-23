# Making the images

1. Open `prompts/<slug>.json`. It holds 8 prompts.
2. In your image tool, paste `prompt` (and `negative_prompt` if the tool has that box). Use the listed aspect ratio.
3. For a matching look, attach one approved image from `site/assets/acdf/` as a **style reference**
   and say "copy the drawing style only, not the anatomy".
4. Before accepting a picture:
   - every label is spelled correctly and points to the right thing;
   - every item in `medical_checks` is true;
   - no stray text or third-party logos.
   Someone who knows spine anatomy should approve it. A wrong medical picture is worse than none.
5. Save with the exact name (`hero.png`, `step-1.png`, ...) in `incoming/<slug>/`.
6. Run `prepare_images.py <slug>`, `build.py <slug>`, `check.py <slug>`.

Until a picture exists, the page shows an "Image coming soon" box.

## Saving work
Reuse a picture only when it is medically true for both pages (for example the back-of-neck incision
in `step-1`). Copy the file into the other page's `incoming/` folder. Never reuse a front-of-neck
picture on a back-of-neck operation.

## Cloudflare: use FLUX.2 with style references (tested 23 Dec 2026)

    node --env-file=.env _procedures/tools/flux2.mjs flux-2-dev <out.jpg> <width> <height> "<prompt>" <reference.jpg> ...

References are in `_procedures/style/` (each must stay under 512px):
`bone-and-implant.jpg`, `step.jpg`, `side-view.jpg`, `back-view.jpg` (approved back-of-neck anatomy).

What worked:
- Start the prompt with "the exact art style of the reference; no text, no labels".
- For back-of-neck pictures use `back-view.jpg`, otherwise the model draws the front of the spine.
- For side views give `side-view.jpg` and ask for one small change to it.
- Make 2 to 4 versions of each, look at every one, keep only anatomically correct ones.

What failed: "after laminectomy" side view and "laminae being lifted off" (never correct).
FLUX.1 (`scripts/generate-image.mjs`) gets spine anatomy wrong: skin pictures only.
The free daily allowance is limited; one page with retries used it up.
