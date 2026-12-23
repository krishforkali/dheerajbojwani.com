# Gemini prompt: images + page text for one procedure

Use a **new Gemini chat for every procedure**.

## Attach to the first message
1. The content PDF of the procedure.
2. The 8 ACDF samples in `_procedures/gemini/samples/`.

| 1 hero | 2 surgical | 3 before | 4 after |
|---|---|---|---|
| ![](gemini/samples/1-hero.png) | ![](gemini/samples/2-surgical.png) | ![](gemini/samples/3-before.png) | ![](gemini/samples/4-after.png) |
| **5 step-1** | **6 step-2** | **7 step-3** | **8 step-4** |
| ![](gemini/samples/5-step-1.png) | ![](gemini/samples/6-step-2.png) | ![](gemini/samples/7-step-3.png) | ![](gemini/samples/8-step-4.png) |

## Message 1: copy everything in the box

```text
I am making a patient-education web page for the surgery in the attached PDF.
I also attached 8 sample images from our ACDF page, numbered 1 to 8. New images must look like
they belong to the same set.

COPY FROM THE SAMPLES: drawing style only (hand-painted medical textbook look, fine dark outlines,
soft shading, ivory bone, pale blue-grey discs, yellow nerves, silver-grey titanium, pale clean
background, thin black leader lines with clear sans-serif labels).
DO NOT COPY: the anatomy. The samples are a FRONT-of-neck operation. Draw the anatomy, approach
side, levels and implants that THIS PDF describes.

NEVER send back, crop or edit a sample picture. Every image must be newly drawn for this PDF.
For a back-of-neck (posterior) operation, the view from behind shows spinous processes, laminae
and facet joints. It never shows discs or the round vertebral bodies.

Do not draw anything yet. First reply with a PLAN for these 8 images:
1 hero (square): the finished result of this surgery, with a short title at the bottom like sample 1
2 surgical view (very wide, 21:9): surgeon's view during the operation, with up to 5 labels
3 before surgery (landscape 3:2): the problem, with up to 4 labels
4 after surgery (landscape 16:10): the result, with up to 4 labels
5 to 8 (square, no text at all): four key operation steps from the PDF, in order
For each image give: viewing side, what is drawn, the exact labels, and 2 things a surgeon would
check for mistakes. Use only facts from the PDF. If the PDF does not say how something looks, tell me.
```

## Message 2: after you read the plan

```text
Generate image 1 only, following your plan and the style of sample 1.
```
Look at it. If wrong, say exactly what is wrong. Then `Generate image 2 only, ...` and so on to 8.
One image per message gives much better results than asking for all eight.

## Message 3: after all 8 images

```text
Now reply with ONLY one JSON code block, in this exact shape, using only facts from the PDF:
{
 "short_name": "procedure name only, without 'Surgery' and without 'in India'",
 "fact_pills": ["one short label (max 22 characters) for EVERY row of the facts-at-a-glance table, same order, no new numbers"],
 "images": {
  "hero": {"alt": "one sentence saying what the picture shows"},
  "surgical": {"alt": "...", "caption": "one sentence, under 90 characters"},
  "before": {"alt": "...", "caption": "Before surgery: ..."},
  "after": {"alt": "...", "caption": "After surgery: ..."},
  "step-1": {"alt": "..."}, "step-2": {"alt": "..."}, "step-3": {"alt": "..."}, "step-4": {"alt": "..."}
 },
 "step_shots": [
  {"first_step": 1, "label": "Step 1", "caption": "under 45 characters"},
  {"first_step": 2, "label": "Step 2", "caption": "..."},
  {"first_step": 3, "label": "Step 3", "caption": "..."},
  {"first_step": 4, "label": "Step 4", "caption": "..."}
 ]
}
"first_step" is the PDF step number that images 5, 6, 7 and 8 show.
```

## Then on your computer
1. `python _procedures/make.py "path\to\the.pdf"`  (creates the folder for this procedure)
2. Save the images there as `1.png` ... `8.png`, and the JSON as `page.json`.
3. Run the same command again. `PASS` means the page is built.

## Before you accept an image
- Every label is spelled correctly and points to the right structure.
- The approach side is right (front or back).
- No screw or rod crosses the spinal cord.
- From behind, no discs or vertebral bodies are visible.
- "Removed" bone is really missing from the picture.
- It is a new picture, not one of the samples.
- Someone who knows spine anatomy approves it.
