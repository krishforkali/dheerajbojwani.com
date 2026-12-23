"""Write prompts/<slug>.json from a short scene description per image.

Usage:  python _procedures/tools/make_prompts.py <slug>
Reads   _procedures/prompts/scenes/<slug>.json
The shared style, sizes and safety rules live here so every page looks the same.
"""
import json, sys
from pathlib import Path

PROMPTS = Path(__file__).resolve().parents[1] / "prompts"

STYLE = ("Professional medical textbook illustration, clean semi-realistic digital painting with fine dark-brown "
         "outlines and soft shading. Cream-ivory bone, pale blue-grey discs, warm yellow nerves, soft orange-yellow "
         "spinal cord, brushed silver titanium implants, natural muted skin and muscle. Calm and educational, "
         "no blood, no gore. Centred subject with generous margin.")
NEGATIVE = ("photograph, 3D render, cartoon, blood, gore, open raw wound, patient face, watermark, logo, signature, "
            "sparkle mark, extra or fused vertebrae, floating screws, screws entering the spinal cord, "
            "misspelled or gibberish text")
SPECS = {  # name: (width, height, background, what it is)
    "hero":     (900, 900,  "flat warm off-white #F5F1E8", "top banner image"),
    "surgical": (1560, 650, "very pale blue-white #F7FAFC", "wide labelled surgical view"),
    "before":   (736, 494,  "very pale blue-white #F7FAFC", "labelled side view before surgery"),
    "after":    (792, 494,  "very pale blue-white #F7FAFC", "labelled side view after surgery"),
    "step-1":   (346, 310,  "pure white", "small step picture"),
    "step-2":   (346, 310,  "pure white", "small step picture"),
    "step-3":   (346, 310,  "pure white", "small step picture"),
    "step-4":   (346, 310,  "pure white", "small step picture"),
}


def main(slug):
    scenes = json.loads((PROMPTS / "scenes" / f"{slug}.json").read_text(encoding="utf-8"))
    images = []
    for name, (w, h, bg, what) in SPECS.items():
        s = scenes[name]
        labels = s.get("labels", [])
        text_rule = ("Add thin black leader lines ending in a dot, with these exact labels in a clean sans-serif, "
                     "spelled exactly and no other text: " + "; ".join(labels) + "."
                     if labels else "No text, letters, numbers or labels anywhere in the image.")
        images.append({
            "file": f"{name}.png",
            "purpose": what,
            "size": f"{w}x{h}",
            "aspect_ratio": f"{w / h:.2f}:1",
            "prompt": f"{STYLE} {s['scene']} Background: {bg}. {text_rule}",
            "negative_prompt": NEGATIVE,
            "labels_to_proofread": labels,
            "medical_checks": s["checks"],
        })
    out = {"page": slug, "save_images_to": f"_procedures/incoming/{slug}/",
           "then_run": f"python _procedures/tools/prepare_images.py {slug}", "images": images}
    (PROMPTS / f"{slug}.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    (PROMPTS.parent / "incoming" / slug).mkdir(parents=True, exist_ok=True)
    print(f"prompts/{slug}.json: {len(images)} prompts")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
