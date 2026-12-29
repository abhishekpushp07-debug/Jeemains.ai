"""P124 root follow-up: the source Wit Cards that carry the same slips as the 10 hidden story slides, fixed against NCERT
(release `p124-cardslips`; every old value kept in the card's `text_history` and in the release log; revertible).

    python -m content_build.cardslips124 apply      |   python -m content_build.cardslips124 revert
NCERT references: XI Chemistry ch.1 (2Mg + O2 -> 2MgO) and ch.11 Table 11.1 (Group 13 ΔiH1: B 801, Al 577, Ga 579, In 558, Tl 589 kJ/mol);
XII Chemistry ch.9 (Werner: [Co(NH3)4Cl2]Cl, primary valence 3, secondary valence 6); XI Maths ch.6 (fundamental principle of counting,
m1 x m2 x ... x mk) and ch.10 (mid-point = ((x1+x2)/2, (y1+y2)/2)); XII Physics ch.5 (a freely suspended magnet points approximately
along the geographic north-south); XII Biology ch.6 ("The universe is very old - almost 20 billion years old")."""
import hashlib
import json
import sys
from datetime import datetime, timezone

from content_build.quality import LOGS, db, export

REL = "p124-cardslips"
# (card, field, old text, new text); a formula edit is re-typeset to SVG
EDITS = [
    ("wc-chem11-sbc-06", "formula", r"\mathrm{H_2O : H_2O_2}\;\Rightarrow\; 16\,\mathrm{g} : 32\,\mathrm{g\ O} = 1:2", r"2\,\mathrm{Mg(s)} + \mathrm{O_2(g)} \rightarrow 2\,\mathrm{MgO(s)}"),
    ("wc-chem12-pbe-v3-002", "formula", r"\Delta_iH_1 < \Delta_iH_2 < \Delta_iH_3", r"\Delta_iH_1:\ \mathrm{B} > \mathrm{Tl} > \mathrm{Ga} > \mathrm{Al} > \mathrm{In}"),
    ("wc-chem12-cc-v3-004", "formula", r"\text{Total Anions} = \text{Primary Valency}", r"[\mathrm{Co(NH_3)_4Cl_2}]\mathrm{Cl}:\ \text{primary } 3,\ \text{secondary } 6"),
    ("wc-math11-pac-v3-003", "core", "mₒ", "mₖ"),
    ("wc-math11-pac-v3-003", "gist", "mₒ", "mₖ"),
    ("wc-math11-sl-v3-004", "title", "Mid-point Formula: The Geometric Average", "Mid-point Formula: The Average of the Endpoints"),
    ("wc-phy12-mam-v3-003", "gist", "always aligns itself along the geographic North-South direction due to Earth's magnetic field",
     "aligns itself along Earth's magnetic field, approximately the geographic north-south direction"),
    ("wc-bio12-e-v3-001", "core", "estimated at almost 13.8 billion years old in this textbook's framing", "almost 20 billion years old as NCERT puts it (modern measurements give about 13.8 billion)"),
    ("wc-bio12-e-v3-001", "gist", "almost 13.8 billion years ago", "almost 20 billion years ago (NCERT)"),
    ("wc-bio12-e-v3-001", "shortcut", "Universe age: 13.8 bya", "Universe age: ~20 bya (NCERT)"),
]


# iteration_129: two figures drawn from the old text, rebuilt at $0 from the fixed text (kit renderer; the old figure kept)
FIGS = {
    "wc-chem11-sbc-06": lambda f: {**f["spec"], "chip": "2Mg + O₂ → 2MgO"},
    "wc-bio12-e-v3-001": lambda f: {**f["spec"], "points": [{"label": "Singularity", "x": 0, "y": 0}, {"label": "Today", "x": 20, "y": 4.5}],
                                    "x": {**f["spec"]["x"], "max": 20}},
}


def _hash(doc: dict) -> str:
    d = {k: v for k, v in doc.items() if k not in ("hash", "created_at", "_id")}
    return hashlib.sha256(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()[:16]


def apply() -> dict:
    from features.witcards.engine.tex77 import _svg
    d = db()
    W, at = d["witcards"], datetime.now(timezone.utc).isoformat()
    log = {"release": REL, "at": at, "edits": [], "missing": []}
    svgs = _svg({f"{i}": new for i, f, old, new in EDITS if f == "formula"})
    for i, f, old, new in EDITS:
        c = W.find_one({"id": i}, {"_id": 0})
        if not c or old not in str(c.get(f) or ""):
            log["missing"].append([i, f])
            continue
        before, after = c[f], c[f].replace(old, new)
        st = {f: after}
        e = {"id": i, "field": f, "before": before, "after": after}
        if f == "formula":
            s = svgs[i]
            assert not s.get("error"), (i, s)
            e.update(before_svg=c.get("formula_svg"), before_glyphs=c.get("glyphs"))
            st.update(formula_svg=s["svg"], glyphs=s["glyphs"])
        c.update(st)
        st["hash"] = _hash(c)
        W.update_one({"id": i}, {"$set": st, "$push": {"text_history": {"at": at, "field": f, "event": f"{REL}: NCERT fix", "old": before}}})
        log["edits"].append(e)
    from features.witcards.engine.fallbacks import store_spec
    log["figures"] = []
    for i, mk in FIGS.items():
        c = W.find_one({"id": i}, {"_id": 0})
        old = c.get("figure") or {}
        spec = mk(old)
        if old.get("spec") == spec:
            continue
        fig = store_spec(spec, old.get("credit") or "Drawn by Wit Cards from the card")
        assert fig, i
        W.update_one({"id": i}, {"$set": {"figure": fig}, "$push": {"figure_history": {"at": at, "event": f"{REL}: figure rebuilt from the NCERT fix", "old": old}}})
        c["figure"] = fig
        W.update_one({"id": i}, {"$set": {"hash": _hash(c)}})
        log["figures"].append({"id": i, "before": old, "after": fig})
    LOGS.mkdir(parents=True, exist_ok=True)
    (LOGS / f"{REL}.json").write_text(json.dumps(log, indent=1, ensure_ascii=False, default=str))
    (LOGS / f"{REL}.md").write_text("\n".join([f"# Content release {REL}", "", f"Built {at[:19]}Z. Revert: `cd /app/backend && python3 -m content_build.cardslips124 revert`", "",
                                               "| Card | Field | Before | After |", "|---|---|---|---|"] +
                                              [f"| `{e['id']}` | {e['field']} | {str(e['before'])[:90]} | {str(e['after'])[:90]} |" for e in log["edits"]]) + "\n")
    diff = export(REL)
    return {"edits": len(log["edits"]), "figures": len(log["figures"]), "missing": log["missing"], "diff": {n: {k: len(v) for k, v in x.items()} for n, x in diff.items()}}


def revert() -> dict:
    d = db()
    W, at = d["witcards"], datetime.now(timezone.utc).isoformat()
    log = json.loads((LOGS / f"{REL}.json").read_text())
    n = 0
    for g in log.get("figures") or []:
        c = W.find_one({"id": g["id"]}, {"_id": 0})
        if (c.get("figure") or {}).get("key") == g["after"].get("key"):
            c["figure"] = g["before"]
            W.update_one({"id": g["id"]}, {"$set": {"figure": g["before"], "hash": _hash(c)}, "$push": {"figure_history": {"at": at, "event": f"{REL} revert", "old": g["after"]}}})
    for e in reversed(log["edits"]):
        c = W.find_one({"id": e["id"]}, {"_id": 0})
        if c.get(e["field"]) != e["after"]:
            continue
        st = {e["field"]: e["before"]}
        if e["field"] == "formula":
            st.update(formula_svg=e["before_svg"], glyphs=e["before_glyphs"])
        c.update(st)
        st["hash"] = _hash(c)
        W.update_one({"id": e["id"]}, {"$set": st, "$push": {"text_history": {"at": at, "field": e["field"], "event": f"{REL} revert", "old": e["after"]}}})
        n += 1
    diff = export(REL + "-revert", "revert")
    return {"reverted": n, "diff": {k: {a: len(b) for a, b in v.items()} for k, v in diff.items()}}


if __name__ == "__main__":
    print(json.dumps(apply() if sys.argv[1] == "apply" else revert(), ensure_ascii=False))
