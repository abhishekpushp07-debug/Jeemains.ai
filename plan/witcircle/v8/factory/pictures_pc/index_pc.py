"""Physics and Chemistry pictures, pocket 1: the NCERT index (as pictures/ncert_index.py is for Biology). For each of the
app's NEET Physics and Chemistry chapters, from NCERT's own Class 11 and 12 books (the 2026-27 reprints): its wording
(a picture's label must be an NCERT term), its figure captions (what to look for) and its sentences (a card's
explanation is NCERT's own sentence). p-Block and Practical Chemistry are not in the current books: the words of the
app's own cards of that chapter stand in (no explanation sentence is taken from them). Free: no model is called.

    cd /app/plan/witcircle/v8/factory && python3 pictures_pc/index_pc.py
"""
import asyncio
import json
import re
import sys
from pathlib import Path

import pymupdf

pymupdf.TOOLS.mupdf_display_errors(False)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "pictures"))
import common as C  # noqa: E402
from ncert_index import norm  # noqa: E402

SRC = C.CACHE / "ncert_pc"  # the books (ncert.nic.in), with the other factory caches
OUT = C.DATA / "ncert_pc.json"  # kept (data/), not in the /tmp cache
PHYSICS = {
    "Units & Measurements": ["keph101"], "Kinematics": ["keph102", "keph103"], "Laws of Motion": ["keph104"],
    "Circular Motion": ["keph103", "keph104"], "Work Energy Power": ["keph105"], "Centre of Mass & Collisions": ["keph106", "keph105"],
    "Rotational Motion": ["keph106"], "Gravitation": ["keph107"], "Elasticity": ["keph201"], "Fluid Mechanics": ["keph202"],
    "Thermal Properties": ["keph203"], "Thermodynamics": ["keph204"], "Kinetic Theory": ["keph205"], "Oscillations": ["keph206"],
    "Waves": ["keph207"], "Electrostatics": ["leph101", "leph102"], "Capacitance": ["leph102"], "Current Electricity": ["leph103"],
    "Magnetic Effects of Current": ["leph104"], "Magnetism & Matter": ["leph105"], "Electromagnetic Induction": ["leph106"],
    "Alternating Current": ["leph107"], "Electromagnetic Waves": ["leph108"], "Ray Optics": ["leph201"], "Wave Optics": ["leph202"],
    "Dual Nature": ["leph203"], "Atoms": ["leph204"], "Nuclei": ["leph205"], "Semiconductors": ["leph206"],
}
CHEMISTRY = {
    "Mole Concept": ["kech101"], "Atomic Structure": ["kech102"], "Periodic Properties": ["kech103"], "Chemical Bonding": ["kech104"],
    "Chemical Thermodynamics": ["kech105"], "Chemical Equilibrium": ["kech106"], "Ionic Equilibrium": ["kech106"],
    "Redox Reactions": ["kech201"], "General Organic Chemistry": ["kech202"], "Purification & Characterisation": ["kech202"],
    "Hydrocarbons": ["kech203"], "Solutions": ["lech101"], "Electrochemistry": ["lech102"], "Chemical Kinetics": ["lech103"],
    "d & f Block": ["lech104"], "Coordination Compounds": ["lech105"], "Haloalkanes & Haloarenes": ["lech201"],
    "Alcohols Phenols & Ethers": ["lech202"], "Aldehydes Ketones & Carboxylic Acids": ["lech203"], "Amines": ["lech204"],
    "Biomolecules": ["lech205"], "p-Block": ["kech103"], "Practical Chemistry": ["kech202"],
}
NO_BOOK = {"p-Block", "Practical Chemistry"}  # the cards' own words stand in for the book
SUBJECT = {**{c: "Physics" for c in PHYSICS}, **{c: "Chemistry" for c in CHEMISTRY}}
CHAPTERS = {**PHYSICS, **CHEMISTRY}
CAPTION = re.compile(r"^(?:FIGURE|Figure|Fig\.?)\s*(\d+\.\d+)\s*[:.]?\s*(.{4,140})$")
HEAD = re.compile(r"^\s*(\d+\.\d+(?:\.\d+)?)\s+([A-Z][A-Za-z ,’'\-–()]{3,60})\s*$")


def book(code: str) -> dict:
    doc = pymupdf.open(str(SRC / f"{code}.pdf"))
    pages = [p.get_text() for p in doc]
    captions, heads = [], []
    for line in "\n".join(pages).splitlines():
        line = line.strip()
        m = CAPTION.match(line)
        if m:
            captions.append({"no": m.group(1), "text": m.group(2).strip(" :.")})
        h = HEAD.match(line)
        if h and not h.group(2).strip().endswith(("Figure", "Table")):
            t = h.group(2).strip()
            heads.append(t.title() if t.isupper() else t)
    return {"text": "\n".join(pages), "captions": captions, "heads": list(dict.fromkeys(heads))[:40]}


async def build() -> dict:
    d = C.db()
    books = {code: book(code) for code in sorted({c for cs in CHAPTERS.values() for c in cs})}
    out = {}
    for ch, codes in CHAPTERS.items():
        text = "\n".join(books[c]["text"] for c in codes)
        flat = re.sub(r"\s+", " ", re.sub(r"-\s*\n\s*", "", text))
        sentences = [x.strip() for x in re.split(r"(?<=[.!?])\s+(?=[A-Z(])", flat) if 40 <= len(x.strip()) <= 260]
        extra = ""
        if ch in NO_BOOK:
            sentences = []
            extra = " ".join([c["prompt"] + " " + " ".join(map(str, c["options"])) + " " + (c.get("explain") or "")
                              async for c in d.rf_cards.find({"subject": "Chemistry", "chapter": ch, "retired": {"$ne": True}},
                                                             {"_id": 0, "prompt": 1, "options": 1, "explain": 1})])
        seen, captions = set(), []
        for c in codes:
            for cap in books[c]["captions"]:
                if cap["text"].lower() not in seen:
                    seen.add(cap["text"].lower())
                    captions.append(cap)
        out[ch] = {"codes": codes, "subject": SUBJECT[ch], "captions": captions, "heads": [h for c in codes for h in books[c]["heads"]],
                   "sentences": sentences, "norm": norm(text + " " + extra), "from_cards": ch in NO_BOOK}
    OUT.write_text(json.dumps(out, ensure_ascii=False))
    return out


def load() -> dict:
    return json.loads(OUT.read_text()) if OUT.exists() else asyncio.run(build())


if __name__ == "__main__":
    idx = asyncio.run(build())
    for ch, v in idx.items():
        print(f"{v['subject'][:4]} {ch[:36]:36} captions {len(v['captions']):3} heads {len(v['heads']):3} sentences {len(v['sentences']):4} chars {len(v['norm'])}")
