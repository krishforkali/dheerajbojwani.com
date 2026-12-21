# Image prompts for hospital pages

Drop finished files into the folder named below, then rebuild: `python build.py --all`.
The builder crops/uses them automatically; a missing treatment image falls back to a placeholder and prints a WARNING.

**Style anchor (add to every prompt):** photorealistic editorial photograph, natural hospital lighting, Indian clinical setting, real-looking staff in scrubs or white coats, shallow depth of field, calm and trustworthy mood, no text, no logos, no watermarks, no visible brand names, hands and faces anatomically correct.

## A. Medical Specialities images -> `_builder/pool/`
Size: 1200 x 800 px (3:2), JPG. Keep the subject in the centre 70% (cards crop slightly).

Already present (6): cardiac.jpg, cancer.jpg, orthopaedics.jpg, neurosciences.jpg, kidney.jpg, gi.jpg.
Make a SECOND, different-looking version of each as `cardiac-2.jpg` etc. if you want variety between pages
(add them to catalog.json as new keys, e.g. "cardiac2").

New (9):

| File | Prompt (then add the style anchor) |
|---|---|
| spine.jpg | Orthopaedic spine surgeon and assistant in an operating theatre reviewing a lit spine X-ray on a wall monitor before surgery, surgical headlights, blue scrubs |
| liver.jpg | Transplant surgical team in an operating theatre carefully handling a donor organ container with sterile instruments, surgeons in green gowns and loupes |
| bariatric.jpg | Laparoscopic surgery in progress, two surgeons watching a high-definition monitor showing keyhole view, surgical tower with screens, blue scrubs |
| urology.jpg | Urologist explaining a kidney model to a middle-aged male patient in a bright consultation room, tablet with scan on the desk |
| womens.jpg | Female gynaecologist consulting a young woman and her husband in a warm, modern fertility clinic consultation room, soft daylight |
| eye.jpg | Ophthalmologist performing a slit-lamp eye examination on a senior patient in a clean modern eye clinic |
| pulmo.jpg | Pulmonologist reviewing a chest CT scan on a large monitor with a patient seated beside, pulmonary function equipment in the background |
| robotic.jpg | Robotic surgery console: surgeon seated at a robotic system with hands on controls, robotic arms over a patient visible in the background, dim theatre lighting |
| ent.jpg | ENT specialist examining a patient's throat with an endoscope, patient seated, modern ENT clinic with monitor showing the camera view |

## B. International Patients section images -> `_builder/shared/`
Size: 1200 x 675 px (16:9), JPG. Same look as the current one: 2-3 patients/family on the left, doctor(s) on the right, a warm consultation room, friendly conversation, subtle clinic details behind.

| File | Prompt (then add the style anchor) |
|---|---|
| intl-africa.jpg | A West/East African family (mother, adult son, grandmother in colourful traditional dress) seated in a bright hospital consultation room, listening to an Indian doctor in a white coat who explains a treatment plan with a tablet, warm smiles |
| intl-gulf.jpg | A Middle Eastern man in a white thobe and his wife in a modest abaya seated facing an Indian surgeon in a suit and stethoscope, an interpreter standing beside the desk, clean modern consultation room |
| intl-centralasia.jpg | A Central Asian middle-aged couple (wearing wool jackets and a patterned scarf) with a young interpreter, meeting an Indian doctor in a white coat at a desk with scan reports, softly lit consultation room |
| intl-southasia.jpg | A Bangladeshi/Nepali patient in a sweater with his elderly mother beside him, talking to a female Indian doctor in a white coat holding a report folder, friendly and reassuring body language |
| intl-eastafrica.jpg | An Ethiopian/Kenyan woman with her husband reviewing MRI printouts with an Indian specialist doctor, a nurse standing nearby, reception-clinic corridor in the background |

Rules: every image must look different (different clothing, room, doctor), no identical faces across files, no text on clothing or walls.

## C. After generating
1. Save files into `pool/` and `shared/` with the exact names above.
2. Make sure each hospital JSON lists the specialities it really offers (`specialities`) and optionally `"intl_image": "intl-gulf.jpg"`.
3. Run `python build.py --all` and read any WARNING lines.

## D. Women-and-children treatment images -> `_builder/pool/` (1200 x 800 px, JPG, same style anchor)
Until these exist, Cloudnine and Motherhood show `womens.jpg` in these slots (see IMAGES-NEEDED.md).

| File | Prompt |
|---|---|
| maternity.jpg | Obstetrician and midwife with a smiling mother holding her newborn in a bright, modern Indian delivery suite, partner standing beside the bed |
| highrisk.jpg | Obstetrician performing an ultrasound scan on a pregnant woman while a fetal monitor and a second doctor are visible, calm modern clinic room |
| neonatal.jpg | Neonatologist and nurse caring for a premature baby in an incubator in a clean NICU, monitors glowing softly, gloved hands |
| paeds.jpg | Paediatrician examining a smiling toddler on a parent's lap in a colourful children's consultation room |
| fertility.jpg | Fertility specialist explaining a treatment plan to a couple at a desk in a warm clinic room, embryology lab visible through glass behind |
| gynae.jpg | Gynaecologist consulting a woman in a calm exam room with a laparoscopy tower and monitor in the background |
