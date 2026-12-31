"""Phase 139 (REQ-13901..13904): the automatic NCERT tile check. For every NEET Match anchor and tile: "is this named fact stated
in the current rationalised NCERT (2023-24+) chapter? yes + section / no / unsure". One call per chapter batch (the chapter
name and its items; the system text is the same every call so it caches). Emergent key only, through neet134b.ask (direct,
low-balance pause, per-call cap). Bucket `neet-match-ncert-check` ($5 cap) for the sweep; at import, the writing round's bucket.
p-Block (neet-chem-12-p-block-elements) is judged against the pre-2023 edition (REQ-13905).
    cd /app/backend && set -a && . ./.env && set +a && python3 -m features.match.ncert139 calibrate|run [model]
"""
import json
import random
import re
import sys
from pathlib import Path

from features.match import neet134b as W

CHECK_BUCKET, CHECK_CAP = "neet-match-ncert-check", 5.0
OLD_EDITION = {"neet-chem-12-p-block-elements"}
HERE = Path("/app/memory/product/phase139/work")
PROMPT = """You are an NCERT examiner for NEET. Chapter: "{chapter}" ({book}).
Each numbered item is a terse game tile: "ANCHOR :: TILE" (the tile is a short fact about the anchor) or "ANCHOR" alone (an NCERT term?).
Tiles are paraphrased and abbreviated on purpose - judge the MEANING, not the wording.
"yes" = the textbook chapter states this fact, or it follows directly from a sentence, table or figure of the chapter.
"no" = the tile adds a NAMED extra the chapter does not have: a specific example (organism, crop, compound, disease), a chemical or
common name, a number, a person or law name, a mechanism or clinical/practical detail - even if the fact is true. Also "no" for a
garbled tile or one that is false.
"unsure" = you cannot tell.
Reply JSON only, the section for yes: {{"1": "yes 4.2", "2": "no", "3": "unsure", ...}}
Items:
{items}"""


def book(ch: str) -> str:
    cls = "XII" if "-12-" in ch else "XI"
    subj = "Physics" if "-phy-" in ch else "Chemistry" if "-chem-" in ch else "Biology"
    return f"NCERT {subj} {cls}, " + ("pre-2023 edition (the chapter was removed in 2023; judge against the old edition)" if ch in OLD_EDITION else "rationalised 2023-24 edition")


def items_of(s: dict) -> list:
    a = s["anchor"]["text"].replace("\u00ad", "")
    return [(f"{s['set_id']}|A", a)] + [(f"{s['set_id']}|{f['text']}", f"{a} :: {f['text'].replace(chr(173), '')}") for f in s["fact_pool"]]


def judge(ch: str, items: list, model: str, tag: str) -> dict:
    """items [(key, text)] of one chapter -> {key: "yes x.y" | "no" | "unsure"} (missing answers count as unsure)"""
    out = {}
    for i in range(0, len(items), 40):
        part = items[i:i + 40]
        name = (W.db()[W.CHAPTERS].find_one({"chapter_id": ch}, {"title": 1}) or {}).get("title", ch)
        txt = W.ask(model, PROMPT.format(chapter=name, book=book(ch), items="\n".join(f"{k + 1}. {t}" for k, (_, t) in enumerate(part))),
                    max(256, 14 * len(part)), tag)
        try:
            v = W._json(txt)
        except Exception:
            v = {}
        for k, (key, _) in enumerate(part):
            out[key] = str(v.get(str(k + 1), "unsure")).strip().lower()
    return out


def bad(verdict: str) -> bool:
    return not verdict.startswith("yes")


def _use_check_bucket():
    W.BUCKET, W.CAP = CHECK_BUCKET, CHECK_CAP


def calib_items() -> tuple:
    """positives: the reviewers' fails + Beyond-NCERT sets + every tile the main agent dropped; controls: tiles of kept sets"""
    d = W.db()
    log = json.loads(Path("/app/memory/product/phase136/review_applied.json").read_text())
    pos = {("mf-neetw-wc-bio12-srifp-v3-046", "A"), ("mf-neetw-wc-bio12-e-v3-109", "Law: Omne vivum ex vivo"),
           ("mf-neetw-wc-chem12-b-v3-125", "Chemical name: tocopherols")}
    pos |= {(x["set_id"], t) for x in log if x["action"] == "drop tiles" for t in x["tiles"]}
    beyond = ["mf-neetw-wc-bio11-baeog-pyq-001", "mf-neetw-wc-bio11-ccai-pyq-001", "mf-neetw-wc-bio11-epate-pyq-002", "mf-neetw-wc-bio11-rip-pyq-002", "mf-neetw-wc-bio12-mboi-pyq-004"]
    sets = {s["set_id"]: s for s in d[W.SETS].find({"set_id": {"$in": list({p[0] for p in pos} | set(beyond))}}, {"_id": 0})}
    for b in beyond:
        pos |= {(b, f["text"]) for f in sets[b]["fact_pool"][:2]}
    kept = [x["set_id"] for x in log if x["action"] == "keep"]
    rng = random.Random(139)
    ctrl_sets = list(d[W.SETS].find({"set_id": {"$in": kept}, "status": "published", "chapter_id": {"$nin": list(OLD_EDITION)}}, {"_id": 0}))
    rng.shuffle(ctrl_sets)
    ctrl = [(s["set_id"], s["fact_pool"][0]["text"]) for s in ctrl_sets[:len(pos)]]
    for s in ctrl_sets[:len(pos)]:
        sets[s["set_id"]] = s
    return sorted(pos), ctrl, sets


def _text(s: dict, t: str) -> str:
    a = s["anchor"]["text"].replace("\u00ad", "")
    return a if t == "A" else f"{a} :: {t.replace(chr(173), '')}"


def calibrate(model: str = W.HAIKU) -> dict:
    _use_check_bucket()
    pos, ctrl, sets = calib_items()
    by = {}
    for lab, group in (("pos", pos), ("ctrl", ctrl)):
        for sid, t in group:
            by.setdefault(sets[sid]["chapter_id"], []).append((f"{lab}|{sid}|{t}", _text(sets[sid], t)))
    got = {}
    for ch, its in by.items():
        got.update(judge(ch, its, model, "ncert-calibrate"))
    caught = sum(bad(v) for k, v in got.items() if k.startswith("pos|"))
    flagged = sum(bad(v) for k, v in got.items() if k.startswith("ctrl|"))
    out = {"model": model, "positives": len(pos), "caught": caught, "controls": len(ctrl), "controls_flagged": flagged,
           "caught_pct": round(100 * caught / len(pos), 1), "flagged_pct": round(100 * flagged / len(ctrl), 1), "usd": W.spent(),
           "missed": [k for k, v in got.items() if k.startswith("pos|") and not bad(v)], "false_flags": [k for k, v in got.items() if k.startswith("ctrl|") and bad(v)]}
    out["pass"] = out["caught_pct"] >= 90 and out["flagged_pct"] <= 20
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / f"calibration_{model}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def run(model: str = W.HAIKU) -> dict:
    """the sweep of every live NEET anchor and tile, resumable per chapter (work/ncert_check.json)"""
    _use_check_bucket()
    d, p = W.db(), HERE / "ncert_check.json"
    res = json.loads(p.read_text()) if p.exists() else {}
    for ch in sorted({s["chapter_id"] for s in d[W.SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"chapter_id": 1})}):
        if ch in res:
            continue
        sets = list(d[W.SETS].find({"chapter_id": ch, "status": "published"}, {"_id": 0}))
        res[ch] = judge(ch, [it for s in sets for it in items_of(s)], model, "ncert-check")
        p.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    flagged = {k: v for r in res.values() for k, v in r.items() if bad(v)}
    return {"chapters": len(res), "items": sum(len(r) for r in res.values()), "flagged": len(flagged), "usd": W.spent()}


def gate(sets: list, ch: str, model: str = W.HAIKU) -> tuple:
    """REQ-13904, at import (the caller's bucket): drop tiles judged not-NCERT; a set left with < 2 tiles or a not-NCERT anchor
    is returned as bad. -> (good, bad)"""
    v = judge(ch, [it for s in sets for it in items_of(s)], model, "ncert-gate")
    good, out = [], []
    for s in sets:
        keep = [f for f in s["fact_pool"] if not bad(v.get(f"{s['set_id']}|{f['text']}", "unsure"))]
        if bad(v.get(f"{s['set_id']}|A", "unsure")) or len(keep) < 2:
            s["_ncert_why"] = "not in rationalised NCERT (automatic check)"
            out.append(s)
        else:
            s["fact_pool"] = keep
            good.append(s)
    return good, out


if __name__ == "__main__":
    m = sys.argv[2] if len(sys.argv) > 2 else W.HAIKU
    print(json.dumps({"calibrate": calibrate, "run": run}[sys.argv[1]](m), indent=1, ensure_ascii=False)[:3000])
