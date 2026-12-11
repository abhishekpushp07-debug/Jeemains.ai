"""Witcircle v6 part 3: the NEET figure cards drawn with professional, freely licensed textbook pictures instead of the
app's own line drawings (owner, 12 Dec 2026: "ye pencil drawing kyun kar diya? Professional drawing kyun nahi kar raha?
Net se nikal le").

    python3 plan/witcircle/v6/part3/tools/bio_art.py           (pictures + positions; previews in /tmp/bio_art)

Sources (Wikimedia Commons, downloaded once into plan/witcircle/v6/part3/art/src):
- heart:   "Diagram of the human heart (no labels).svg", Wapcaplet, Stenemo, CC BY-SA 4.0 (credit shown under the picture;
           our version, without labels and with the letters, is CC BY-SA 4.0 too)
- nephron: "Nephron illustration.svg", Burton Radons, CC0 (its own number labels and lines are taken off)
- flower:  "Mature flower diagram.svg", Mariana Ruiz (LadyofHats), public domain (labels, insets and lines taken off)

Out:
- frontend/assets/images/bio/<kind>.webp: the picture alone (no letters), 1200 px wide;
- frontend/src/components/bioArt.json: for each kind its box (the picture's own units), the six letters (where the
  letter sits, where its line points) and the credit. The app draws the letters over the picture
  (src/components/BiologyDiagram.tsx); backend/tools/bio_figure.py draws them the same way for the AI checks, so what
  the checkers saw is what students see.
The card's own question, options, key and the old drawing in its data are not touched. Nothing is deleted.
"""
import io
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import cairosvg
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "backend" / "tools"))
import bio_figure  # noqa: E402  (the letters drawn exactly as the app and the AI checks draw them)

ROOT = Path(__file__).resolve().parents[5]
SRC = Path(__file__).resolve().parent.parent / "art" / "src"
OUT_IMG = ROOT / "frontend" / "assets" / "images" / "bio"
OUT_JSON = ROOT / "frontend" / "src" / "components" / "bioArt.json"
PREVIEW = Path("/tmp/bio_art")
SVG_NS = "http://www.w3.org/2000/svg"
INK = "{http://www.inkscape.org/namespaces/inkscape}label"
ET.register_namespace("", SVG_NS)
for p, u in (("inkscape", "http://www.inkscape.org/namespaces/inkscape"), ("sodipodi", "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"),
             ("xlink", "http://www.w3.org/1999/xlink"), ("rdf", "http://www.w3.org/1999/02/22-rdf-syntax-ns#"), ("cc", "http://creativecommons.org/ns#"),
             ("dc", "http://purl.org/dc/elements/1.1/")):
    ET.register_namespace(p, u)

# Every position is in the picture's own units (the source file's user units). "at" is the letter's circle, "to" the
# point on the part. A = what the card's option list calls A, and so on (backend cards neet-bio-diagram-<kind>-<letter>).
ART = {
    "heart": {
        "file": "Diagram_of_the_human_heart_(no_labels).svg", "box": [-70, 0, 673, 641],
        "title": "Human heart · front view, cut open", "note": "The heart's right side is on your left.",
        "credit": "Picture: Wapcaplet, Stenemo · Wikimedia Commons · CC BY-SA 4.0",
        "parts": {"A": "Right atrium", "B": "Right ventricle", "C": "Left atrium", "D": "Left ventricle", "E": "Aorta", "F": "Pulmonary artery"},
        "labels": {"A": {"at": [-40, 330], "to": [135, 345]}, "B": {"at": [-40, 560], "to": [215, 525]},
                   "C": {"at": [573, 330], "to": [330, 285]}, "D": {"at": [573, 500], "to": [440, 520]},
                   "E": {"at": [-40, 60], "to": [238, 118]}, "F": {"at": [573, 150], "to": [390, 176]}},
    },
    "nephron": {
        "file": "Nephron_illustration.svg", "box": [0, 0, 550, 570], "hide": ["Label lines", "Labels (numeric)", "Labels (English)"],
        "title": "Nephron with its blood vessels", "note": "Not to scale.",
        "credit": "Picture: Burton Radons · Wikimedia Commons · CC0",
        "parts": {"A": "Glomerulus", "B": "Bowman's capsule", "C": "Proximal convoluted tubule", "D": "Loop of Henle", "E": "Distal convoluted tubule", "F": "Collecting duct"},
        # Started from where the picture's own lines for 1, 3, 4, 7, 6 and 8 pointed; C, D and E were moved to points that
        # all three checking models name the same way (tools/wc_bio_check.py), clear of the blood vessels around the tubule.
        "labels": {"A": {"at": [28, 22], "to": [143.4, 122.9]}, "B": {"at": [226, 22], "to": [179.0, 98.8]},
                   "C": {"at": [22, 200], "to": [58, 140]}, "D": {"at": [526, 352], "to": [305, 515]},
                   "E": {"at": [526, 208], "to": [345, 85]}, "F": {"at": [526, 470], "to": [476.6, 426.3]}},
    },
    "flower": {
        "file": "Mature_flower_diagram.svg", "box": [130, 40, 440, 360],
        "title": "Bisexual flower · cut lengthwise", "note": "Not to scale.",
        # The inset pistil and stamen, their lines and circles, the coloured backgrounds and every word go.
        "drop": ["path3211", "ellipse3200", "path2581", "path2577", "path248", "path250", "path252", "path254", "path8", "path334", "path1819",
                 "path336", "path1190", "path1201", "circle1924", "path1926"],
        "drop_x_from": 520,  # anything wholly right of this (the stamen inset's pollen) goes too
        "credit": "Picture: Mariana Ruiz (LadyofHats) · Wikimedia Commons · public domain",
        "parts": {"A": "Stigma", "B": "Style", "C": "Ovary", "D": "Anther", "E": "Filament", "F": "Sepal"},
        "labels": {"A": {"at": [455, 70], "to": [362.0, 135.0]}, "B": {"at": [160, 120], "to": [353.6, 172.2]},
                   "C": {"at": [160, 245], "to": [330, 266]}, "D": {"at": [545, 150], "to": [393.0, 166.0]},
                   "E": {"at": [160, 185], "to": [297, 210]}, "F": {"at": [545, 330], "to": [385, 275]}},
    },
}
R = {"heart": 25, "nephron": 21, "flower": 16}  # the letter circle's radius in each picture's units (about 3.7% of the width)


def clean(kind: str) -> str:
    a = ART[kind]
    tree = ET.parse(SRC / a["file"])
    root = tree.getroot()
    parents = {c: p for p in root.iter() for c in p}
    for e in list(root.iter()):
        tag = e.tag.split("}")[-1]
        if tag in ("text", "flowRoot") or e.get(INK) in a.get("hide", []) or e.get("id") in a.get("drop", []):
            if e in parents:
                parents[e].remove(e)
        elif kind == "flower" and tag in ("path", "line", "polyline") and "ff0000" in (e.get("style", "") + e.get("stroke", "")).lower():
            parents[e].remove(e)  # the red label lines
    x, y, w, h = a["box"]
    root.set("viewBox", f"{x} {y} {w} {h}")
    root.set("width", str(w))
    root.set("height", str(h))
    svg = ET.tostring(root, encoding="unicode")
    if kind == "flower" and a.get("drop_x_from"):
        svg = _drop_right(svg, a["drop_x_from"])
    return svg


def _drop_right(svg: str, x_from: float) -> str:
    """The stamen inset's small pieces (pollen grains, microsporangia) by where they are, read with svgelements."""
    import svgelements as se
    doc = se.SVG.parse(io.StringIO(svg))
    k = float(ART["flower"]["box"][2]) / doc.width
    ids = set()
    for e in doc.elements():
        if isinstance(e, se.Shape) and getattr(e, "id", None):
            bb = e.bbox()
            if bb and bb[0] * k + ART["flower"]["box"][0] >= x_from:
                ids.add(e.id)
    for i in ids:
        svg = re.sub(r'<(path|circle|ellipse)[^>]*id="%s"[^>]*/>' % re.escape(i), "", svg)
    return svg


def main():
    OUT_IMG.mkdir(parents=True, exist_ok=True)
    PREVIEW.mkdir(exist_ok=True)
    spec = {}
    for kind, a in ART.items():
        svg = clean(kind)
        x, y, w, h = a["box"]
        png = cairosvg.svg2png(bytestring=svg.encode(), output_width=1200, background_color="white")
        img = Image.open(io.BytesIO(png)).convert("RGB")
        img.save(OUT_IMG / f"{kind}.webp", "WEBP", quality=88, method=6)
        spec[kind] = {"box": a["box"], "r": R[kind], "title": a["title"], "note": a["note"], "credit": a["credit"], "parts": a["parts"], "labels": a["labels"],
                      "image": f"{kind}.webp", "px": list(img.size)}
        for t in [None, *a["labels"]]:
            cairosvg.svg2png(bytestring=bio_figure.page(png, a["box"], a["labels"], R[kind], t).encode(), write_to=str(PREVIEW / f"{kind}_{t or 'all'}.png"), output_width=900)
        print(kind, img.size, (OUT_IMG / f"{kind}.webp").stat().st_size // 1024, "KB")
    OUT_JSON.write_text(json.dumps(spec, indent=1) + "\n")


if __name__ == "__main__":
    sys.exit(main())
