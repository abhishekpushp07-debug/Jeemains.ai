"""Root (iteration 90) figure gates, on top of kit.card_figure_problems:
- molecule identity: a card that names a compound must draw THAT compound - a curated table (geometry included, e.g. cisplatin is
  cis) first, else PubChem PUG-REST (free, cached on disk): drawn formula and InChIKey must match;
- pair direction: a card that says like poles / charges REPEL never draws attraction (and 'attract' never draws repulsion);
- field type: an electric-field / Gauss card never draws B loops (wire / solenoid), a magnetic-field card never draws E lines;
- sig-fig tiles: the number drawn must be a number in the card."""
import json
import os
import re
import urllib.parse
import urllib.request

from . import kit

CACHE = os.path.join(os.path.dirname(__file__), "data", "pubchem_cache.json")
CURATED = {  # compounds whose identity InChI cannot settle (square-planar cis/trans) or that cards name often
    "cisplatin": {"family": "complex", "metal": "Pt", "ligands": ["Cl", "Cl", "NH3", "NH3"], "geometry": "cis", "formula": "Cl2H6N2Pt"},
    "transplatin": {"family": "complex", "metal": "Pt", "ligands": ["Cl", "Cl", "NH3", "NH3"], "geometry": "trans", "formula": "Cl2H6N2Pt"},
}


def _cache() -> dict:
    try:
        return json.load(open(CACHE))
    except (OSError, ValueError):
        return {}


def pubchem(name: str):
    """{formula, inchikey, smiles} for a compound name, or None. Cached: each name is fetched once, ever."""
    key = name.strip().lower()
    c = _cache()
    if key in c:
        return c[key]
    url = ("https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/" + urllib.parse.quote(key) +
           "/property/MolecularFormula,InChIKey,SMILES/JSON")
    try:
        p = json.load(urllib.request.urlopen(url, timeout=8))["PropertyTable"]["Properties"][0]
        out = {"formula": p.get("MolecularFormula"), "inchikey": p.get("InChIKey"), "smiles": p.get("SMILES")}
    except Exception:  # noqa: BLE001 -- 404 (not a compound name) or offline: unknown, never a guess
        out = None
    c[key] = out
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(c, open(CACHE, "w"), indent=1)
    return out


def _counts(formula: str) -> dict:
    out = {}
    for el, n in re.findall(r"([A-Z][a-z]?)(\d*)", re.sub(r"[+\-]\d*$", "", formula or "")):
        out[el] = out.get(el, 0) + int(n or 1)
    return out


def molecule_problems(card: dict, spec: dict) -> list[str]:
    fam = spec.get("family")
    text = " ".join(str(card.get(k) or "") for k in ("title", "gist"))
    named = [n for n in CURATED if re.search(r"\b" + n + r"\b", text, re.I)]
    name = str(spec.get("name") or "").strip().lower()
    out = []
    want = CURATED.get(name) or (CURATED[named[0]] if named and fam in ("skeletal", "complex") else None)
    if want:
        if fam != want["family"]:
            return [f"molecule: {name or named[0]} must be drawn as a {want['geometry']} square-planar complex (complex template)"]
        if spec.get("geometry") != want["geometry"] or sorted(spec.get("ligands") or []) != want["ligands"]:
            out.append(f"molecule: {name or named[0]} is {want['geometry']} with ligands {want['ligands']}")
        return out
    if fam != "skeletal" or not name:
        return out
    from rdkit import Chem
    from rdkit.Chem import rdMolDescriptors
    smis = spec.get("resonance") or [spec.get("smiles")]
    m = Chem.MolFromSmiles(str(smis[0] or ""))
    ref = pubchem(name)
    if m is None or not ref:
        return out
    if _counts(rdMolDescriptors.CalcMolFormula(m)) != _counts(ref["formula"]):
        out.append(f"molecule: the SMILES drawn is {rdMolDescriptors.CalcMolFormula(m)}, but {name} is {ref['formula']}")
    else:
        k, rk = Chem.MolToInchiKey(m) or "", ref.get("inchikey") or ""
        stereo = rk[15:25] != "UHFFFAOYSA"
        if k[:14] != rk[:14] or (stereo and k[:25] != rk[:25]):
            out.append(f"molecule: the structure drawn is not {name} (InChIKey {k[:14]} vs {rk[:14]}{', stereo differs' if stereo else ''})")
    return out


REPEL = re.compile(r"\brepel|\brepuls|\blike (?:poles|charges)\b", re.I)
ATTRACT = re.compile(r"\battract", re.I)
E_CARD = re.compile(r"\belectric field|\bgauss|\bcoulomb|\bpoint charge|\belectric flux|\bE[- ]field", re.I)
B_CARD = re.compile(r"\bmagnetic field|\bbiot|\bampere|\bsolenoid|\bB[- ]field|\bmagnetic flux|\b(?:dia|para|ferro)?magnet", re.I)


def direction_problems(card: dict, spec: dict) -> list[str]:
    fam = spec.get("family")
    tg = " ".join(str(card.get(k) or "") for k in ("title", "gist"))
    out = []
    if fam == "pair":
        kind = spec.get("kind", "contact")
        attract = kind in ("attract", "gravity", "magnet", "tension", "string")
        if REPEL.search(tg) and not ATTRACT.search(tg) and attract:
            out.append("pair: the card says the bodies repel, but the figure draws attraction (use kind 'repel')")
        if ATTRACT.search(tg) and not REPEL.search(tg) and kind in ("repel", "like"):
            out.append("pair: the card says the bodies attract, but the figure draws repulsion")
    if fam == "field":
        b_drawn = spec.get("kind") in ("wire", "solenoid", "sample")
        if "magnet" in str(card.get("chapter_id") or ""):  # a magnetism chapter's Gauss's law is the magnetic one
            tg = tg + " magnetic field"
        if b_drawn and E_CARD.search(tg) and not B_CARD.search(tg):
            out.append("field: an electric-field card drawn with magnetic B loops (use charges)")
        if not b_drawn and B_CARD.search(tg) and not E_CARD.search(tg):
            out.append("field: a magnetic-field card drawn with electric field lines (use wire / solenoid)")
    body = " ".join(str(card.get(k) or "") for k in ("title", "gist", "core", "example", "shortcut", "trap", "insight"))
    nums = set(re.findall(r"\d+(?:\.\d+)?", body.replace(",", "")))
    num_in = lambda v: v is None or any(abs(float(n) - abs(float(v))) < 1e-9 for n in nums)
    if fam == "nreaction" and spec.get("Q_MeV") is not None and not num_in(spec["Q_MeV"]):
        out.append(f"nreaction: Q = {spec['Q_MeV']} MeV on the figure is not the card's value")
    if fam == "optics" and spec.get("u") is not None and spec.get("units", "f") != "px":  # root (91): object at the card's u
        mu = re.search(r"\bu\s*=\s*[−-]?\s*(\d+(?:\.\d+)?)\s*cm", body)
        mf = re.search(r"\bf\s*=\s*[−+-]?\s*(\d+(?:\.\d+)?)\s*cm", body)
        if mu and mf and float(mf.group(1)) and abs(abs(float(spec["u"])) - float(mu.group(1)) / float(mf.group(1))) > 0.05:
            out.append(f"optics: the object is at {spec['u']} f, but the card has u = {mu.group(1)} cm, f = {mf.group(1)} cm")
    if fam == "venn" and not re.search(r"\bboth\b|overlap|common|intersect|union|subset|shared|neither|belong", body, re.I):
        out.append("venn: only for genuine set / overlap ideas (use a bar or fraction figure)")
    if fam == "sigfig":
        v = str(spec.get("value") or "")
        body = " ".join(str(card.get(k) or "") for k in ("title", "gist", "core", "example", "shortcut", "trap"))
        if v and v not in body.replace(",", ""):
            out.append(f"sigfig: the number drawn ({v}) is not in the card")
    return out


_base = kit.card_figure_problems


def card_figure_problems(card: dict) -> list[str]:
    p = _base(card)
    spec = card.get("figure")
    if isinstance(spec, dict) and spec:
        p += ["figure: " + x for x in molecule_problems(card, spec) + direction_problems(card, spec)]
    return p


kit.card_figure_problems = card_figure_problems
