"""Phase 124 bucket 2 `bitsat` (ledger bucket launch-bitsat, $10): the pending BITSAT Rapid Fire items (English + Logical Reasoning),
verified with the P114/P115 method (REQ-12403): calibrate on seeded faults first, then every pending item, most-played chapters first.

    python -m content_build.bitsat124 calibrate <flash|pro>
    python -m content_build.bitsat124 screen <flash|pro> --worker i --of n --cap $
    python -m content_build.bitsat124 stats
    python -m content_build.bitsat124 apply <release>      ok -> verified=1; fault -> quarantine (kept); revert: content_build.bitsat124 revert <release>
Figure items: BITSAT has none (no item carries a picture); an item that needs an unseen figure is judged ambiguous -> quarantined.
Every call goes through Run.ai -> features.llm.provider.complete (with_usage): the ledger books real tokens on either provider."""
import json
import sys
from collections import Counter
from datetime import datetime, timezone

from content_build import verify114 as v
from content_build.quality import LOGS, db, export

v.BUCKET["BITSAT"] = "launch-bitsat"
v.EXTRA["BITSAT"] = ("; for English also: a grammar/usage rule stated wrongly, a wrong word meaning, or two acceptable sentences; for Logical "
                     "Reasoning also: a series, code or rule that does not give the marked answer when you work it out")


def _plays(d, exam: str) -> Counter:
    """BITSAT is played inside JEE Rapid Fire (English + LR tabs): plays = sessions that dealt a card of the chapter."""
    c = Counter()
    for s in d["rf_sessions"].find({"exam": "JEE"}, {"_id": 0, "links": 1}):
        L = s.get("links") or {}
        for ch in {x for vv in (L.values() if isinstance(L, dict) else L) for x in (vv if isinstance(vv, list) else [vv])}:
            if str(ch).startswith("bitsat-"):
                c[ch] += 1
    return c


_orig_plays = v._plays
v._plays = lambda d, exam: _plays(d, exam) if exam == "BITSAT" else _orig_plays(d, exam)
_orig_check = v.check


def _check(run, exam, key, items):
    if exam != "BITSAT":
        return _orig_check(run, exam, key, items)
    body = [{k: x.get(k) for k in v.F if k != "subject"} for x in items]
    raw = run.ai("text", *v.MODEL[key], "Reply with JSON only.",
                 v.PROMPT.format(exam="BITSAT", syllabus="BITSAT English Proficiency / Logical Reasoning", extra=v.EXTRA["BITSAT"]) + "\n\nITEMS:\n" + json.dumps(body, ensure_ascii=False),
                 est=round(v.EST[key] * len(items), 4))
    return {str(x.get("id")): x for x in (v._json(raw) or {}).get("items", []) if isinstance(x, dict)}


v.check = _check


def apply(release: str) -> dict:
    """verify114.apply + a newer wc.synced.at on every verified item, so production's bundle sync carries the verified mark too."""
    out = v.apply("BITSAT", release)
    log = json.loads((LOGS / f"{release}.json").read_text())
    at = datetime.now(timezone.utc).isoformat()
    db()["content_cards"].update_many({"id": {"$in": [f["id"] for f in log["fixes"]]}}, {"$set": {"wc.synced.at": at}})
    out["diff"] = {n: {k: len(x) for k, x in dd.items()} for n, dd in export(release).items()}
    return out


def revert(release: str) -> dict:
    """the quality revert (verified back to its before value, quarantine undone) + a newer sync mark on every touched item"""
    from content_build.quality import revert as qrevert
    r = qrevert(release)
    log = json.loads((LOGS / f"{release}.json").read_text())
    at = datetime.now(timezone.utc).isoformat()
    db()["content_cards"].update_many({"id": {"$in": [f["id"] for f in log["fixes"]]}}, {"$set": {"wc.synced.at": at}, "$push": {"wc.history": {"at": at, "event": f"{release} revert"}}})
    r["diff"] = {n: {k: len(x) for k, x in dd.items()} for n, dd in export(release + "-revert", "revert").items()}
    return r


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "calibrate":
        print(json.dumps(v.calibrate("BITSAT", a[1])))
    elif a[0] == "screen":
        print(v.screen("BITSAT", a[1], int(a[a.index("--worker") + 1]), int(a[a.index("--of") + 1]), float(a[a.index("--cap") + 1]), "s"))
    elif a[0] == "stats":
        print(json.dumps(v.stats("BITSAT")))
    elif a[0] == "apply":
        print(json.dumps(apply(a[1])))
    elif a[0] == "revert":
        print(json.dumps(revert(a[1])))
