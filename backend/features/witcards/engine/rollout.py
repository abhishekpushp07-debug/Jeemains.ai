"""Phase 62: the Physics rollout. Runs the Phase 61 pipeline (gold.main, lean: Gemini draft -> script rules -> Gemini verify ->
Haiku arbitration -> Haiku 15 % spot-check -> dupe gate -> Figure Kit + collision / FBD / direction gates -> per-card judge) on
any Physics chapter, with the budget governor choosing the card count. Cards serve the matching NEET chapter through links.
    cd /app/backend && python -m features.witcards.engine.rollout jee-phy-11-units-and-measurement [...]"""
import argparse
import json
import os
import re

from . import gold as G
from . import governor as GV
from .core import Run, db
from .text2 import ncert_sections

BATCH1 = ["jee-phy-11-units-and-measurement", "jee-phy-11-motion-in-a-straight-line", "jee-phy-12-current-electricity"]
REPORT = "/app/memory/product/phase62/batches.json"
# the chapter's own picture families (offered to the drafter and every re-spec); unlisted chapters: graph / vectors / mechanics
MEASURE_F = ("sigfig", "rounding", "magnitude", "vernier", "screw_gauge", "parallax", "meniscus", "error_bars", "dims")
FIGS = {"jee-phy-11-units-and-measurement": MEASURE_F, "jee-phy-11-motion-in-a-straight-line": ("graph", "vectors", "mechanics", "relvel"),
        "jee-phy-12-current-electricity": ("circuit", "drift", "graph"), "jee-phy-11-work-energy-and-power": ("mechanics", "graph", "collision", "collision2d", "vcircle"),
        "jee-phy-11-mechanical-properties-of-solids": ("wire", "deform", "graph"),
        "jee-phy-11-motion-in-a-plane": ("projectile", "relvel", "vectors", "graph", "vcircle"),
        "jee-phy-11-system-of-particles-and-rotational-motion": ("torque", "beam", "rollslip", "rolling", "moi", "angmom", "com", "cross", "vectors"),
        "jee-phy-11-gravitation": ("orbit", "satellite", "escape", "shell", "graph", "field"), "jee-phy-12-semiconductor-electronics-materials-devices-and-simple-circuits": ("lattice2d", "band", "pn", "rectifier", "circuit", "graph"),
        "jee-phy-12-electromagnetic-induction": ('lenz', 'eddy', 'lrcurve', "flux", "motional", "faraday", "generator", "coils", "field", "circuit", "graph"), "jee-phy-12-alternating-current": ("phasor", "acpower", "reactance", "lc", "rms", "transformer", "generator", "coils", "circuit", "graph", "wave"),
        "jee-phy-12-ray-optics-and-optical-instruments": ('imagerays', 'sphref', 'prism', 'scope', "refraction", "mirrorrays", "optics", "graph"), "jee-phy-12-wave-optics": ('huygens', 'brewster', "ydse", "singleslit", "polar", "refraction", "wave", "optics"), "jee-phy-12-electromagnetic-waves": ("emwave", "spectrum", "displacement", "antenna", "field", "graph"), "jee-phy-12-experimental-skills": ("vernier", "screw_gauge", "meter_bridge", "circuit", "optics", "pendulum", "graph"),
        "jee-phy-11-waves": ("wave", "graph"), "jee-phy-11-oscillations": ("shm", "pendulum", "graph", "spring", "wave"),
        "jee-phy-11-mechanical-properties-of-fluids": ("hydro", "fluid", "graph", "mechanics"),
        "jee-phy-11-thermal-properties-of-matter": ("expansion", "conduction", "thermometer", "graph"),
        "jee-phy-11-kinetic-theory": ("gasbox", "pv", "graph"),
        "jee-chem-11-structure-of-atom": ("crt", "oildrop", "blackbody", "photocell", "debroglie", "quantum", "wavepacket", "radial", "kenu", "orbital", "aufbau", "boxes", "hlevels", "bohr", "photons", "workfn", "spectrum", "graph"),
        "jee-chem-11-classification-of-elements-and-periodicity-in-properties": ("ptable", "ptrend", "trend", "isoelectronic", "oxides", "mendeleev", "aufbau", "boxes", "graph"),
        "jee-chem-11-chemical-bonding-and-molecular-structure": ("lewisdot", "lewis", "kossel", "overlap", "sigmapi", "vsepr", "hybrid", "dipole", "bornhaber", "mooverlap", "skeletal", "mo", "boxes", "graph"),
        "jee-chem-11-thermodynamics": ("systems", "statefn", "firstlaw", "dhdu", "heatcurve", "bondenth", "entropy", "hess", "bornhaber", "gibbs", "energy", "pv", "graph"),
        "jee-chem-11-equilibrium": ("eqconc", "lechat", "qk", "kpkc", "dgk", "pshift", "catalyst", "conjugate", "weakacid", "kw", "phscale", "buffer", "hydrolysis", "ksp", "qsp", "titration", "graph"),
        "jee-chem-12-chemical-kinetics": ("ratecurve", "arrhenius", "catalyst", "energy", "graph"),
        "jee-chem-12-p-block-elements": ("skeletal", "vsepr", "ptrend", "oxides", "scheme", "apparatus", "graph", "grouptrend", "oxoacid",
                                         "oxnum", "vseprrep", "sigmapi", "hybrid", "ctable"),  # root (20 Dec): Chemistry kits before more text
        "jee-chem-12-the-d-and-f-block-elements": ("magmoment", "lanthanoid", "boxes", "ptable", "oxnum", "dtrend", "dconfig", "oxidant", "chromate", "lnan", "graph"),
        "jee-chem-12-coordination-compounds": ("complex", "cft", "magmoment", "werner", "cname", "geometry", "isomers", "spectro", "stability", "synergic", "skeletal", "graph"),
        "jee-chem-12-haloalkanes-and-haloarenes": ("skeletal", "scheme", "snmech", "curly", "orderbar", "arylres", "inductive", "energy", "graph"),
        "jee-chem-12-alcohols-phenols-and-ethers": ("skeletal", "scheme", "hbond", "inductive", "graph"),
        "jee-chem-12-aldehydes-ketones-and-carboxylic-acids": ("skeletal", "scheme", "inductive", "graph"),
        "jee-chem-12-amines": ("skeletal", "scheme", "inductive", "graph", "basicity", "diazo", "hinsberg"),
        "jee-chem-12-biomolecules": ("skeletal", "scheme", "flow", "graph", "enzyme", "protein4", "dnapair"),
        "jee-chem-12-principles-related-to-practical-chemistry": ("apparatus", "titration", "scheme", "skeletal", "graph"),
        "jee-chem-11-redox-reactions": ("oxnum", "halfrxn", "eseries", "cell", "apparatus", "titration", "graph"),
        "jee-chem-11-organic-chemistry-some-basic-principles-and-techniques": ("skeletal", "scheme", "inductive", "cstab", "cleave", "sigmapi", "apparatus", "graph"),
        "jee-chem-11-hydrocarbons": ("skeletal", "scheme", "newman", "alkanebp", "sigmapi", "energy", "graph"),
        "jee-chem-12-solutions": ("raoult", "henry", "osmosis", "colligative", "graph"),
        "jee-chem-12-electrochemistry": ("cell", "eseries", "nernst", "molarcond", "apparatus", "halfrxn", "graph"),
        "jee-chem-11-some-basic-concepts-of-chemistry": ("molemap", "composition", "limiting", "particles", "apparatus", "skeletal", "graph"),
        "jee-phy-12-electric-charges-and-fields": ("field", "vectors"), "jee-phy-12-moving-charges-and-magnetism": ("field", "vectors", "circuit"),
        "jee-phy-12-electrostatic-potential-and-capacitance": ("field", "circuit", "graph"), "jee-phy-11-thermodynamics": ("pv", "engine", "graph"),
        "jee-phy-12-dual-nature-of-radiation-and-matter": ("photons", "photocell", "workfn", "modern", "graph"), "jee-phy-12-nuclei": ('decaychain', 'nzplot', 'fission', "nucleus", "massdefect", "nreaction", "binding", "modern", "graph"), "jee-phy-12-atoms": ('hseries', "rutherford", "bohr", "hlevels", "modern", "graph", "circle")}
MATH_FAMS = ("fplot", "conic", "tangent", "area", "unitcircle", "trigplot", "numline", "ptree", "perm", "matrix", "argand", "stats", "seq",
             "line2d", "venn", "vectors", "axes3d", "tree", "graph", 'dirangles', 'dr2pt', 'vecalg', 'incline', 'shiftorigin', 'centroid', 'rates')
BIO_FAMS = ("flow", "cycle", "tree", "punnett", "pedigree", "bcell", "mitosis", "dnapair", "pyramid", "popgrowth", "hardy", "graph", "timeline", "dominance", "abo", "sexdet", "repfork", "dogma", "lacoperon", "cellcycle", "divstrip", "foodchain", "heart", "ecg", "nephron", "actionpot", "synapse", "sarcomere", "alveolus", "o2curve", "zscheme", "calvin", "resp", "menstrual", "embryosac", "digestive", "eye", "ear", "stomata", "dblfert", "ncycle", "gel", "pcr", "rdna", "antibody", "neuron", "restmem", "brain", "reflexarc", "resptract", "breathmech", "lungvol", "gastrans", "diffmem", "kidney", "countercurrent", "raas", "gfr", "skeleton", "joints", "musclehier", "crossbridge", "chloroplast", "c4", "photoresp", "chemiosmosis", "spectrum", "glycolysis", "krebs", "ets", "rq", "ferment", "enzyme", "protein4", "gameto", "malerep", "femalerep", "sperm", "plasmid", "bioreactor", "insulin", "selection", "fluidmosaic", "axoneme", "procyte", "filaments", "ribcage", "muscletypes", "belljar", "halfleaf", "chromato", "restriction", "competent", "downstream", "bttoxin", "rnai", "genetherapy", "elisa", "miller", "homology", "melanism", "hominid", "mito", "endomem", "nucleus", "centromere", "ribosome", "nitrowaste", "dialysis", "amphibolic", "acidsol", "polysacch", "nucleotide", "semtubule", "follicle", "mammary", "fertilise", "placenta", "gonadaxis", "dnacontent", "prophase1", "cytokinesis", "floral", "inflor", "aestiv", "placent", "phyllo", "venation", "pollitree", "altgen", "cctime", "haxis", "ctable")
DEFAULT_FIGS = {"chemistry": ("skeletal", "scheme", "energy", "apparatus", "graph"), "biology": BIO_FAMS,
                "maths": MATH_FAMS + ("vec2d", "vec3d", "mapping", "venn2", "pascal", "piecewise", "extrema", "limit", "slopefield", "invtrig", "detarea")}
FIGS["neet-bio-12-ecosystem"] = BIO_FAMS + ("epyramid", "biocycle", "foodchain", "ctable")  # root (20 Dec): Ecosystem kits
FIGS["neet-bio-11-biomolecules"] = BIO_FAMS + ("skeletal", "scheme", "graph", "enzyme", "protein4")  # 18 Dec: shares Chemistry's structure kit (twin memo)


def _subject(ch: str) -> str:
    return "chemistry" if "-chem-" in ch else "maths" if "-math-" in ch else "biology" if "-bio-" in ch else "physics"


def _tf(ch: str) -> bool:
    """Root: template-first + capability pre-flight for every remaining chapter (all Chemistry, Maths, Biology)."""
    return ch in TEMPLATE_FIRST or _subject(ch) in ("chemistry", "maths", "biology")


SECOND = {  # extra templates offered only to the pre-flight re-assignment pass (the cached plan is kept)
    "jee-chem-12-electrochemistry": ("she", "condcell", "kohlrausch", "faradaylaw", "electrolysis", "battery", "dgcell", "oxnum"),
    "jee-chem-12-solutions": ("concunits", "vplower", "vpcurves", "vanthoff", "tonicity", "revosmosis", "hbond", "entropy"),
    "jee-chem-11-redox-reactions": ("onchange", "electrolysis", "she", "dgcell", "kossel", "oxidant", "dconfig"),
    "jee-chem-12-chemical-kinetics": ("dgk", "hladder", "lechat", "ratelaw", "initrates", "kunits", "intrate", "ratetangent", "mbdist", "orient", "curly"),
    "jee-chem-12-coordination-compounds": ("werner", "cname", "geometry", "isomers", "spectro", "stability", "synergic", "cft", "magmoment", "dconfig"),
    "jee-chem-12-the-d-and-f-block-elements": ("dtrend", "dconfig", "oxidant", "chromate", "lnan", "lanthanoid", "magmoment", "geometry"),
    "jee-chem-12-haloalkanes-and-haloarenes": ("curly", "walden", "orderbar", "arylres", "isomers", "cstab", "snmech"),
    "jee-chem-11-chemical-bonding-and-molecular-structure": ("fajans", "radii", "bondorder", "vseprrep", "hbond", "bondenth", "lewis"),
    "jee-chem-11-thermodynamics": ("hladder", "stotal", "gquad", "firstlaw", "statefn", "entropy"),
    "jee-chem-11-equilibrium": ("dgk", "kw", "qsp", "hydrolysis", "weakacid", "conjugate"),
    "jee-chem-11-structure-of-atom": ("blackbody", "photocell", "radial", "quantum"),
    "jee-chem-11-classification-of-elements-and-periodicity-in-properties": ("ptrend", "isoelectronic", "oxides", "mendeleev", "ptable"),
}
TEMPLATE_FIRST = {"jee-chem-11-redox-reactions", "jee-chem-11-organic-chemistry-some-basic-principles-and-techniques",
                  "jee-chem-11-hydrocarbons", "jee-chem-12-solutions", "jee-chem-12-electrochemistry", "jee-chem-11-structure-of-atom", "jee-chem-11-classification-of-elements-and-periodicity-in-properties",
                  "jee-chem-11-chemical-bonding-and-molecular-structure", "jee-chem-11-thermodynamics", "jee-chem-11-equilibrium",
                  "jee-phy-12-electromagnetic-induction", "jee-phy-12-alternating-current", "jee-phy-12-electromagnetic-waves",
                  "jee-phy-12-ray-optics-and-optical-instruments", "jee-phy-12-wave-optics", "jee-phy-12-dual-nature-of-radiation-and-matter",
                  "jee-phy-12-atoms", "jee-phy-12-nuclei", "jee-phy-12-semiconductor-electronics-materials-devices-and-simple-circuits",
                  "jee-phy-12-experimental-skills"}
MUST_CAP = lambda ch: 0.25 if ch in NON_VISUAL else 0.15  # root: enforced text-figure share
KINEMATIC = {"jee-phy-11-motion-in-a-straight-line", "jee-phy-11-motion-in-a-plane"}
NON_VISUAL = {"jee-phy-12-electromagnetic-waves", "jee-phy-12-dual-nature-of-radiation-and-matter", "jee-phy-12-atoms", "jee-phy-12-nuclei", "jee-phy-11-units-and-measurement", "jee-phy-12-experimental-skills", "jee-chem-11-some-basic-concepts-of-chemistry"}
PLANS = "/app/memory/product/phase62/plans.json"
HINT = ("Ideas a JEE / NEET student needs that sit in a section (standard problem methods, graph reading, limiting and special "
        "cases, common exam set-ups, unit and sign conventions) belong to their section.")


BUCKET = ["physics"]  # the subject bucket of the chapter being run (set by run_chapter)
GOLD_PILOT = {"jee-chem-11-some-basic-concepts-of-chemistry": "wc-chem11-sbc-"}


ABBR_OVERRIDE = {  # Phase 71 (idfix71): initials collided - ecosystem/evolution -> "e", sets/statistics -> "s"; the later chapter keeps it
    "neet-bio-12-ecosystem": "eco", "jee-math-11-sets": "set"}


def abbr(ch: str) -> str:
    return ABBR_OVERRIDE.get(ch) or "".join(w[0] for w in ch.split("-")[3:])  # jee-phy-11-laws-of-motion -> lom


def prefix_clash(prefix: str, ch: str) -> list:
    """Chapters other than ch that already own cards under this id prefix (must be empty before any import)."""
    return sorted(set(db()["witcards"].distinct("chapter_id", {"id": {"$regex": f"^{re.escape(prefix)}-v3-"}})) - {ch})


STOP = {"and", "the", "for", "its", "with", "from", "into", "their", "of"}


def _words(t: str) -> set:
    t = re.sub(r"[’'`]s\b", "", t.lower())  # "Ohm’s Law" -> {ohm, law}
    return {w for w in re.findall(r"[a-z]{3,}", t)} - STOP


def locked_json(path: str, fn, default=dict):
    """Root (concurrency): read-modify-write of a shared JSON file under an exclusive lock, so two chapter processes running at
    once never lose each other's guard / report entries. fn mutates the loaded object; its return value is passed back."""
    import fcntl
    with open(path + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        obj = json.load(open(path)) if os.path.exists(path) else default()
        out = fn(obj)
        tmp = path + ".tmp"
        json.dump(obj, open(tmp, "w"), indent=1, ensure_ascii=False, default=str)
        os.replace(tmp, path)
        return out


def section_map(secs: dict[str, str], subs: dict[str, str]) -> tuple[dict, dict]:
    """Each subtopic -> its NCERT section: an order-preserving alignment (subtopics follow the book's order) that maximises the
    heading-word overlap; one section per subtopic when there are enough sections. An NCERT section no subtopic owns (e.g. the
    introduction) joins the subtopic of the nearest section after it. Returns ({sub: section}, {section: merged text})."""
    secs = dict(secs)
    nums = sorted(int(re.findall(r"\d+", k)[1]) for k in secs if len(re.findall(r"\d+", k)) > 1)
    chap = next(iter(secs)).split(".")[0]
    for m in range(nums[0], nums[-1]):  # a heading the PDF parse missed: a virtual section holding the previous section's text
        if f"{chap}.{m}" not in secs:
            prev = max(n for n in nums if n < m)
            secs[f"{chap}.{m}"] = "\n" + secs[f"{chap}.{prev}"]
    heads = {k: v.split("\n", 1)[0] + " " + v.split("\n", 2)[1] if v.count("\n") >= 1 else v for k, v in secs.items()}
    order = sorted(secs, key=lambda k: [int(x) for x in re.findall(r"\d+", k)])
    sl = list(subs)
    strict = len(order) >= len(sl)
    score = [[len(_words(subs[x]) & _words(heads[k])) for k in order] for x in sl]
    NEG = -10 ** 9
    f = [[NEG] * (len(order) + 1) for _ in range(len(sl) + 1)]  # f[i][j]: best for the first i subs, sub i-1 at section j-1
    back = {}
    for j in range(len(order) + 1):
        f[0][j] = 0
    for i in range(1, len(sl) + 1):
        for j in range(1, len(order) + 1):
            prev = [(f[i - 1][q], q) for q in (range(0, j) if strict else range(0, j + 1)) if f[i - 1][q] > NEG and (i == 1 or q >= 1)]
            if i == 1:
                prev = [(0, 0)]
            if not prev:
                continue
            best, q = max(prev)
            f[i][j] = best + score[i - 1][j - 1]
            back[(i, j)] = q
    j = max(range(1, len(order) + 1), key=lambda j: (f[len(sl)][j], j))
    sec_of = {}
    for i in range(len(sl), 0, -1):
        sec_of[sl[i - 1]] = order[j - 1]
        j = back[(i, j)]
    owned = set(sec_of.values())
    merged = {k: secs[k] for k in owned}
    for k in order:
        if k in owned:
            continue
        after = [o for o in order[order.index(k):] if o in owned] or [o for o in reversed(order) if o in owned]
        merged[after[0]] = secs[k] + "\n\n" + merged[after[0]]
    return sec_of, merged


def run_chapter(ch: str, chapters_left: int, per_card: float, cap: float | None = None, only_prep: bool = False) -> dict:
    from ..importer import chapter_index
    idx = chapter_index()
    meta = idx[ch]
    cls = "11" if "-11-" in ch else "12"
    subj = _subject(ch)  # root: the engine serves Chemistry, Maths and Biology with the same gates
    BUCKET[0] = subj
    from . import famfit
    famfit.SUBJECT[0] = subj
    from .subject import set_subject
    set_subject(subj)
    G.CH = ch
    G.SRC = f"{meta['ncert']['book']}, Chapter {meta['ncert']['chapter']} {meta['name']}"
    G.BOOK = f"NCERT {'Mathematics' if subj == 'maths' else subj.title()} {'XI' if cls == '11' else 'XII'}"
    if meta["ncert"].get("lab"):  # root (iteration 99): lab-manual source mode; the import relabels each card 'NCERT <subject> Lab Manual, Exp <n>'
        G.SRC = G.BOOK = meta["ncert"]["book"]
    if meta["ncert"].get("edition") == "pre-2023":  # root (17 Dec): p-block is grounded in the pre-2023 NCERT; every Source line says so
        G.BOOK = f"NCERT (pre-2023 edition) {subj.title()}"
    G.EXAMS = (["NEET"] + (["JEE"] if "jee-" + ch[5:] in idx else [])) if ch.startswith("neet-") else (["JEE"] + (["NEET"] if "neet-" + ch[4:] in idx else []))
    if idx[ch].get("exam") not in G.EXAMS:  # root (18 Dec): an exam-tag mismatch fails here, before any drafting, not at import
        raise AssertionError(f"exam-tag mismatch for {ch}: chapter exam {idx[ch].get('exam')} not in {G.EXAMS}")
    G.PRE = f"p62-{abbr(ch)}"
    G.OUT = f"/app/memory/product/phase62/{ch}.json"
    G.MAP = f"{G.OUT}.map.json"  # never another chapter's id map
    if ch in GOLD_PILOT:  # a gold chapter with pilot cards: its 10 original ids (and their stars) go to the closest new cards
        G.ID_PREFIX, G.P = None, GOLD_PILOT[ch]
    else:
        G.ID_PREFIX = f"wc-{ {'chemistry': 'chem', 'maths': 'math', 'biology': 'bio'}.get(subj, 'phy')}{cls}-{abbr(ch)}"
        clash = prefix_clash(G.ID_PREFIX, ch)
        mine = db()["witcards"].count_documents({"chapter_id": ch, "id": {"$regex": f"^{re.escape(G.ID_PREFIX)}-v3-"}})
        if clash and not mine:  # a chapter STARTING on another chapter's prefix (numbering from 001 would hit its ids)  # Phase 71: never draft into another chapter's ids (the Ecosystem/Evolution, Sets/Statistics overwrite)
            raise AssertionError(f"id prefix {G.ID_PREFIX} already used by {clash}: add {ch} to rollout.ABBR_OVERRIDE")
    G.PLAN_HINT = HINT
    run = Run(ch + "-v3", cap=0, bucket=BUCKET[0])
    run.tag = f"{G.PRE}-grounding"
    secs = ncert_sections(run, ch)
    assert secs, f"no NCERT text for {ch}"
    subs = {t["id"].rsplit("-", 1)[1]: t["name"] for t in meta["subtopics"]}
    order = sorted(secs, key=lambda k: [int(x) for x in re.findall(r"\d+", k)])
    for k in order:  # a heading the PDF garbled: named from the subtopic in the same position
        if not secs[k].split("\n", 1)[0].strip():
            named = [subs[s] for s in subs if s == f"s{order.index(k):02d}" or s == f"s{order.index(k) + 1:02d}"]
            secs[k] = (named[-1] if named else "Section") + "\n" + secs[k].lstrip("\n")
    sec_of, merged = section_map(secs, subs)
    for k in order[1:]:  # root (iteration 89, 6.4 had 0 cards): a section no subtopic owns is planned on its own, never folded away
        if k not in set(sec_of.values()) and not re.match(r"(summary|points to ponder|exercises)", secs[k].strip(), re.I):
            sid = "n" + k.replace(".", "_")
            subs[sid] = secs[k].split("\n", 1)[0].strip()[:70] or "Section"
            real = [x for x in sec_of if not x.startswith("n")]
            near = min(real, key=lambda x: abs(int(sec_of[x].split(".")[1]) - int(k.split(".")[1])))  # the cards join a real subtopic
            sec_of[sid] = k
            G.NAMES_EXTRA = {**G.NAMES_EXTRA, sid: subs[sid]}
            G.SUBTOPIC_OF = {**G.SUBTOPIC_OF, sid: near}
            for o in list(merged):
                if merged[o].startswith(secs[k] + "\n\n"):
                    merged[o] = merged[o][len(secs[k]) + 2:]
            merged[k] = secs[k]
    import os
    plans = json.load(open(PLANS)) if os.path.exists(PLANS) else {}
    # the card count is fixed the first time a chapter is planned: a re-run reuses it (and every cached answer)
    n = plans.get(ch) or GV.cards_for(BUCKET[0], len(secs), chapters_left, per_card, supported=120, chapter=ch)
    json.dump({**plans, ch: n}, open(PLANS, "w"), indent=1)
    G.SEC = sec_of
    G.ALLOC = GV.alloc({s: merged[sec_of[s]] for s in subs}, int(n * 1.15 + 0.999))  # +15 % ideas: failing cards are dropped
    G.NO_FIX = True
    from . import text2 as T
    T.DRAFT_EXTRA = {"extra_body": {"thinking_config": {"thinking_level": "minimal"}}}  # draft bake-off winner (phase62/draft_bakeoff.json)
    from . import verify as V
    V.NARROW = True
    G.ncert_sections = lambda _run, _ch: {**secs, **merged}  # the drafter reads each subtopic's merged NCERT text
    # the tag is the section's own number + its subtopic name (never the heading of an introduction merged into it)
    G.ncert_tags = lambda _s, book: {sec_of[x]: f"{book}, {sec_of[x]} {subs[x]}" for x in subs}
    figs = FIGS.get(ch, DEFAULT_FIGS.get(_subject(ch), ("graph", "vectors", "mechanics")))
    G.FIG_FAMILIES, G.TEXT_CAP = figs, (0.25 if ch in NON_VISUAL else 0.05)
    if _tf(ch):  # root: template-first cards; planning target 5 % / 10 % text figures (must: 15 % / 25 %)
        G.TEMPLATE_FIRST, G.TEXT_CAP = True, (0.10 if ch in NON_VISUAL else 0.05)
        G.FIGPLAN.clear()
    G.DEPTH = T.DEPTH + (f"\n- figures in this chapter: draw the real thing with {', '.join(figs)}; a text family (flow / compare / tree / "
                         f"venn / cycle / timeline) only when no picture exists (at most {int(G.TEXT_CAP * 100)} % of cards).")
    T.CHECK_NO_THINK = True  # root (d)
    from . import figgate
    figgate.STRICT_CURVES = True  # kinematics graphs plot the card's own equation and numbers
    G.RESPEC_EXTRA = {"extra_body": {"thinking_config": {"thinking_level": "low"}}}  # re-spec: 5-10k thinking tokens at the default
    T.CHAPTER_LINE = (f"Chapter: {meta['name']}, NCERT Class {cls} Physics, Chapter {meta['ncert']['chapter']} (sections "
                      + ", ".join(f"{k} {subs[x]}" for x in subs for k in [sec_of[x]]) + ").")
    if meta["ncert"].get("lab"):  # root (iteration 99): lab-manual mode - the experiments, never a textbook chapter
        T.CHAPTER_LINE = (f"Unit: {meta['name']} (JEE Main practical unit), grounded in the {meta['ncert']['book']} - one experiment per "
                          "section: " + ", ".join(f"{k} {subs[x]}" for x in subs for k in [sec_of[x]]) + ". Cards teach the experiment's "
                          "aim, apparatus, principle / formula, procedure points, observations, precautions and sources of error, "
                          "exactly as the Lab Manual states them.")
    if only_prep:
        return {"n": n, "secs": {**secs, **merged}, "subs": subs, "sec_of": sec_of}
    est = n * per_card
    gp = "/app/memory/product/phase62/guard.json"  # the guard base is fixed at the FIRST plan, so a resumed run cannot re-arm it
    before = locked_json(gp, lambda g: g.setdefault(ch, {"before": Run(ch + "-v3", cap=0, bucket=BUCKET[0]).spent(), "estimate": est}))["before"]
    cap = cap or before + 1.3 * est  # WASTE GUARD (root): over 1.3x the pre-run estimate -> the chapter pauses (nothing imported)
    G.main(False, lean=True, bucket=BUCKET[0], cap=cap)
    out = json.load(open(G.OUT))
    live = len(out.get("cards") or [])
    usd = GV.measured_per_card(ch + "-v3", live) * live
    return {"chapter": ch, "estimate": round(est, 3), "cap": round(cap, 3), "planned": n, "alloc": G.ALLOC, "sections": sec_of, "live": live, "usd": round(usd, 4),
            "per_card": round(usd / max(1, live), 5), "dropped": len(out.get("dropped") or []), "verify": {k: v for k, v in (out.get("verify") or {}).items() if k != "items"},
            "quality": out.get("quality"), "dupes": out.get("dupes"), "concept": out.get("concept_figures"), "unresolved": len(out.get("figure_unresolved") or []),
            "imported": (out.get("import") or {}).get("imported"), "failures": (out.get("import") or {}).get("failures"),
            "first_pass": out.get("first_pass"), "photos": len(out.get("photos") or []), "text_share": text_share(ch), "must_cap": MUST_CAP(ch)}


def text_share(ch: str) -> float:
    from .core import db
    live = list(db()["witcards"].find({"chapter_id": ch, "hidden": {"$ne": True}}, {"figure.family": 1}))
    return round(sum(1 for d in live if (d.get("figure") or {}).get("family") in G.TEXT_FAMILIES) / max(1, len(live)), 3)


def retag(ch: str) -> dict:
    """Re-sets the NCERT tag of a chapter's live cards from the section number (fixes "2.2 Introduction")."""
    from .core import db
    p = run_chapter(ch, 1, 0.01, only_prep=True)
    tags = G.ncert_tags(None, G.BOOK)
    W, n = db()["witcards"], 0
    for d in W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"id": 1, "ncert": 1}):
        m = re.search(r", (\d+\.\d+) (.*)$", d.get("ncert") or "")
        if not m:
            continue
        by_name = [x for x in p["subs"] if p["subs"][x] == m.group(2)]  # a tag written from the subtopic name keeps its subtopic
        new = f"{G.BOOK}, {p['sec_of'][by_name[0]]} {m.group(2)}" if by_name else tags.get(m.group(1))
        if new and new != d["ncert"]:
            W.update_one({"id": d["id"]}, {"$set": {"ncert": new}})
            n += 1
    return {"retagged": n, "tags": tags}


def gate_trial(ch: str, subs: list[str]) -> dict:
    """First-pass gate rate, old vs new draft prompt, on the chapter's own plan briefs (no verify, nothing imported). The old
    prompt's drafts come from the cache ($0); a card passes if it would be kept (figure-only failures are re-specified later)."""
    from collections import Counter

    from . import verify as V
    from .text2 import DEPTH, DEPTH_P61 as old
    p = run_chapter(ch, 1, 0.01, only_prep=True)
    assert old != DEPTH
    run = Run(ch + "-gatetrial", cap=0.20, bucket=BUCKET[0])
    r1 = json.load(open("/app/memory/product/phase61/bakeoff/bakeoff.json"))
    ex = [r1["models"]["sonnet"]["cards"][i]["card"] for i in (1, 7, 9)]
    ideas = G.plan(run, p["secs"], p["subs"])
    out = {}
    from . import text2 as T
    line = T.CHAPTER_LINE
    for name, depth in (("before", old), ("after", DEPTH)):
        T.NUMBER = name == "after"  # before = the exact Phase 61 prompt (cached): Laws-of-Motion header, no numbering
        T.CHAPTER_LINE = line if name == "after" else T.draft.__defaults__ and "Chapter: Laws of Motion, NCERT Class 11 Physics, Chapter 4 (sections 4.1 Introduction ... 4.11 Solving problems in mechanics)."
        n = ok = 0
        why = Counter()
        for sub in subs:
            lst, notes = ideas[sub], p["secs"].get(G.SEC[sub], "")
            half = (len(lst) + 1) // 2
            for b, part in enumerate([lst] if len(lst) <= 10 else [lst[:half], lst[half:]]):
                run.tag = f"{G.PRE}-draft-{sub}-{b}" + ("" if name == "before" else "-p3")
                got = G.draft(run, "gemini", [(G.SEC[sub], i) for i in part], G.SRC, f"[{G.SEC[sub]}] {notes}", depth, ex, 24000)
                fe = G.formula_errors(got)
                n += len(part)
                for i, c in enumerate(got):
                    pr = G.rules(c, notes) + ([fe[i]] if i in fe else [])
                    if pr and all(x in ("formula is not an equation", "formula contains words") for x in pr if V.failing_fields([x]) != {"figure"}):
                        pr = [x for x in pr if x not in ("formula is not an equation", "formula contains words")]
                    if not pr or V.failing_fields(pr) == {"figure"}:
                        ok += 1
                    else:
                        why.update(re.sub(r"\d+", "N", x)[:40] for x in pr if V.failing_fields([x]) != {"figure"})
        print(name, "spent", round(run.spent(), 4), "cached", run.cached_ai, flush=True)
        out[name] = {"briefs": n, "pass": ok, "rate": round(ok / max(1, n), 3), "top_fail": why.most_common(4)}
    out["spent"] = round(run.spent(), 4)
    return out


def topup(ch: str, extra: dict, per_card: float, bucket: str | None = None) -> dict:
    """Root (c) / (e): new cards for a live chapter. extra = {key: {"n": cards, "section": "2.1", "name": .., "tag": .., "sub": real
    subtopic, "notes": text or None (= that NCERT section's own text)}}. Plans only ideas the live cards do not teach; the full
    pipeline (gates, verify, arbitration, spot check, duplicates vs the live chapter, figures) runs; nothing live is touched."""
    from .core import db
    p = run_chapter(ch, 1, per_card, only_prep=True)
    if bucket:  # root (iteration 98): Biology depth spends from 'biology-depth' only
        BUCKET[0] = bucket
    secs_all = p["secs"]
    G.ALLOC = {k: int(v["n"] * (1.0 if G.PLAN_FACTS else 1.15) + 0.999) for k, v in extra.items()}  # +15 % ideas (fact briefs: exact)
    G.SEC = {**G.SEC, **{k: v["section"] for k, v in extra.items()}}
    G.PLAN_GATE_CH = ch  # root (iteration 96): planning-stage dedup against every live card of the chapter
    G.NAMES_EXTRA = {k: v["name"] for k, v in extra.items()}
    G.SUBTOPIC_OF = {k: v["sub"] for k, v in extra.items() if v.get("sub") and v["sub"] != k}
    raw = ncert_sections(Run(ch + "-v3", cap=0, bucket=BUCKET[0]), ch)
    notes = {v["section"]: v.get("notes") or raw.get(v["section"]) or secs_all.get(v["section"], "") for v in extra.values()}
    G.ncert_sections = lambda _run, _ch: {**secs_all, **notes}
    base_tags = G.ncert_tags(None, G.BOOK)
    G.ncert_tags = lambda _s, book: {**base_tags, **{v["section"]: v.get("tag") or f"{book}, {v['section']} {v['name']}" for v in extra.values()}}
    live = [d["title"] for d in db()["witcards"].find({"chapter_id": ch, "hidden": {"$ne": True}}, {"title": 1})]
    G.PLAN_HINT = HINT + (" These cards are already live in the chapter: plan only NEW ideas none of them teaches: "
                          + "; ".join(live)[:5000])
    G.OUT = f"/app/memory/product/phase62/{ch}.topup.json"
    G.APPEND = True
    run = Run(ch + "-v3", cap=0, bucket=BUCKET[0])
    n = sum(v["n"] for v in extra.values())
    est = n * per_card
    gp = "/app/memory/product/phase62/guard.json"  # the base is fixed at the first try, so a resume cannot re-arm the guard
    import hashlib as _h
    gkey = G.OUT + (("#" + _h.sha1(json.dumps(G.PLAN_FACTS, sort_keys=True).encode()).hexdigest()[:10]) if G.PLAN_FACTS else "")
    # ^ fact-driven depth: each batch's guard is its own (the first top-up's base must not cap every later batch of the chapter)
    base = locked_json(gp, lambda g: g.setdefault(gkey, {"before": run.spent(), "estimate": est}))["before"]
    # waste guard: spend may reach 1.3x the estimate; + one call's pre-check estimate (the guard checks a call before it is made)
    cap = base + 1.3 * est + 0.02
    try:
        G.main(False, lean=True, bucket=BUCKET[0], cap=cap)
    finally:
        G.PLAN_GATE_CH = None  # the planning dedup is for this top-up only, never a later chapter in the same process
    G.APPEND = False
    out = json.load(open(G.OUT))
    planned_drop = list(G.PLAN_DROPPED)
    G.PLAN_DROPPED.clear()
    got = len(out.get("cards") or [])
    spent = run.spent() - base
    return {"chapter": ch, "topup_planned": n, "estimate": round(est, 3), "guard": round(1.3 * est, 3), "over_guard": spent > 1.3 * est, "added": got,
            "spent": round(spent, 4), "dropped": len(out.get("dropped") or []), "plan_gate_dropped": len(planned_drop),
            "verify": {k: v for k, v in (out.get("verify") or {}).items() if k != "items"}, "quality": out.get("quality"),
            "dupes": out.get("dupes"), "text_cap": out.get("text_cap"), "failures": (out.get("import") or {}).get("failures")}


REFIG_ALL = False  # owner (iteration 104): the visual repass re-specifies EVERY text figure / card face, not only those above the cap


def refigure(ch: str, cap_usd: float, tag: str = "-refig", bucket: str | None = None) -> dict:
    """Root (e): the chapter's text-structured figures above its cap are re-specified with the chapter's own picture families
    (one re-spec call per 10 cards + the per-card vision judge); a figure is replaced only when it passes every gate and the judge."""
    from . import figures as F
    from . import kit
    from .core import FIG_PREFIX, db
    run_chapter(ch, 1, 0.01, only_prep=True)
    W = db()["witcards"]
    o = json.load(open(G.OUT))
    specs = o.get("specs") or {}
    live = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0}))
    # 18 Dec: what the card SHOWS decides (a web image that replaced a text box is never overwritten)
    txt = [d for d in live if (d.get("figure") or {}).get("family") in G.TEXT_FAMILIES or not d.get("figure")]
    import hashlib
    rkey = hashlib.sha1("|".join(sorted(G.FIG_FAMILIES)).encode()).hexdigest()[:10]  # lever 6: a card that failed with this family set is not re-paid
    txt = [d for d in txt if d.get("refig_tried") != rkey]
    from .famfit import allowed, SUBJECT
    if SUBJECT[0] == "maths":  # per-family matching: a card is re-specified only with the families whose cues it carries
        fit = {d["id"]: allowed(G.FIG_FAMILIES, " ".join(str(d.get(k) or "") for k in ("title", "gist", "core", "formula"))) for d in txt}
        txt = [d for d in txt if fit[d["id"]]]
    over = len(txt) if REFIG_ALL else len(txt) - int(G.TEXT_CAP * len(live))  # iteration 104 visual repass: every text figure
    run = Run(ch + tag, cap=cap_usd, bucket=bucket or BUCKET[0])  # its own spend name: the cap is this round's, not the chapter's history
    used = {FIG_PREFIX + d["figure"]["key"] for d in W.find({"hidden": {"$ne": True}, "figure.key": {"$exists": True}}, {"figure.key": 1})}
    want = ", ".join(G.FIG_FAMILIES)
    done, tried = [], 0
    todo = [(dict(d, figure=specs.get(d["id"])), f"this chapter needs a picture ({', '.join(fit[d['id']]) if SUBJECT[0] == 'maths' else want}) of the card's own set-up, not text boxes")
            for d in txt[:max(0, over)]]
    from .core import CapReached
    stopped = None
    try:
        _refig_rounds(run, todo, done, specs, used, W, F, kit)
    except CapReached as e:  # the waste guard: what was replaced so far is kept and reported
        stopped = str(e)
    todo = [t for t in todo if t[0]["id"] not in done]
    o["specs"] = specs
    o["refigure"] = {"replaced": done, "unresolved": {c["id"]: WHY.get(c["id"]) for c, _ in todo}, "stopped": stopped}
    json.dump(o, open(G.OUT, "w"), indent=1, ensure_ascii=False, default=str)
    if not stopped:  # a cap stop leaves cards unattempted: only a finished pass marks its failures
        W.update_many({"id": {"$in": [c["id"] for c, _ in todo]}}, {"$set": {"refig_tried": rkey}})
    now = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0, "figure.family": 1}))
    left = sum(1 for d in now if (d.get("figure") or {}).get("family") in G.TEXT_FAMILIES or not d.get("figure"))  # what the cards SHOW now
    return {"chapter": ch, "text_before": len(txt), "replaced": len(done), "text_after": left, "share_after": round(left / len(live), 3),
            "unresolved": len(todo), "spent": round(run.spent(), 4), "stopped": stopped}


WHY: dict = {}


def _refig_rounds(run, todo, done, specs, used, W, F, kit, extra: str = ""):
    for rnd in (1, 2):
        nxt = []
        for k in range(0, len(todo), 10):
            part = todo[k:k + 10]
            run.tag = f"{G.PRE}-refig-respec"
            got = G.respec(run, part, "\n" + G.PLUS + "\n" + G.TEMPLATES + ("\n" + extra if extra else ""), lean=True)
            for j, (c, why) in enumerate(part):
                sp = got[j] if j < len(got) and isinstance(got[j], dict) else None
                probs = ["no spec"] if not sp else (["text family again"] if sp.get("family") in G.TEXT_FAMILIES else kit.card_figure_problems(dict(c, figure=sp)))
                from .famfit import fits
                if sp and not probs and not fits(sp.get("family"), " ".join(str(c.get(k) or "") for k in ("title", "gist", "core", "formula"))):
                    probs = [f"{sp.get('family')} cannot draw this idea"]
                c.pop("_collide", None)
                stored = not probs and G._store_fig(c, sp, used, False)
                if not probs and not stored and not c.get("_collide"):  # the same picture as another card:
                    sp = dict(sp, note=G._short(c["title"], 46), seed=sum(map(ord, c["title"])) % 97)  # its own title line / own random layout
                    probs = kit.card_figure_problems(dict(c, figure=sp))
                    stored = not probs and G._store_fig(c, sp, used, False)
                if not stored:
                    WHY[c["id"]] = (probs or c.get("_collide") or ["duplicate figure"])[:2]
                    nxt.append((c, "; ".join(map(str, WHY[c["id"]]))))
                    continue
                run.tag = f"{G.PRE}-refig-vision"
                ok, why2 = F.judge_kit(run, c, f"http://localhost:8001/api/witcards/fig/{c['_fig']['key']}")
                if ok:
                    prev = W.find_one({"id": c["id"]}, {"figure": 1}) or {}
                    W.update_one({"id": c["id"]}, {"$set": {"figure": c["_fig"], "figure_prev": prev.get("figure")}})
                    specs[c["id"]] = sp
                    done.append(c["id"])
                else:
                    WHY[c["id"]] = ["judge: " + why2[:120]]
                    nxt.append((c, why2))
        todo[:] = nxt


NUM_RULE = ("Use ONLY the card's own numbers: every label, reading and point comes from the card's text; a graph curve is the "
            "card's own equation with its own numbers (a straight line when the card says so), and every point lies on its curve. "
            "Plain Unicode labels (v₀, ½, √, ², θ) - never LaTeX.")


def regate(ch: str, cap_usd: float, bucket: str = "reserve") -> dict:
    """Root (iteration 88): every live figure of a chapter re-checked - the code gates (numbers from the card, points on the curve,
    no LaTeX in labels, collisions) and the strict per-card judge (the card's specific claim) - and the chapter's text-figure cap.
    A failing figure is re-specified (two rounds, low thinking); one that still fails falls back to the card's own text figure."""
    from . import figures as F
    from . import kit
    from .core import FIG_PREFIX, CapReached, db
    run_chapter(ch, 1, 0.01, only_prep=True)
    W = db()["witcards"]
    o = json.load(open(G.OUT))
    specs = o.get("specs") or {}
    live = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0}))
    run = Run(ch + "-fix88", cap=cap_usd, bucket=bucket)
    used = {FIG_PREFIX + d["figure"]["key"] for d in W.find({"hidden": {"$ne": True}, "figure.key": {"$exists": True}}, {"figure.key": 1})}
    stats = {"gate_fail": 0, "judge_fail": 0, "text_over_cap": 0}
    todo, stopped, done = [], None, []
    try:
        for d in live:
            sp = specs.get(d["id"]) or {}
            p = kit.card_figure_problems(dict(d, figure=sp)) if sp else ["no spec"]
            if p:
                stats["gate_fail"] += 1
                todo.append((dict(d, figure=sp), "; ".join(map(str, p[:3]))))
                continue
            run.tag = f"{G.PRE}-fix88-judge"
            ok, why = F.judge_kit(run, d, f"http://localhost:8001/api/witcards/fig/{d['figure']['key']}")
            if not ok:
                stats["judge_fail"] += 1
                todo.append((dict(d, figure=sp), "judge: " + why))
        bad = {c["id"] for c, _ in todo}
        txt = [d for d in live if d["id"] not in bad and (specs.get(d["id"]) or {}).get("family") in G.TEXT_FAMILIES]
        over = len(txt) + sum(1 for c, _ in todo if (c.get("figure") or {}).get("family") in G.TEXT_FAMILIES) - int(G.TEXT_CAP * len(live))
        for d in txt[:max(0, over)]:
            stats["text_over_cap"] += 1
            todo.append((dict(d, figure=specs.get(d["id"])), f"this chapter needs a picture ({', '.join(G.FIG_FAMILIES)}) of the card's own set-up"))
        _refig_rounds(run, todo, done, specs, used, W, F, kit, extra=NUM_RULE)
    except CapReached as e:
        stopped = str(e)
    left = [(c, w) for c, w in todo if c["id"] not in set(done)]
    fallback = 0
    for c, w in left:  # a defective figure is worse than the card's own text figure
        if w.startswith("this chapter needs"):
            continue
        cf = G.concept_figure(c)
        c2 = dict(c)
        if not kit.card_figure_problems(dict(c, figure=cf)) and G._store_fig(c2, cf, used, False):
            W.update_one({"id": c["id"]}, {"$set": {"figure": c2["_fig"]}})
            specs[c["id"]] = cf
            fallback += 1
    o["specs"] = specs
    o["fix88"] = {**stats, "replaced": len(done), "fallback_text": fallback, "stopped": stopped,
                  "unresolved": {c["id"]: WHY.get(c["id"]) for c, _ in left}}
    json.dump(o, open(G.OUT, "w"), indent=1, ensure_ascii=False, default=str)
    n_txt = sum(1 for d in live if (specs.get(d["id"]) or {}).get("family") in G.TEXT_FAMILIES)
    return {"chapter": ch, "live": len(live), **stats, "replaced": len(done), "fallback_text": fallback,
            "text_share": round(n_txt / len(live), 3), "spent": round(run.spent(), 4), "stopped": stopped}


def main(chapters: list[str], per_card: float, cap: float | None = None):
    from ..importer import chapter_index
    from .core import db as _db
    subj = _subject(chapters[0])
    live = {d["_id"] for d in _db()["witcards"].aggregate([{"$group": {"_id": "$chapter_id"}}])}
    undone = [c for c in chapter_index() if c.startswith("jee-") and _subject(c) == subj and c not in live]  # root (17 Dec): this subject's chapters still to draft
    done = 0
    res = []
    for ch in chapters:
        left = max(1, len(undone) - done)
        r = run_chapter(ch, left, per_card, cap if ch == chapters[0] else None)
        res.append(r)
        done += 1
        per_card = max(per_card, r["per_card"]) if r["live"] else per_card  # the governor re-plans with what the chapter cost
        locked_json(REPORT, lambda prev: prev.append(r), default=list)
        print(json.dumps(r, ensure_ascii=False, default=str)[:600], flush=True)
        if not r["live"]:
            print("PAUSED:", ch, "did not import (cap or failure) - batch stopped for a report", flush=True)
            break
    return res


def regeom(ch: str, cap_usd: float, force: tuple = (), text_target: float = 0.05, out: str | None = None, tag: str = "-regeom") -> dict:
    """Root (iteration 89): every live figure that fails the geometry gate (or is named by the review), plus the text-structured
    figures above the plan cap, is re-specified from the card's own numbers; a figure replaces the live one only when it passes
    every code gate and the per-card vision judge."""
    from . import figures as F
    from . import kit
    from .core import FIG_PREFIX, CapReached, db
    run_chapter(ch, 1, 0.01, only_prep=True)
    G.OUT = out or G.OUT  # Laws of Motion keeps its Phase 61 gold file
    W = db()["witcards"]
    o = json.load(open(G.OUT))
    specs = o.get("specs") or {}
    live = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0}))
    geo = [(d, "; ".join(kit.card_figure_problems(dict(d, figure=specs[d["id"]]))[:3])) for d in live
           if specs.get(d["id"]) and specs[d["id"]].get("family") not in G.TEXT_FAMILIES and kit.card_figure_problems(dict(d, figure=specs[d["id"]]))]
    named = [(d, "review: the figure's geometry does not match the card's example") for d in live if any(d["id"].endswith(f) for f in force)
             and d["id"] not in {x["id"] for x, _ in geo}]
    txt = [d for d in live if (specs.get(d["id"]) or {}).get("family") in G.TEXT_FAMILIES]
    over = max(0, len(txt) - int(text_target * len(live)))
    want = ", ".join(G.FIG_FAMILIES)
    todo = [(dict(d, figure=specs.get(d["id"])), why) for d, why in geo + named]
    todo += [(dict(d, figure=specs.get(d["id"])), f"this chapter needs a picture ({want}) of the card's own set-up, not text boxes") for d in txt[:over]]
    run = Run(ch + tag, cap=cap_usd, bucket=BUCKET[0])  # its own spend name per round
    used = {FIG_PREFIX + d["figure"]["key"] for d in W.find({"hidden": {"$ne": True}, "figure.key": {"$exists": True}}, {"figure.key": 1})}
    done, stopped = [], None
    n_geo, n_named, n_txt = len(geo), len(named), min(over, len(txt))
    try:
        _refig_rounds(run, todo, done, specs, used, W, F, kit, extra=G_RULE)
    except CapReached as e:
        stopped = str(e)
    todo = [t for t in todo if t[0]["id"] not in done]
    o["specs"] = specs
    o["regeom"] = {"replaced": done, "unresolved": {c["id"]: WHY.get(c["id"]) for c, _ in todo}, "stopped": stopped}
    json.dump(o, open(G.OUT, "w"), indent=1, ensure_ascii=False, default=str)
    from .p62_family import rehash, sync_family
    sync_family(), rehash()  # the API shows the family; a changed card gets a new hash (else the app keeps its cached copy)
    left_geo = [d["id"] for d in live if specs.get(d["id"]) and kit.card_figure_problems(dict(d, figure=specs[d["id"]]))]
    left_txt = sum(1 for d in live if (specs.get(d["id"]) or {}).get("family") in G.TEXT_FAMILIES)
    return {"chapter": ch, "geometry_fail_before": n_geo, "named": n_named, "text_targeted": n_txt, "replaced": len(done),
            "geometry_fail_after": len(left_geo), "text_after": left_txt, "text_share": round(left_txt / len(live), 3),
            "spent": round(run.spent(), 4), "stopped": stopped}



def geom_fallback(ch: str, out: str | None = None) -> dict:
    """After the re-spec rounds: a live figure that still fails a code gate never stays live - it becomes the card's code-drawn
    concept figure ($0 AI; key quantities / steps), or, if even that fails, the card shows no figure. Reported per chapter."""
    from . import kit
    from .core import FIG_PREFIX, db
    run_chapter(ch, 1, 0.01, only_prep=True)
    G.OUT = out or G.OUT
    W = db()["witcards"]
    o = json.load(open(G.OUT))
    specs = o.get("specs") or {}
    used = {FIG_PREFIX + d["figure"]["key"] for d in W.find({"hidden": {"$ne": True}, "figure.key": {"$exists": True}}, {"figure.key": 1})}
    res = {"concept": [], "no_figure": []}
    for d in W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0}):
        sp = specs.get(d["id"])
        if not sp or not kit.card_figure_problems(dict(d, figure=sp)):
            continue
        c = dict(d)
        cf = G.concept_figure(c)
        if not kit.card_figure_problems(dict(d, figure=cf)) and G._store_fig(c, cf, used, False):
            W.update_one({"id": d["id"]}, {"$set": {"figure": dict(c["_fig"], family=cf.get("family"))}})
            specs[d["id"]] = cf
            res["concept"].append(d["id"])
        else:
            W.update_one({"id": d["id"]}, {"$unset": {"figure": ""}})
            specs.pop(d["id"], None)
            res["no_figure"].append(d["id"])
    o["specs"] = specs
    o["geom_fallback"] = res
    json.dump(o, open(G.OUT, "w"), indent=1, ensure_ascii=False, default=str)
    from .p62_family import rehash, sync_family
    sync_family(), rehash()
    return {"chapter": ch, **{k: len(v) for k, v in res.items()}, "ids": res}

G_RULE = ("GEOMETRY (code-checked, root iteration 89): use ONLY the numbers of the card's worked example - each vector's \"mag\" is "
          "its magnitude from the example and its \"deg\" one of the example's angles (or 0/90/180/270); a graph plots the "
          "example's own equation with its numbers; a body at rest in the card is drawn at rest; τ / α / ω / L use the torque / "
          "angmom / rollslip templates, never straight arrows; an ellipse card uses orbit / transfer; circular motion draws the circle.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("chapters", nargs="*", default=BATCH1)
    ap.add_argument("--per-card", type=float, default=0.0098)
    ap.add_argument("--cap", type=float, default=None, help="chapter cap for the first chapter (a resume)")
    ap.add_argument("--gate-trial", nargs="*", default=None, help="sub ids: old vs new draft prompt gate rate on the first chapter")
    ap.add_argument("--retag", action="store_true")
    a = ap.parse_args()
    if a.gate_trial is not None:
        print(json.dumps(gate_trial(a.chapters[0], a.gate_trial), ensure_ascii=False))
        raise SystemExit
    if a.retag:
        print(json.dumps([retag(c) for c in a.chapters], ensure_ascii=False))
        raise SystemExit
    main(a.chapters, a.per_card, a.cap)


TWINS = {"jee-chem-12-biomolecules": "neet-bio-11-biomolecules", "neet-bio-11-biomolecules": "jee-chem-12-biomolecules"}

def preflight(ch: str) -> dict:
    """Root (template-first pre-flight): before drafting, plan the chapter's ideas with their figures (the same cached plan call the
    drafter reuses, $0 later) and measure template coverage = ideas whose assigned Kit template draws their own set-up. The rollout
    starts only at >= 80 %; the photo / concept ideas are listed so the missing templates can be built first."""
    from collections import Counter

    from ..importer import chapter_index
    run_chapter(ch, 1, 0.0105, only_prep=True)
    extra = 0.6 if BUCKET[0].startswith("biology") else 0.2  # root (18 Dec): Biology leans on the web lane (scored candidates per idea)
    run = Run(ch + "-v3", cap=Run(ch + "-v3", cap=0, bucket=BUCKET[0]).spent() + extra, bucket=BUCKET[0])
    names = {t["id"].rsplit("-", 1)[1]: t["name"] for t in chapter_index()[ch]["subtopics"]} | G.NAMES_EXTRA
    if _tf(ch):  # the pre-flight plans exactly as the drafting run will (template-first)
        G.TEMPLATE_FIRST, G.TEXT_CAP = True, (0.10 if ch in NON_VISUAL else 0.05)
    G.FIGPLAN.clear()
    ideas = G.plan(run, G.ncert_sections(run, ch), names)
    flat = [i for v in ideas.values() for i in v]
    figs = [G.FIGPLAN.get(i, "concept") for i in flat]
    tmpl = [f for f in figs if f in kit_families()]
    out = {"chapter": ch, "ideas": len(flat), "template": len(tmpl), "coverage": round(len(tmpl) / max(1, len(flat)), 3),
           "by_template": Counter(tmpl).most_common(), "photo": sum(f.startswith("photo:") for f in figs), "concept": figs.count("concept"),
           "uncovered": [i for i, f in zip(flat, figs) if f not in kit_families()], "plan_usd": round(run.spent(), 4)}
    if G.TEMPLATE_FIRST:  # root (CTO): the capability pre-flight runs here too, its result reused by the drafting run
        from . import capflight
        # lever 1 (root, 18 Dec): never pay twice. An idea verified by an earlier preflight keeps its spec (if its family still fits);
        # an idea that already failed the second pass with this same family set is not re-tried
        import hashlib
        import json as _json
        import os as _os
        from . import kit
        from .famfit import fits as _fits
        from . import webimg
        prev = _json.load(open(G.OUT + ".capflight.json")) if _os.path.exists(G.OUT + ".capflight.json") else {}
        fams2 = tuple(dict.fromkeys(FIGS.get(ch, DEFAULT_FIGS.get(_subject(ch), ())) + SECOND.get(ch, ())))
        tw = TWINS.get(ch)
        twp = G.OUT.replace(ch, tw) + ".capflight.json" if tw else None
        if twp and _os.path.exists(twp):  # root (18 Dec): Biology XI and Chemistry XII Biomolecules share memo'd figure picks and kit verdicts
            twin = _json.load(open(twp))
            prev = {**prev, "specs": dict(prev.get("specs") or {}), "web": dict(prev.get("web") or {})}
            _ww = lambda t: {w for w in webimg.words(t) if len(w) > 3}  # noqa: E731
            tws = [(t, _ww(t)) for t in set(twin.get("specs") or {}) | {t for t, c in (twin.get("web") or {}).items() if c}]
            n_tw = 0
            for i in flat:
                if i in prev["specs"] or prev["web"].get(i):
                    continue
                iw = _ww(i)
                best = max(tws, key=lambda t: len(iw & t[1]) / max(1, len(iw | t[1])), default=None)
                if not best or len(iw & best[1]) / max(1, len(iw | best[1])) < 0.5:
                    continue
                sp = (twin.get("specs") or {}).get(best[0])
                if sp and sp.get("family") in fams2:
                    prev["specs"][i] = sp
                    n_tw += 1
                if (twin.get("web") or {}).get(best[0]):
                    prev["web"][i] = twin["web"][best[0]]
                    n_tw += 1
            out["twin_reused"] = n_tw
        memo = {i: sp for i, sp in (prev.get("specs") or {}).items() if i in flat and _fits(sp.get("family"), i) and not kit.validate(sp)}
        famkey = hashlib.sha1("|".join(sorted(fams2)).encode()).hexdigest()[:10]
        tried = {i for i, k in (prev.get("sp_tried") or {}).items() if k == famkey}
        if prev.get("famkey") != famkey:  # root (18 Dec): new families (e.g. Biology kit 3) re-try the ideas that settled for a text box
            _txf = {"flow", "compare", "tree", "cycle", "timeline", "steps", "table", "textbox"}
            memo = {i: sp for i, sp in memo.items() if sp.get("family") not in _txf}
        for i, sp in memo.items():
            G.FIGPLAN[i] = sp["family"]
        cres = capflight.capability(run, {k: [i for i in v if i not in memo] for k, v in ideas.items()}, G.FIGPLAN, G.doc_for)
        cres["specs"] = {**memo, **cres.get("specs", {})}
        cres.setdefault("report", {})["memo_reused"] = len(memo)
        cres["figplan"] = dict(G.FIGPLAN)
        pv = photo_preverify(run, flat, figs)
        for i, f in zip(flat, figs):  # an unverified planned photo becomes a template candidate for the re-assignment pass
            if str(f).startswith("photo:") and i not in pv:
                G.FIGPLAN[i] = "concept"
        sp_ideas = {k: [i for i in v if i not in tried] for k, v in ideas.items()}
        _held = {}
        _f2 = fams2
        if _subject(ch) == "biology":  # 18 Dec: a flow / tree spec is a text box - give those ideas a real kit family first
            _txs = {"flow", "compare", "tree", "cycle", "timeline", "steps", "table", "textbox"}
            _held = {i: sp for i, sp in cres["specs"].items() if sp.get("family") in _txs}
            for i in _held:
                cres["specs"].pop(i)
            _f2 = tuple(f for f in fams2 if f not in _txs)
        for _ in range(2):  # re-assign failures before drafting (the second round is told the first round's reasons)
            cres = capflight.second_pass(run, cres, sp_ideas, G.FIGPLAN, _f2, G.doc_for)
        for i, sp in _held.items():  # no kit drawing passed: the text box stays
            cres["specs"].setdefault(i, sp)
        cres["sp_tried"] = {**{i: k for i, k in (prev.get("sp_tried") or {}).items() if i not in cres["specs"]},
                            **{i: famkey for v in sp_ideas.values() for i in v if i not in cres["specs"]}}
        cres["report"]["memo_skipped_failed"] = len(tried)
        cres["famkey"] = famkey
        for i in pv:  # verified photos stay photos (unless a template now draws the idea)
            if i not in cres["specs"]:
                cres["figplan"][i] = G.FIGPLAN[i] = dict(zip(flat, figs))[i]
        from . import webimg  # owner (17 Dec): the web lane (free queries from the idea itself) for what no template draws
        _tx = {"flow", "compare", "tree", "cycle", "timeline", "steps", "table", "textbox"}
        done_web = {**(prev.get("web") or {}), **(cres.get("web") or {})}  # 18 Dec fix: the memo lives in the PREVIOUS capflight (capability() starts fresh)  # a re-run never re-pays: ideas already searched keep their result (found or "none")
        pv2 = {i: c for i, c in done_web.items() if c and (i not in cres["specs"] or cres["specs"][i].get("family") in _tx)}
        fresh = [i for i in flat if (i not in cres["specs"] or cres["specs"][i].get("family") in _tx) and i not in pv and i not in done_web]
        got = webimg.preverify(run, ch, [] if _os.environ.get("WC_KIT_ONLY") else fresh)  # root (18 Dec): a memo'd kit-only retry skips the web lane
        out["definitional_text"] = list(webimg.LAST_SKIPPED)  # root (18 Dec): straight to a text box, no web search; listed in the report
        pv2.update({i: c for i, c in got.items() if c})
        cres["web"] = {**done_web, **got}  # every idea actually searched: its candidate, or None
        for i, c in pv2.items():
            cres["figplan"][i] = G.FIGPLAN[i] = "web:" + c["page"]
            if i in cres["specs"] and cres["specs"][i].get("family") in _tx:  # a passing web image beats a text box; keep the box as fallback
                cres.setdefault("text_fallback", {})[i] = cres["specs"].pop(i)
        pv = set(pv) | set(pv2)
        capflight.save(G.OUT + ".capflight.json", cres)
        out["capability"] = cres["report"]
        _fl = set(flat)  # 18 Dec fix: only this chapter's ideas, and never an idea a kit already draws (no double count)
        out["photo_verified"] = len([i for i in pv if i in _fl and not (i in cres["specs"] and cres["specs"][i].get("family") not in _txt)])
        # memo'd + new verified specs (lever 1). 18 Dec: a text-diagram spec (flow, compare, tree, cycle, timeline) is a text box, not a
        # figure, so it never counts towards coverage
        _txt = {"flow", "compare", "tree", "cycle", "timeline", "steps", "table", "textbox"}
        cres["report"]["judged_ok"] = sum(1 for i in flat if i in cres["specs"] and cres["specs"][i].get("family") not in _txt)
        cres["report"]["text_specs_not_counted"] = sum(1 for i in flat if i in cres["specs"] and cres["specs"][i].get("family") in _txt)
        ok = cres["report"]["judged_ok"] + out["photo_verified"]
        out["coverage_verified"] = round(ok / max(1, len(flat)), 3)  # root: judged templates + pre-verified Commons photos
    locked_json("/app/memory/product/phase62/preflight.json", lambda d: d.update({ch: out}), default=dict)
    return out


def photo_pass(run, left: list) -> dict:
    """Root (17 Dec): the ideas no template draws get one batched text call naming a real thing a Wikimedia Commons photo or
    structure image would show for THAT idea (a compound, crystal, ore, apparatus, molecule model, organism) or null; each named
    thing then goes through the same pre-verification (licence, title pre-filter, vision judge on the idea). {idea: thing}."""
    if not left:
        return {}
    from .gold import _json
    lines = "\n".join(f"{n}) {i}" for n, i in enumerate(left[:80]))
    r = _json(run.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                     "For each revision-card idea below, name ONE real, photographable thing whose Wikimedia Commons photo or structure image "
                     "shows THIS idea itself (e.g. 'potassium permanganate crystals', 'haemoglobin structure', 'Mond process apparatus', "
                     "'cisplatin molecule'), 2-5 words, or null when no photo would show the idea (a rule, a definition, a naming step).\n"
                     "Ideas:\n" + lines + '\nReply {"photos": [{"n": 0, "thing": "..." | null}, ...]}', est=0.006, params={"max_tokens": 8000}))
    named = {}
    for x in (r or {}).get("photos") or []:
        if isinstance(x, dict) and isinstance(x.get("n"), int) and 0 <= x["n"] < len(left[:80]) and isinstance(x.get("thing"), str) and x["thing"].strip():
            named[left[x["n"]]] = x["thing"].strip()[:60]
    ok = photo_preverify(run, list(named), ["photo:" + named[i] for i in named])
    return {i: named[i] for i in ok}


def photo_preverify(run, flat: list, figs: list) -> set:
    """Root: a planned-photo idea counts toward pre-flight coverage only when a Commons candidate passes the licence filter, the
    title pre-filter (the file title names the thing) and the vision judge on that idea's own subject (top 2 candidates)."""
    import re as _re
    from . import figures as F
    n = set()
    for idea, f in zip(flat, figs):
        if not str(f).startswith("photo:"):
            continue
        thing = str(f)[6:]
        ks = [w for w in _re.sub(r"[^A-Za-z ]", " ", thing).lower().split() if len(w) >= 4]
        try:
            cands = [x for x in F.commons_multi(run, thing, idea) if any(k[:5] in x["title"].lower() for k in ks)][:2]
            for x in cands:
                run.tag = f"{run.chapter}-preflight-photo"
                if F.judge(run, idea, x["small"])[0]:
                    n.add(idea)
                    break
        except Exception as e:  # noqa: BLE001 -- the cap stops the pre-flight; Commons down = not verified
            if type(e).__name__ == "CapReached":
                raise
    return n


def kit_families():
    from . import kit
    return kit.FAMILIES
