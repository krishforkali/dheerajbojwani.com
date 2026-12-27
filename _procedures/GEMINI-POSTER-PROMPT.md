# Gemini poster prompt: 8 pictures in one image

One poster per surgery. The website cuts it into 8 pictures, so the grid must be the same every time.
The cut keeps only the drawing. The header, number badges and caption strips are thrown away.

**Attach:** the surgery PDF, and the poster `Neuro_017_Laser_Interstitial_Thermal_Therapy_for_Brain_Tumours.png`
(it has the cleanest grid). Use a new chat for each surgery, or at most 5 surgeries in one chat.

## Message 1: the plan (no drawing yet)

```text
Read the attached PDF. Do not draw yet. Write a plan for 8 panels, using only facts from the PDF:
1 hero: the operation or its result, with a short title inside the panel at the bottom
2 surgical view: what the surgeon sees, 4 or 5 labels
3 before: the problem, 4 labels
4 after: the SAME view, same size and same side as panel 3, with the problem treated, 4 labels
5 to 8: four operation steps from the PDF in the right order, no text inside
For each panel write: viewing side, exactly what is drawn, the exact labels, and which PDF step it shows.
Then check your own plan and answer yes or no:
a) Is the opening in panels 1, 2, 4, 6 and 8 in the same place on the head, and is it the opening this PDF describes?
b) In panel 4, is the empty space exactly where the tumour was in panel 3, with the closed opening beside it?
c) If the operation uses a tiny hole or the nose, is there NO large open skull in any panel?
d) Does every label name something that is really drawn?
Correct the plan until all answers are yes. If the PDF does not say how something looks, tell me.
```

## Message 2: the poster

```text
Now draw the poster from your plan. Copy ONLY the grid and the drawing style of the attached poster, never its anatomy.

GRID (must be exact, a computer will cut it):
- Vertical 9:16 image, highest resolution you can make (4K if possible, never below 1530 x 2720).
- 2 columns x 4 rows. All 8 panels have exactly the same size and are perfectly straight.
- Every panel has the same thin solid grey border on all 4 sides, and one thin solid grey line above its caption strip.
- No shadows, no rounded corners, no missing borders. Clear empty gap between panels.
- One small dark round badge with the number 1 to 8 in the top left corner of each panel. Nothing else touches the badge.

INSIDE EVERY PANEL:
- Plain flat cream background (#FAF6EE), the same in all 8 panels, also behind coloured light. No dark or blue background.
- The drawing is centred and as large as possible, but nothing touches the border: keep an empty cream margin on all sides.
- Hands, tools, drapes and label lines must end before that margin.
- Panel 2: make the drawing WIDE (about twice as wide as high) and put labels on BOTH the left and right side.
- Panels 3 and 4: labels on both sides if there is room.
- Labels: large dark sans-serif text, correct spelling, thin black line ending in a dot ON the named structure.
- Panel 1: the short title is the only text. Panels 5 to 8: no text, letters or numbers in the drawing.

STYLE: hand-painted medical textbook watercolour, fine dark ink outlines, soft shading, pale blue-grey drapes, silver-grey tools.

Save it with the same name as the PDF.
```

## Look before you accept it
- 8 panels, all borders there, no shadow, badge numbers 1 to 8 in order.
- Nothing cut off at a panel edge.
- Every label is spelled right and its dot is on the right thing.
- Panels 3 and 4 match: the empty space is where the tumour was, and the opening is in the right place.
- A doctor approves the anatomy.

If one panel is wrong, ask: `Redraw the poster. Change only panel 4: <what is wrong>. Keep the other 7 panels the same.`

## Folder
`_procedures/source/<any folder>/<Neuro_xxx_Name>/` holding the PDF and the one poster PNG.
