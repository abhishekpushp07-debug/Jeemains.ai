"""Phase 110: budget spend guard (REQ-11010), content validators and the verified-first deal (REQ-11007/11008)."""
import sys
import os
import uuid

import pytest
from dotenv import load_dotenv

sys.path.insert(0, "/app/backend")
load_dotenv("/app/backend/.env")


def test_launch_bucket_and_parent_caps_stop_a_job():
    from features.witcards.engine import core
    tag = "t110-" + uuid.uuid4().hex[:8]
    col = core.db()["wc_spend"]
    try:
        # P124: launch-copy now carries real spend (the Stories check), so the test fills it up to $6.99 from what is spent
        col.insert_one({"chapter": tag, "bucket": "launch-copy", "kind": "text", "usd": round(core.LAUNCH_BUCKETS["launch-copy"] - 0.01 - core.Run.spent_bucket("launch-copy"), 6), "tag": tag, "at": "2026-12-26T00:00:00"})
        run = core.Run(tag, cap=50.0, bucket="launch-copy")
        run.guard("text", 0.001)  # cap - 0.009: allowed (P134 carved launch-copy 7.00 -> 1.18)
        run._release()
        with pytest.raises(core.CapReached):
            run.guard("text", 0.05)  # cap + 0.04: the bucket stops it
        with pytest.raises(core.CapReached):
            core.Run(tag, cap=50.0, bucket="launch-reserve").guard("text", 1.0)  # reserve: only root's approved amount ($4.80 on 26 Dec, $4.32 spent)
        col.insert_one({"chapter": tag, "bucket": "launch-rf-jee", "kind": "text", "usd": round(100.0 - core.LAUNCH_BUCKETS["launch-copy"] + 0.005, 6), "tag": tag, "at": "2026-12-26T00:00:00"})
        with pytest.raises(core.CapReached):
            core.Run(tag, cap=50.0, bucket="launch-bitsat").guard("text", 0.01)  # 6.99 + 93.5 + 0.01 > 100: the parent stops it
    finally:
        col.delete_many({"tag": tag})
        col.delete_many({"chapter": tag})
    assert sum(core.LAUNCH_BUCKETS.values()) == core.LAUNCH_CAP == 100.0


def test_validators_catch_broken_items():
    from content_build import quality as Q
    assert Q.check_rf({"prompt": "x?", "options": ["a", "a", "b", "c"], "answer": 1, "explain": "e"}) == ["options: duplicate or empty option"]
    assert "key: answer is not exactly one valid option" in Q.check_rf({"prompt": "x?", "options": ["a", "b", "c", "d"], "answer": 7, "explain": "e"})
    assert "explanation: missing" in Q.check_rf({"prompt": "x?", "options": ["a", "b", "c", "d"], "answer": 0, "explain": " "})
    assert Q.check_witcard({"title": "T", "core": "A body stays at rest unless a net force acts on it.", "formula": "\\frac{a}{b"})[0].startswith("latex")
    assert Q.safe_fix("pK\u200ba  \\\\frac{1}{2} ") == "pKa \\frac{1}{2}"


def test_verified_first_deal():
    from features.rapid import router as R
    rows = [[f"v{i}", f"fv{i}", True] for i in range(25)] + [[f"p{i}", f"fp{i}", False] for i in range(25)]
    got = R.choose({"ch": rows}, [{"subject": "Physics", "chapter": "ch"}], {"ch": {"subject": "Physics", "name": "C"}}, 20, set())
    assert len(got) == 20 and all(i.startswith("v") for i, _ in got)
    thin = [[f"v{i}", f"fv{i}", True] for i in range(5)] + [[f"p{i}", f"fp{i}", False] for i in range(25)]
    got = R.choose({"ch": thin}, [{"subject": "Physics", "chapter": "ch"}], {"ch": {"subject": "Physics", "name": "C"}}, 20, set())
    assert len(got) == 20  # fewer than 20 verified: the old even deal, the chapter never runs short
