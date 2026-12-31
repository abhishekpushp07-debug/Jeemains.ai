"""P152 ($0): one student-readable Beyond NCERT source line for every published NEET Match set.

    "NMC NEET 2026 syllabus · <topic from nmc2026_neet_map.json>" + " (<named reference>)" when the old line names a specific one
    (pre-2023 NCERT XI 4.1 / NCERT Exemplar / NEET 2019 PYQ / HC Verma / NCERT Lab Manual). Vague words ("standard textbook",
    "NEET past papers") are dropped. The topic is the syllabus phrase of the set's own NEET chapter with the most words in common
    with the set's anchor + tiles; ties / no overlap go to hand review (`plan()` lists them, `apply()` takes the hand answers).
"""
import json
import re
from pathlib import Path

MAP = json.loads(Path("/app/backend/data/match/nmc2026_neet_map.json").read_text())["chapters"]
PREFIX = "NMC NEET 2026 syllabus · "
VAGUE = re.compile(r"\b(standard|textbooks?|past papers?|common knowledge|JEE)\b", re.I)
STOP = set("""the and for with from into their its are was were has have this that these those of in on to by as at or an a be is it
which other some each such than then also between within about between using use used based only all any more most less very
elementary idea ideas concept concepts general introduction including types type their basic simple""".split())
SPLIT = re.compile(r"[;•\n]|\.{2,}|(?<=[a-z\)])\.\s")


JUNK = re.compile(r"\d+\s+\d+\s+\d+\s+File No\..*?\d\d:\d\d pm|\(To be dealt[^)]*\)|\(Brief account only\)", re.S)


def phrases(ch: str) -> list[str]:
    """the chapter's NMC topics, cut at ; • : , into short student-readable phrases (PDF page furniture removed)"""
    out = []
    for p in SPLIT.split(JUNK.sub(" ", MAP[ch]["topics"])):
        for q in re.split(r"[:,]|\s[-–]\s", p):
            q = re.sub(r"\s+", " ", q).strip(" .:-,()–")
            if 4 <= len(q) <= 80 and not re.match(r"(and|or|the following|following)\b", q, re.I):
                q = q.capitalize() if q.isupper() else q
                out.append(q[0].upper() + q[1:])
    return list(dict.fromkeys(out))


def toks(t: str) -> set:
    t = re.sub(r"[^a-z0-9 ]", " ", t.lower())
    return {w[:5] for w in t.split() if len(w) >= 3 and w not in STOP}


def topic(s: dict) -> tuple[str | None, list]:
    me = toks(s["anchor"]["text"]) | {w for f in s["fact_pool"] for w in toks(f["text"])}
    sc = sorted(((len(me & toks(p)), -len(p), p) for p in phrases(s["chapter_id"])), reverse=True)
    best = sc[0] if sc else (0, 0, None)
    second = sc[1][0] if len(sc) > 1 else 0
    return (best[2] if best[0] >= 2 or (best[0] == 1 and second == 0) else None), sc[:3]


CH1 = {"neet-bio-11-the-living-world", "neet-chem-11-some-basic-concepts-of-chemistry", "neet-phy-11-units-and-measurement"}
NO_SECTION = {"neet-phy-12-experimental-skills", "neet-chem-12-principles-related-to-practical-chemistry"}


def ref(old: str, ch: str) -> str | None:
    o = old or ""
    cls = "XII" if "-12-" in ch else "XI"
    m = re.search(r"pre-2023[^,]*?NCERT(?:\s+Biology|\s+Chemistry|\s+Physics)?\s*(XII|XI)?\s*([\d][\d.]*)?", o, re.I)
    m2 = re.search(r"NCERT(?:\s+Biology|\s+Chemistry|\s+Physics)?\s*(XII|XI)?\s*\(pre-2023 edition\)[^,]*,\s*(?:\S+\.pdf,\s*)?(?:section\s*)?([\d][\d.]*)", o, re.I)
    if m2:
        return f"pre-2023 NCERT {m2.group(1) or cls} {m2.group(2).rstrip('.')}"
    if m:
        k, sec = m.group(1), m.group(2)
        if sec and (ch in NO_SECTION or (sec.startswith("1.") and ch not in CH1)):
            sec = None  # a card default ("XI 1.1") or a section from another chapter: keep only the named book
        return "pre-2023 NCERT" + (f" {k or cls}" if (k or sec) else "") + (f" {sec.rstrip('.')}" if sec else "")
    y = re.search(r"NEET\s*(20\d\d)", o)
    if y:
        return f"NEET {y.group(1)} PYQ"
    if re.search(r"exemplar", o, re.I):
        return "NCERT Exemplar"
    if re.search(r"H\.?\s*C\.?\s*Verma", o, re.I):
        return "HC Verma"
    lm = re.search(r"NCERT\s*(Biology|Chemistry|Physics)?\s*Lab(?:oratory)? Manual(,\s*Exp\.?\s*\d+)?", o, re.I)
    if lm:
        return "NCERT " + (f"{lm.group(1).title()} " if lm.group(1) else "") + "Lab Manual" + (lm.group(2) or "")
    return None


def line(t: str, r: str | None) -> str:
    return PREFIX + t + (f" ({r})" if r else "")


def ok_line(src: str) -> bool:
    """the guard: names NMC + a topic, no vague word, no 'JEE'"""
    return bool(src) and src.startswith(PREFIX) and len(src) > len(PREFIX) + 3 and not VAGUE.search(src)


FIX = [("Modem ", "Modern "), ("anzymes", "enzymes"), ("Morror", "Mirror"), ("Group -13", "Group 13"), ("Carbodydrates", "Carbohydrates"),
       ("Fiagellar", "Flagellar"), ("forsimple", "for simple"), ("Oxalic- acid", "Oxalic acid"), ("environmentPopulation", "environment; Population"),
       ("humanscentral", "humans: central"), ("Surf ace", "Surface"), ("\uf061", "α"), ("\uf044", "Δ"),
       ("S of the universe and G of the system", "ΔS of the universe and ΔG of the system"), (") Covalent bond fission", ")"),
       ("abuse.Tobacco abuse", "abuse; tobacco abuse"), (" Respiratory volumes", "; respiratory volumes"), ("HCN. NH3", "HCN, NH3"),
       ("elements atomic and ionic radii", "elements: atomic and ionic radii"), ("Group 18 Elements General Introduction", "Group 18 elements: general introduction"),
       ("-vaccines", ": vaccines"), ("Biomolecules-structure", "Biomolecules: structure")]
EXACT = {"The focal length of": "Focal length of mirrors and a convex lens by the parallax method"}


def tidy(t: str, ch: str | None = None) -> str:
    t = re.sub(r"^\s*\d+\.\s*", "", t).strip()
    t = EXACT.get(t, t)
    for a, b in FIX:
        t = t.replace(a, b)
    t = re.sub(r"(?<=[a-z]{3})-(?=[A-Z][a-z])", ": ", t)
    t = re.sub(r"\s*-\s*(?=[A-Za-z])", lambda m: "-" if m.group(0) == "-" else ": ", t) if " -" in t or "- " in t else t
    t = re.sub(r"^\s*\d+\.\s*", "", re.sub(r"\s+", " ", t)).strip(" .,;:")
    if t.count("(") > t.count(")"):  # a phrase cut inside brackets: close it, or drop a one-word stub like "(principal"
        head, _, inner = t.rpartition("(")
        t = head.strip() if len(inner.split()) <= 1 else t + ")"
    t = t[0].upper() + t[1:]
    if ch and len(t.split()) <= 2:  # "Properties", "Oxidation states": say whose
        title = MAP[ch]["title"]
        if not set(t.lower().split()) <= set(title.lower().split()):
            t = f"{title}: {t}"
    return t


def plan(db, decisions: dict, order: list) -> list:
    """decisions[i]: phrase index of the set's own chapter, '=<topic text from the map>' or 'Q:<reason>' (quarantine)"""
    out = []
    for i, sid in enumerate(order):
        s = db.match_v1_sets.find_one({"set_id": sid}, {"_id": 0})
        dec = decisions[str(i)]
        if isinstance(dec, str) and dec.startswith("Q:"):
            out.append({"set_id": sid, "chapter_id": s["chapter_id"], "quarantine": dec[2:], "old": s["beyond_ncert"].get("source", "")})
            continue
        t = dec[1:] if isinstance(dec, str) else phrases(s["chapter_id"])[dec]
        new = line(tidy(t, s["chapter_id"]), ref(s["beyond_ncert"].get("source", ""), s["chapter_id"]))
        out.append({"set_id": sid, "chapter_id": s["chapter_id"], "source": new, "old": s["beyond_ncert"].get("source", "")})
    return out
