"""Biology pictures, pocket 1: the NCERT index. For each of the app's 32 Biology chapters, from NCERT's own book:
its wording (every label on a picture must be an NCERT term), its figure captions (what to look for), the organism
names it prints in italics with their section (what a photo card asks, and its distractors), and its sentences (a
card's explanation is NCERT's own sentence about the part). Free: no model is called.

    cd /app/plan/witcircle/v8/factory && python3 pictures/ncert_index.py
"""
import json
import re
import sys
from pathlib import Path

import pymupdf

pymupdf.TOOLS.mupdf_display_errors(False)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import common as C  # noqa: E402

OUT = C.DATA / "ncert_bio.json"  # kept (data/), not in the /tmp cache
# The app's chapter -> NCERT Class 11 (kebo1NN) or Class 12 (lebo1NN) book chapter (the 2026-27 reprints)
CHAPTERS = {
    "The Living World": "kebo101", "Biological Classification": "kebo102", "Plant Kingdom": "kebo103", "Animal Kingdom": "kebo104",
    "Morphology of Flowering Plants": "kebo105", "Anatomy of Flowering Plants": "kebo106", "Structural Organisation in Animals": "kebo107",
    "Cell: The Unit of Life": "kebo108", "Biomolecules": "kebo109", "Cell Cycle and Cell Division": "kebo110",
    "Photosynthesis in Higher Plants": "kebo111", "Respiration in Plants": "kebo112", "Plant Growth and Development": "kebo113",
    "Breathing and Exchange of Gases": "kebo114", "Body Fluids and Circulation": "kebo115", "Excretory Products and their Elimination": "kebo116",
    "Locomotion and Movement": "kebo117", "Neural Control and Coordination": "kebo118", "Chemical Coordination and Integration": "kebo119",
    "Sexual Reproduction in Flowering Plants": "lebo101", "Human Reproduction": "lebo102", "Reproductive Health": "lebo103",
    "Principles of Inheritance and Variation": "lebo104", "Molecular Basis of Inheritance": "lebo105", "Evolution": "lebo106",
    "Human Health and Disease": "lebo107", "Microbes in Human Welfare": "lebo108", "Biotechnology: Principles and Processes": "lebo109",
    "Biotechnology and its Applications": "lebo110", "Organisms and Populations": "lebo111", "Ecosystem": "lebo112",
    "Biodiversity and Conservation": "lebo113",
}
NOT_NAMES = {"et", "al", "in", "vitro", "vivo", "sp", "spp", "var", "etc", "i", "e", "viz", "per", "se", "de", "novo", "situ"}


def norm(s: str) -> str:
    """Lower case letters and single spaces: how labels and book text are compared."""
    s = s.lower().replace("ﬁ", "fi").replace("ﬂ", "fl")
    s = re.sub(r"-\s*\n\s*", "", s)
    return " " + re.sub(r"[^a-z]+", " ", s).strip() + " "


def chapter(code: str) -> dict:
    doc = pymupdf.open(str(C.PILOT_SRC / f"{code}.pdf"))
    text, captions, names, section = [], [], {}, ""
    for page in doc:
        text.append(page.get_text())
        for b in page.get_text("dict")["blocks"]:
            for line in b.get("lines", []):
                spans = line["spans"]
                whole = "".join(s["text"] for s in spans).strip()
                bold = [s for s in spans if "Bold" in s["font"] and s["size"] >= 11]
                if bold and re.match(r"^\d+\.\d+(\.\d+)?$", bold[0]["text"].strip()):
                    section = bold[0]["text"].strip()
                m = re.match(r"^Figure\s*(\d+\.\d+)\s*(.*)$", whole)
                if m and any("Demi" in s["font"] or "Bold" in s["font"] for s in spans[:1]):
                    captions.append({"no": m.group(1), "text": m.group(2).strip(" :.")})
                for s in spans:
                    if "Italic" not in s["font"] or not 8.5 <= s["size"] <= 11.5:
                        continue
                    for w in re.findall(r"\b[A-Z][a-z]{3,}(?:\s+[a-z]{4,})?\b", s["text"]):
                        if w.split()[0].lower() not in NOT_NAMES:
                            names.setdefault(w.split()[0], section)
    body = "\n".join(text)
    flat = re.sub(r"\s+", " ", re.sub(r"-\s*\n\s*", "", body))
    lower = set(re.findall(r"\b[a-z]{4,}\b", body))  # a genus is never printed in lower case; "Blood", "Tissue" are
    names = {n: sec for n, sec in names.items() if n.lower() not in lower and n.lower() not in NOT_NAMES}
    sentences = [x.strip() for x in re.split(r"(?<=[.!?])\s+(?=[A-Z(])", flat) if 40 <= len(x.strip()) <= 260]
    return {"code": code, "captions": captions, "names": names, "sentences": sentences, "norm": norm(body)}


def build() -> dict:
    out = {ch: chapter(code) for ch, code in CHAPTERS.items()}
    OUT.write_text(json.dumps(out, ensure_ascii=False))
    return out


def load() -> dict:
    return json.loads(OUT.read_text()) if OUT.exists() else build()


def sentence_about(index: dict, chapter_name: str, term: str) -> str:
    """NCERT's own first sentence naming the term in that chapter ("" when there is none)."""
    t = norm(term)
    for s in index[chapter_name]["sentences"]:
        if t in norm(s):
            return s
    return ""


if __name__ == "__main__":
    idx = build()
    for ch, d in idx.items():
        print(f"{ch[:34]:34} captions {len(d['captions']):3} names {len(d['names']):3} sentences {len(d['sentences']):4} | {', '.join(list(d['names'])[:6])}")
