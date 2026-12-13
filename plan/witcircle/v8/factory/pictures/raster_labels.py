"""Biology pictures, pocket 3b: a labelled picture (PNG or JPEG, labels printed in it: OpenStax, Blausen, Servier and
most Commons diagrams) becomes a lettered picture. Tesseract (free, open source) finds each printed label, the label is
covered with the paper's own colour, and the letter goes where it was (svg_labels.place / letters do the rest).
"""
import io
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image

import svg_labels as S

MIN_CONF = 70


def _words(img: Image.Image) -> list:
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        img.save(f.name)
        try:  # one thread each (three collectors share the machine); a picture OCR cannot read in 3 minutes is left out
            out = subprocess.run(["tesseract", f.name, "stdout", "--psm", "11", "tsv"], capture_output=True, text=True, timeout=180,
                                 env={**os.environ, "OMP_THREAD_LIMIT": "1"}).stdout
        except subprocess.TimeoutExpired:
            return []
    rows = []
    for line in out.splitlines()[1:]:
        p = line.split("\t")
        if len(p) < 12 or not p[11].strip():
            continue
        try:
            conf = float(p[10])
        except ValueError:
            continue
        rows.append({"key": (int(p[2]), int(p[3]), int(p[4])), "x0": int(p[6]), "y0": int(p[7]), "x1": int(p[6]) + int(p[8]),
                     "y1": int(p[7]) + int(p[9]), "text": p[11].strip(), "conf": conf})
    return rows


def read(data: bytes) -> dict:
    """{"png": the picture with its labels covered (RGB), "labels": [{text, box}]} or {} when it has too few labels."""
    try:
        img = Image.open(io.BytesIO(data))
        if img.mode in ("RGBA", "LA", "PA") or (img.mode == "P" and "transparency" in img.info):  # a clear background on white, not black
            img = Image.alpha_composite(Image.new("RGBA", img.size, "white"), img.convert("RGBA"))
        img = img.convert("RGB")
    except Exception:  # noqa: BLE001
        return {}
    if img.width < 600:
        return {}
    # the labels are read at full size (twice that for a small picture), the picture is lettered at WIDTH
    big = img if img.width >= 1800 else img.resize((img.width * 2, img.height * 2), Image.LANCZOS)
    if max(big.size) > 3200:  # a very large scan: OCR at 3200 px is enough for printed labels
        s = 3200 / max(big.size)
        big = big.resize((round(big.width * s), round(big.height * s)), Image.LANCZOS)
    k = S.WIDTH / big.width
    img = img.resize((S.WIDTH, round(img.height * S.WIDTH / img.width)), Image.LANCZOS)
    lines = {}
    for w in _words(big.convert("L")):
        w = {**w, "x0": round(w["x0"] * k), "y0": round(w["y0"] * k), "x1": round(w["x1"] * k), "y1": round(w["y1"] * k)}
        if w["conf"] < MIN_CONF or not any(ch.isalpha() for ch in w["text"]):
            continue
        lines.setdefault(w["key"], []).append(w)
    labels = []
    for ws in lines.values():
        ws.sort(key=lambda w: w["x0"])
        # one printed label = words on one line with small gaps; a wide gap starts another label
        group = [ws[0]]
        for w in ws[1:]:
            if w["x0"] - group[-1]["x1"] > 1.6 * (group[-1]["y1"] - group[-1]["y0"]):
                labels.append(group)
                group = [w]
            else:
                group.append(w)
        labels.append(group)
    labels = [{"text": " ".join(w["text"] for w in g).strip(" .,:;"), "box": (min(w["x0"] for w in g), min(w["y0"] for w in g),
               max(w["x1"] for w in g), max(w["y1"] for w in g)), "words": [(w["text"].strip(" .,:;"), (w["x0"], w["y0"], w["x1"], w["y1"])) for w in g]}
              for g in labels]
    labels = S._merge([l for l in labels if 2 <= len(l["text"]) <= 48])
    if len(labels) < 4:
        return {}
    a = np.asarray(img).copy()
    h, w = a.shape[:2]
    for l in labels:  # cover the label with the colour of the paper around it
        x0, y0, x1, y1 = l["box"]
        x0, y0, x1, y1 = max(x0 - 3, 0), max(y0 - 3, 0), min(x1 + 4, w), min(y1 + 4, h)
        ring = np.concatenate([a[max(y0 - 2, 0):y0, x0:x1].reshape(-1, 3), a[y1:min(y1 + 2, h), x0:x1].reshape(-1, 3),
                               a[y0:y1, max(x0 - 2, 0):x0].reshape(-1, 3), a[y0:y1, x1:min(x1 + 2, w)].reshape(-1, 3)])
        a[y0:y1, x0:x1] = np.median(ring, axis=0) if len(ring) else 255
    return {"png": Image.fromarray(a), "labels": labels}
