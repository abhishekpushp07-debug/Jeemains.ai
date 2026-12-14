"""Coverage now, as the release gate counts it (same rule as backend/wc_college.py `whole` / `coverage`), read-only.
Run: python3 coverage_now.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, "/app/backend")
from docs import db  # noqa: E402
from wc_college import STATES, YEARS  # noqa: E402


def main():
    d = db()
    notes = list(d.wc_college_notes.find({}, {"state": 1, "kind": 1, "year": 1, "round": 1}))
    noted = {n["state"] for n in notes if n.get("kind") in ("no-data", "in-mcc")}
    out = {"data": [], "note": [], "gaps": [], "none": []}
    for s in STATES:
        b = d.wc_college_builds.find_one({"authority": s, "ok": True}, sort=[("at", -1)])
        if b:
            years = set(b.get("years") or []) | {n.get("year") for n in notes if n.get("state") == s and n.get("kind") == "year-missing"}
            rounds = {f"{n.get('year')} {n.get('round')}" for n in notes if n.get("state") == s and n.get("kind") == "round-missing"}
            whole = set(YEARS) <= years and all(g in rounds for g in b.get("gaps") or [])
            out["data" if whole else "gaps"].append(s + ("" if whole else f" (years {sorted(years)}, gaps {b.get('gaps')})"))
        elif s in noted:
            out["note"].append(s)
        else:
            out["none"].append(s)
    mcc = d.wc_college_builds.find_one({"authority": "MCC", "ok": True}, sort=[("at", -1)])
    print("MCC:", mcc and mcc["_id"])
    for k, v in out.items():
        print(f"{k} ({len(v)}):", ", ".join(v))


if __name__ == "__main__":
    main()
