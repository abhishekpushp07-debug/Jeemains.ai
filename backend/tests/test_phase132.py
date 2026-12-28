"""Phase 132 (REQ-13201..13208): the rank track close - re-proof, consistency lists, release manifest + backup, owner docs."""
import hashlib
import json
from pathlib import Path

P = Path("/app/memory/product/phase132")
D = Path("/app/backend/data/rank/neet_state")


def test_rankcheck_all_served_cells_zero_mismatch():  # Q-13201 / Q-13202
    r = json.loads((P / "rankcheck.json").read_text())
    assert r["ok"] is True and set(r["totals"]) == {"BR", "KL", "MH", "WB", "TN", "MP", "PB", "DL", "RJ"}
    assert all(v["mismatches"] == 0 and v["served"] > 0 for v in r["totals"].values())
    assert r["andaza"]["differing_cells"] == 0 and r["andaza"]["cells"] == 740
    assert all(r["rebuild_identical"].values()) and len(r["rebuild_identical"]) == 6
    assert all(v is not False for v in r["files"].values()) and len(r["files"]) > 50


def test_consistency_lists_every_item_reviewed():  # Q-13203
    c = json.loads((P / "consistency.json").read_text())
    for k in ("A_close_lt_open", "B_later_stricter", "D_official_vs_andaza"):
        assert all(x["review"] and not x["review"].startswith("HELD") for x in c[k]), k
    assert set(c["C_seat_matrix"]) == {"BR", "KL", "MH", "WB", "TN", "MP", "PB", "DL", "RJ"}


def test_release_manifest_matches_served_files_and_backup_verified():  # Q-13206
    m = json.loads((D / "release_manifest_p132.json").read_text())
    for name, v in m["files"].items():
        if name.startswith("andaza_match") or name.endswith(".json.gz") or name.startswith("release_") or name.endswith(".json"):
            assert hashlib.sha256((D / name).read_bytes()).hexdigest() == v["sha256"], name
    assert m["backup"]["verified"] is True and m["backup"]["path"].startswith("backups/rank_p132/")
    assert {"release_p130.json", "release_p130c.json", "release_p131.json"} <= set(m["flags"])
    assert all(f["on"] is True for f in m["flags"].values())


def test_owner_docs_present_in_hinglish():  # Q-13208
    for f, must in {"release_notes.md": ["Kya live hai", "Andaza · official nahi", "AIR 20k–25k"], "owner_howto_upload.md": ["Upload", "Full-row check", "0 mismatch"],
                    "gap_list.md": ["Uttar Pradesh", "Gujarat", "Karnataka", "Rajasthan", "GQ Round 1", "seat matrix"],
                    "prod_checklist.md": ["LIVE/api/rank/neet/state/meta", "Meri chances", "edge_cors_check.md"], "rollback.md": ["release_p131.json", "Rollback"]}.items():
        t = (P / f).read_text()
        assert all(x in t for x in must), (f, [x for x in must if x not in t])
