# Phase 136 (root, 31 Dec): the postgate content-audit figure pass is idempotent. The 27 cards whose chapter-duplicate figure
# can't be replaced by anything different (the fallback IS the current figure) used to gain a history-only
# "audit: duplicate figure in chapter replaced" row every cycle. Two cycles must add zero history rows and leave the bundle equal.
import subprocess

from content_build.quality import db
from features.witcards.engine import content_audit as A


def _hist(ids):
    return {d["id"]: len(d.get("figure_history") or []) for d in db()["witcards"].find({"id": {"$in": ids}}, {"id": 1, "figure_history": 1})}


def test_duplicate_figure_pass_writes_nothing_when_nothing_changes():
    dup = A.audit()["issues"].get("duplicate_figure", [])
    ids = [x[2] for x in dup]
    before, figs = _hist(ids), {d["id"]: d.get("figure") for d in db()["witcards"].find({"id": {"$in": ids}}, {"id": 1, "figure": 1})}
    for _ in range(2):  # two postgate cycles of this pass
        n = A.Counter()
        A.fix_duplicates(db()["witcards"], A.audit(), n)  # the pass alone (the rest of fix() has its own writes)
        assert n["duplicate replaced"] == 0 and n["duplicate unchanged (skipped)"] == len(ids)
    assert _hist(ids) == before
    assert {d["id"]: d.get("figure") for d in db()["witcards"].find({"id": {"$in": ids}}, {"id": 1, "figure": 1})} == figs
    p = subprocess.run(["python", "/app/memory/product/phase118/bundlecheck118.py"], cwd="/app/backend", capture_output=True, text=True, timeout=250)
    assert "ALL EQUAL" in p.stdout, p.stdout[-400:]
