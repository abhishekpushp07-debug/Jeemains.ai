"""Phase 139 v2 (REQ-13901..13907): the NEET Match tile check under the corrected NEET-plus policy (owner, 31 Dec).
Scope = the official NMC NEET-UG 2026 syllabus (data/match/nmc2026_neet_map.json, features/match/syllabus139.py). Every live anchor
and tile (and every set quarantined under the retired NCERT-only rules) gets one class:
  N <section>  stated in the rationalised NCERT;
  B <source>   beyond NCERT but correct, inside the chapter's NMC 2026 topics, from a standard source (pre-2023 NCERT, Exemplar,
               a NEET past paper, a standard textbook) -> the set is tagged Beyond NCERT with a source line;
  D <reason>   drop: wrong | out (of the syllabus) | obscure | example (worked-example data) | vague;
  U            unsure.
D and U are confirmed by hand ($0) before anything changes; nothing is deleted (tiles leave the pool, sets are quarantined).
Emergent key only, through neet134b.ask (direct, low-balance pause, per-call cap), bucket `neet-match-ncert-check` (cap $5).
This replaces ncert139.py (the retired NCERT-only check: calibrated, never applied).
    cd /app/backend && set -a && . ./.env && set +a && python3 -m features.match.tilecheck139 calibrate|sweep [model]
"""
import json
import re
import sys
from pathlib import Path

from features.match import neet134b as W

CHECK_BUCKET, CHECK_CAP = "neet-match-ncert-check", 5.0
MAP = json.loads(Path("/app/backend/data/match/nmc2026_neet_map.json").read_text())["chapters"]
HERE = Path("/app/memory/product/phase139/work")
PBLOCK = "neet-chem-12-p-block-elements"
OLD = {PBLOCK: "NCERT Chemistry XII pre-2023 edition, Unit 7 The p-Block Elements (not in the rationalised NCERT)",
       "neet-bio-11-the-living-world": "NCERT Biology XI; section 1.1 'What is Living?' is only in the pre-2023 edition"}
PBLOCK_RULE = """p-Block rule (owner, 31 Dec): IN = group trends, anomalous first-element behaviour, oxidation states, inert-pair effect, and the
standard compounds that show them: hydrides, halides, oxides, oxoacids (structures, acidity), interhalogens, xenon fluorides/oxides
(structures), allotropes, plus anything asked in NEET 2016-2025. OUT (D out) = industrial process steps and conditions (Ostwald, Haber,
Contact), lab preparation recipes, uses/trivia lists - unless a NEET 2016-2025 question asks them."""
PROMPT = """You check tiles of a NEET (UG) 2026 study game against the official NMC syllabus. Chapter: "{chapter}" ({book}).
NMC NEET-UG 2026 syllabus for this chapter ({units}): {topics}
{extra}
Each numbered item is "ANCHOR :: TILE" (a short, deliberately abbreviated fact about the anchor) or "ANCHOR" alone (a term).
Judge the meaning, not the wording. One class per item:
N <section> = the current rationalised NCERT chapter states it, or it follows directly from its text, a table or a figure.
B <source> = not in the rationalised NCERT, but correct, inside the syllabus topics above and taught in a standard NEET source:
  the pre-2023 NCERT edition, NCERT Exemplar, a real NEET past paper (give the year), or a standard textbook. Name the source
  in at most 6 words (e.g. "pre-2023 NCERT XI 1.1", "NEET 2019", "Exemplar"). No explanations anywhere.
D <reason> = drop. wrong: false, garbled or misleading. out: a topic outside the syllabus above. obscure: trivia no NEET source asks
  (family names of minor organisms, local or brand names, lab-safety tips, many-digit constants). example: the data or answer of one
  worked problem. vague: too loose to be a fact (it would fit almost any anchor).
U = unsure.
A correct, in-syllabus fact is N or B - never D only because NCERT does not print it.
Reply JSON only: {{"1": "N 4.2", "2": "B NEET 2019", "3": "D vague", "4": "U"}}
Items:
{items}"""


def book(ch: str) -> str:
    cls = "XII" if "-12-" in ch else "XI"
    subj = "Physics" if "-phy-" in ch else "Chemistry" if "-chem-" in ch else "Biology"
    return OLD.get(ch) or f"NCERT {subj} {cls}, rationalised 2023-24 edition"


def cls_of(v: str) -> tuple:
    v = (v or "").strip()
    c = v[:1].upper()
    return (c, v[1:].strip()) if c and c in "NBDU" else ("U", v)


def judge(ch: str, items: list, model: str, tag: str, size: int = 30, _retry: bool = True) -> dict:
    """items [(key, text)] of one chapter -> {key: (class, note)}; a missing answer counts as U. Items the reply skipped
    (blank "unsure") are asked once more on their own (iteration_151 watch)"""
    m, out, miss = MAP[ch], {}, []
    for i in range(0, len(items), size):
        part = items[i:i + size]
        txt = W.ask(model, PROMPT.format(chapter=m["title"], book=book(ch), units="; ".join(m["units"]), topics=m["topics"],
                                         extra=PBLOCK_RULE if ch == PBLOCK else "", items="\n".join(f"{k + 1}. {t}" for k, (_, t) in enumerate(part))),
                    3000 + 40 * len(part), tag)  # Sonnet 5.5 always thinks (up to ~2k tokens on a 13-item p-Block batch) (~300-600 tokens, measured; "disabled" is ignored)  # Sonnet/Haiku 5.5 spend reasoning tokens out of max_tokens first
        v = dict(re.findall(r'"(\d+)"\s*:\s*"([^"]*)"', txt or ""))  # pairs, so a cut-off reply loses only its tail
        for k, (key, _) in enumerate(part):
            out[key] = cls_of(str(v.get(str(k + 1), "U")))
            if str(k + 1) not in v:
                miss.append(part[k])
    if miss and _retry:
        out.update(judge(ch, miss, model, tag, size, _retry=False))
    return out


def _clean(t: str) -> str:
    return t.replace("\u00ad", "")


def items_of(s: dict, anchor: bool = False) -> list:
    """the tiles as "ANCHOR :: TILE" (a wrong anchor shows in its tiles); anchor=True adds the anchor alone (the import guard)"""
    a = _clean(s["anchor"]["text"])
    return ([(f"{s['set_id']}|A", a)] if anchor else []) + [(f"{s['set_id']}|{f['text']}", f"{a} :: {_clean(f['text'])}") for f in s["fact_pool"]]


def _use_bucket():
    W.BUCKET, W.CAP = CHECK_BUCKET, CHECK_CAP


# ---------------------------------------------------------------- calibration (REQ-13903)
# (set id suffix, tile text or "A", label). Labels by hand from the reviews (iteration_140/147/148, P136 manual review) and the NMC text.
SEEDS = [
    # drop: wrong / vague / obscure / out of syllabus, real tiles
    ("bio11-aofp-v3-015", "Cortex is between layers", "D"), ("bio11-bc-v3-062", "Algae are simplest plants", "D"),
    ("bio11-ctuol-v3-015", "Bacteria have two groups", "D"), ("bio11-pgad-pyq-001", "Source: the seed embryo", "D"),
    ("bio12-bpap-v3-058", "Buffer gives optimal pH", "D"), ("bio12-e-v3-042", "Speciation takes only days", "D"),
    ("bio12-e-v3-042", "Evolution rate ∝ 1/life span", "D"), ("bio12-hhad-v3-131", "Torn net: mosquitoes enter", "D"),
    ("bio12-hhad-v3-148", "Body functions are optimal", "D"), ("bio12-oap-v3-140", "Partner family: Agaonidae", "D"),
    ("bio12-rh-v3-073", "Teachers: formal science", "D"), ("chem11-cbams-v3-145", "Small size: repulsion is key", "D"),
    ("chem11-coeapip-v3-014", "Gives clearer s, d, p path", "D"), ("chem11-rr-v3-182", "Net charge need not be zero", "D"),
    ("chem11-rr-v3-182", "Wrong O count: recheck H₂O", "D"), ("chem11-sbc-v3-017", "Use only in fume hoods", "D"),
    ("chem11-sbc-v3-017", "Molar mass ≈ 119.37 g/mol", "D"), ("chem12-a-v3-065", "Gives p-nitroani\u00adline mainly", "D"),
    ("chem12-apae-v3-073", "Cleaved only by hot conc. HI", "D"), ("chem12-apae-v3-189", "Rising BAC causes nausea", "D"),
    ("chem12-akaca-v3-075", "Needs moisture to react", "D"), ("chem12-pbe-v3-032", "Pressure used: 9 bar", "D"),
    ("chem12-pbe-v3-039", "CO₂ atmosphere prevents fire", "D"),
    # beyond NCERT, in syllabus, standard source
    ("chem12-b-v3-125", "Chemical name: tocopherols", "B"), ("bio12-e-v3-109", "Law: Omne vivum ex vivo", "B"),
    ("bio11-ccai-pyq-001", "Forms serotonin first", "B"), ("bio11-tlw-v3-056", "Forms new cells, protoplasm", "B"),
    ("bio11-tlw-v3-060", "Hydra: miniature of adult", "B"), ("bio11-tlw-v3-063", "Living, yet cannot reproduce", "B"),
    ("bio11-tlw-v3-065", "Seasonal breeders: key cue", "B"), ("bio12-hr-pyq-001", "Arise from 2 fertilised eggs", "B"),
    ("chem12-pbe-v3-036", "C–C bond length = 154 pm", "B"), ("chem12-pbe-v3-003", "N to P adds a new level", "B"),
    ("chem12-pbe-v3-023", "Bridges: Cl→Al coordinate", "B"), ("chem12-pbe-v3-046", "Forms [PCl₄]⁺ and [PCl₆]⁻", "B"),
    ("bio12-bpap-v3-082", "Adds CH₃ to host DNA", "B"), ("bio11-ccai-v3-083", "Increases nitrogen retention", "B"),
    ("bio12-poiav-v3-067", "Never passes father → son", "B"), ("bio12-e-v3-108", "Carrier: meteorites, comets", "B"),
]
# synthetic drops: topics the NMC 2026 syllabus left out (checked: 0 hits in the unit texts) and worked-example data
SYNTH = [
    ("neet-chem-12-chemical-kinetics", "Freundlich isotherm :: x/m = k·p^(1/n)"), ("neet-chem-11-redox-reactions", "Froth flotation :: Concentrates sulphide ores"),
    ("neet-chem-12-solutions", "Schottky defect :: Equal cation, anion vacancies"), ("neet-bio-11-breathing-and-exchange-of-gases", "Pepsinogen :: Activated by HCl in stomach"),
    ("neet-phy-12-electromagnetic-waves", "Amplitude modulation :: Carrier amplitude follows signal"), ("neet-bio-12-microbes-in-human-welfare", "MOET :: Superovulated cows give embryos"),
    ("neet-bio-11-photosynthesis-in-higher-plants", "Guttation :: Droplets through hydathodes"), ("neet-phy-11-laws-of-motion", "2 kg block, 10 N push :: Acceleration = 5 m/s²"),
    ("neet-chem-11-some-basic-concepts-of-chemistry", "4.4 g of CO₂ :: Contains 0.1 mol"), ("neet-phy-11-work-energy-and-power", "1000 kg car at 20 m/s :: Kinetic energy = 2 × 10⁵ J"),
]


def calib_items() -> list:
    """-> [(chapter, key, text, label)]: the seeds, the synthetic drops and 40 NCERT controls (tiles of sets kept by the P136 review)"""
    d, out = W.db(), []
    for suf, t, lab in SEEDS:
        s = d[W.SETS].find_one({"set_id": {"$regex": f"^mf-neetw-wc-{re.escape(suf)}$"}}, {"_id": 0})
        f = next(x["text"] for x in s["fact_pool"] if _clean(x["text"]) == _clean(t))
        out.append((s["chapter_id"], f"{lab}|{s['set_id']}|{f}", f"{_clean(s['anchor']['text'])} :: {_clean(f)}", lab))
    for i, (ch, txt) in enumerate(SYNTH):
        out.append((ch, f"D|synth{i}|", txt, "D"))
    for sid, f in json.loads((HERE / "controls.json").read_text()):
        s = d[W.SETS].find_one({"set_id": sid}, {"_id": 0})
        out.append((s["chapter_id"], f"N|{sid}|{f}", f"{_clean(s['anchor']['text'])} :: {_clean(f)}", "N"))
    return out


def calibrate(model: str = W.SONNET) -> dict:
    _use_bucket()
    its, by, got = calib_items(), {}, {}
    for ch, key, txt, _ in its:
        by.setdefault(ch, []).append((key, txt))
    for ch, part in by.items():
        got.update(judge(ch, part, model, "check139-calibrate"))
    lab = {k: l for _, k, _, l in its}
    D = [k for k in lab if lab[k] == "D"]
    G = [k for k in lab if lab[k] != "D"]
    B = [k for k in lab if lab[k] == "B"]
    out = {"model": model, "drops": len(D), "drops_caught_D": sum(got[k][0] == "D" for k in D), "drops_caught_D_or_U": sum(got[k][0] in "DU" for k in D),
           "good": len(G), "good_dropped": sum(got[k][0] == "D" for k in G), "good_unsure": sum(got[k][0] == "U" for k in G),
           "beyond": len(B), "beyond_as_B": sum(got[k][0] == "B" for k in B), "usd_bucket": W.spent()}
    out.update(drop_pct=round(100 * out["drops_caught_D"] / len(D), 1), good_dropped_pct=round(100 * out["good_dropped"] / len(G), 1),
               beyond_pct=round(100 * out["beyond_as_B"] / len(B), 1))
    out["pass"] = out["drop_pct"] >= 90 and out["good_dropped_pct"] <= 15 and out["beyond_pct"] >= 80
    out["misses"] = {k: list(got[k]) for k in lab if (lab[k] == "D") != (got[k][0] == "D") or (lab[k] == "B" and got[k][0] != "B")}
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / f"calibration_v2_{model}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


# ---------------------------------------------------------------- the sweep (REQ-13901, REQ-13906 candidates)
RETIRED = re.compile(r"not (named )?in NCERT|not NCERT|NCERT-only|removed from rationalised NCERT|lab manual|not an NCERT|NCERT's wording|NCERT only")


def scope(d) -> list:
    """live NEET sets + sets quarantined under the retired NCERT-only rules (restore candidates)"""
    live = list(d[W.SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"_id": 0}))
    cand = [s for s in d[W.SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "quarantined", "set_id": {"$regex": "^mf-neetw-"}}, {"_id": 0})
            if RETIRED.search(str((s.get("quarantine") or {}).get("why") or "")) and len(s["fact_pool"]) >= 2]
    return live + cand


def sweep(model: str = W.SONNET) -> dict:
    _use_bucket()
    d, p = W.db(), HERE / "check139_sweep.json"
    res = json.loads(p.read_text()) if p.exists() else {}
    sets = scope(d)
    for ch in sorted({s["chapter_id"] for s in sets}):
        if ch in res:
            continue
        its = [it for s in sets if s["chapter_id"] == ch for it in items_of(s)]
        res[ch] = {k: list(v) for k, v in judge(ch, its, model, "check139-sweep", size=40).items()}
        p.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    from collections import Counter
    c = Counter(v[0] for r in res.values() for v in r.values())
    return {"chapters": len(res), "items": sum(len(r) for r in res.values()), "classes": dict(c), "sets": len(sets), "usd_bucket": W.spent()}


# ---------------------------------------------------------------- the import guard (REQ-13907)
def gate(sets: list, ch: str, model: str = W.HAIKU) -> tuple:
    """at import (the caller's bucket): keep N and B tiles only; an anchor that is not N/B, or fewer than 2 kept tiles -> bad.
    A kept set with any B tile is tagged beyond_ncert {source}. -> (good, bad)"""
    v = judge(ch, [it for s in sets for it in items_of(s, anchor=True)], model, "check139-gate")
    good, bad = [], []
    for s in sets:
        a = v.get(f"{s['set_id']}|A", ("U", ""))
        keep = [f for f in s["fact_pool"] if v.get(f"{s['set_id']}|{f['text']}", ("U", ""))[0] in "NB"]
        if a[0] not in "NB" or len(keep) < 2:
            s["_check_why"] = f"tile check: anchor {a[0]}, {len(keep)} N/B tiles"
            bad.append(s)
            continue
        s["fact_pool"] = keep
        srcs = [v[f"{s['set_id']}|{f['text']}"][1] for f in keep if v[f"{s['set_id']}|{f['text']}"][0] == "B"] + ([a[1]] if a[0] == "B" else [])
        if srcs:
            s["beyond_ncert"] = {"source": source_line(ch, srcs)}
        good.append(s)
    return good, bad


def source_line(ch: str, notes: list) -> str:
    """one short source line for a Beyond NCERT set: the checker's most named source, else the chapter's old-edition note"""
    from collections import Counter
    n = [x.strip(" .;") for x in notes if x and len(x.strip()) > 3]
    best = Counter(n).most_common(1)[0][0] if n else (OLD.get(ch) or "standard NEET source")
    return best[:90]



# ---------------------------------------------------------------- the hand pass and the apply step (REQ-13904..13906)
HAND = HERE / "hand139.json"  # {item key: "N" | "B <source>" | "D <reason>"} for every D / U item (the builder's decision, $0)


def final_class(key: str, res: dict, hand: dict) -> tuple:
    c = res.get(key, ["U", ""])
    if c[0] in "DU":
        h = hand.get(key)
        if h is None:
            raise KeyError(f"no hand decision for {key}")
        return cls_of(h)
    return tuple(c)


SPECIFIC = re.compile(r"pre-2023|old NCERT|earlier NCERT|NEET|Exemplar|AIPMT", re.I)


def _beyond_card(d, s: dict) -> bool:
    cards = list(d["witcards"].find({"id": {"$in": s.get("source_card_ids") or []}}, {"_id": 0, "ncert": 1}))
    return not cards or any(not str(c.get("ncert", "")).startswith("NCERT") for c in cards)


def plan(d=None) -> dict:
    """-> per set: keep tiles, dropped tiles, beyond source, action (keep | update | quarantine | restore | stay)"""
    from features.match import importer
    d = d or W.db()
    res = {k: v for r in json.loads((HERE / "check139_sweep.json").read_text()).values() for k, v in r.items()}
    hand = json.loads(HAND.read_text()) if HAND.exists() else {}
    veto = json.loads((HERE / "veto139.json").read_text()) if (HERE / "veto139.json").exists() else {}  # restores refused by hand
    out, claimed = {}, {}
    for x in d[W.SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"_id": 0, "chapter_id": 1, "set_id": 1, "anchor.text": 1}):
        claimed.setdefault(x["chapter_id"], {})[importer.lint.akey(x["anchor"]["text"])] = x["set_id"]
    for s in scope(d):
        cl = {f["text"]: final_class(f"{s['set_id']}|{f['text']}", res, hand) for f in s["fact_pool"]}
        keep = [f for f in s["fact_pool"] if cl[f["text"]][0] in "NB"]
        drop = [{"text": f["text"], "why": "p139 tile check: " + (cl[f["text"]][1] or "drop")} for f in s["fact_pool"] if cl[f["text"]][0] not in "NB"]
        src = [cl[f["text"]][1] for f in keep if cl[f["text"]][0] == "B"]
        live = s["status"] == "published"
        if live and not _beyond_card(d, s):
            # a live set from NCERT-sectioned cards that passed the P136 NCERT review is tagged only on specific evidence (an old
            # edition, a NEET paper, Exemplar); a bare "standard textbook" B there is extra detail, not Beyond-NCERT content
            src = [x for x in src if SPECIFIC.search(x)]
        rec = {"chapter_id": s["chapter_id"], "live": live, "keep": [f["text"] for f in keep], "drop": drop,
               "beyond": source_line(s["chapter_id"], src) if src else None}
        if live:
            rec["action"] = "quarantine" if len(keep) < 2 else "update" if drop or rec["beyond"] else "keep"
        elif len(keep) < 2 or s["set_id"] in veto:
            rec["action"], rec["gate"] = "stay", veto.get(s["set_id"])
        else:
            y = {k: v for k, v in s.items() if k not in ("quarantine",)}
            y.update(status="published", fact_pool=keep)
            why = importer.gate(y, "mf", d, dict(claimed.get(s["chapter_id"], {})))
            rec["action"], rec["gate"] = ("restore", None) if not why else ("stay", why)
            if not why:
                claimed.setdefault(s["chapter_id"], {})[importer.lint.akey(s["anchor"]["text"])] = s["set_id"]
        out[s["set_id"]] = rec
    return out


def apply(dry: bool = True) -> dict:
    """write the plan: tiles leave the pool (kept in the side log), sets quarantine or restore (never deleted), B sets get
    beyond_ncert {source}; then every touched chapter is refreshed (new immutable pack; old packs stay for replays)."""
    from collections import Counter
    d, p, now = W.db(), plan(), W.now()
    n = Counter(r["action"] for r in p.values())
    if dry:
        return {"actions": dict(n), "beyond_sets": sum(bool(r["beyond"]) and r["action"] in ("update", "keep", "restore") for r in p.values())}
    for sid, r in p.items():
        s = d[W.SETS].find_one({"set_id": sid}, {"_id": 0})
        st = {}
        if r["action"] in ("update", "restore"):
            st["fact_pool"] = [f for f in s["fact_pool"] if f["text"] in r["keep"]]
            if r["beyond"]:
                st["beyond_ncert"] = {"source": r["beyond"], "by": "p139 tile check", "at": now}
        if r["action"] == "restore":
            st.update(status="published", restored={"at": now, "release": "p139-neet-plus", "was": s.get("quarantine")})
        if r["action"] == "quarantine":
            st.update(status="quarantined", quarantine={"at": now, "release": "p139-neet-plus", "why": ["p139 tile check: under 2 good tiles"]})
        if r["drop"] and r["action"] != "stay":
            d[W.SIDE].insert_one({"set_id": sid, "chapter_id": r["chapter_id"], "release": "p139-neet-plus", "quarantined_facts": r["drop"], "at": now})
        if st:
            d[W.SETS].update_one({"set_id": sid}, {"$set": st, **({"$unset": {"quarantine": ""}} if r["action"] == "restore" else {})})
    for ch in sorted({r["chapter_id"] for r in p.values() if r["action"] != "stay"}):
        W.refresh_chapter(d, ch)
    (HERE / "applied139.json").write_text(json.dumps(p, indent=1, ensure_ascii=False))
    return {"actions": dict(n)}


def retry_empty(model: str = W.SONNET, size: int = 12) -> dict:
    """the sweep's empty answers (a reply cut off by the reasoning budget) asked again in smaller batches"""
    _use_bucket()
    d, p = W.db(), HERE / "check139_sweep.json"
    res = json.loads(p.read_text())
    sets = {s["set_id"]: s for s in scope(d)}
    for ch, r in res.items():
        miss = [k for k, v in r.items() if not v[1] and v[0] in ("U", "")]
        if not miss:
            continue
        txt = {k: t for s in sets.values() if s["chapter_id"] == ch for k, t in items_of(s)}
        got = judge(ch, [(k, txt[k]) for k in miss if k in txt], model, "check139-retry", size=size)
        r.update({k: list(v) for k, v in got.items()})
        p.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    from collections import Counter
    return {"classes": dict(Counter(v[0] for r in res.values() for v in r.values())), "usd_bucket": W.spent()}


if __name__ == "__main__":
    m = sys.argv[2] if len(sys.argv) > 2 else W.SONNET
    print(json.dumps({"calibrate": calibrate, "sweep": sweep, "retry": retry_empty, "dry": lambda _m: apply(True)}[sys.argv[1]](m), indent=1, ensure_ascii=False)[:4000])


def record() -> dict:
    """the release records integrity118 reads (phase134 + phase134b work/release.json): restored sets go back to "published",
    the tile check's quarantines to "quarantined" (in the record that published them)."""
    p = json.loads((HERE / "applied139.json").read_text())
    files = [Path("/app/memory/product/phase134/work/release.json"), Path("/app/memory/product/phase134b/work/release.json")]
    logs = [json.loads(f.read_text()) for f in files]
    n = {"restored": 0, "quarantined": 0}
    for sid, r in p.items():
        if r["action"] == "restore":
            for lg in logs:
                lg["quarantined"] = [x for x in lg["quarantined"] if x != sid]
            logs[1]["published"] = sorted(set(logs[1]["published"]) | {sid})
            n["restored"] += 1
        elif r["action"] == "quarantine":
            for lg in logs:
                if sid in lg["published"]:
                    lg["published"].remove(sid)
                    lg["quarantined"] = sorted(set(lg["quarantined"]) | {sid})
            n["quarantined"] += 1
    for f, lg in zip(files, logs):
        f.write_text(json.dumps(lg, indent=1))
    return n
