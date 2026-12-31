"""JRN-7414/7415/7417: daily backup manifest, exclusions, drill result, no unknown-env/."""
import gzip
import json
import os
from p74_common import svc, ls, live


def _man(c):
    r = c.get("/object/backups/preview/daily/2026-12-20/manifest.json")
    assert r.status_code == 200
    return r.json()


def test_manifest_63_collections_with_sha():
    with svc() as c:
        m = _man(c)
    cols = m["collections"]
    docs = sum(v["count"] for v in cols.values())
    print("MANIFEST cols", len(cols), "docs", docs)
    assert len(cols) == 63
    assert all("count" in v and all(len(p["sha256"]) == 64 for p in v["parts"]) for v in cols.values())


def test_fetch_text_excluded_ai_included():
    with svc() as c:
        m = _man(c)
        parts = m["collections"]["wc_harvest"]["parts"]
        kinds, fetch_with_value = {}, 0
        for p in parts:
            for ln in gzip.decompress(c.get(f"/object/backups/{p['path']}").content).decode().splitlines():
                if not ln:
                    continue
                d = json.loads(ln)
                kinds[d.get("kind")] = kinds.get(d.get("kind"), 0) + 1
                if d.get("kind") == "fetch" and d.get("value"):
                    fetch_with_value += 1
    print("WC_HARVEST kinds", kinds, "fetch_with_value", fetch_with_value)
    assert fetch_with_value == 0 and kinds.get("ai", 0) > 0


def test_restore_drill_result():
    out = open("/app/memory/product/phase151/drill74.out").read() if os.path.exists("/app/memory/product/phase151/drill74.out") else ""
    line = [ln for ln in out.splitlines() if ln.startswith("DRILL74")]
    assert line, out[-300:]
    d = json.loads(line[-1][8:])
    print("DRILL", {k: d[k] for k in ("collections", "counts_equal", "differ")})
    # P74 had 63 collections; the database grew with later phases, so every restored collection must match (none differ)
    assert d["collections"] >= 63 and d["counts_equal"] == d["collections"] and not d["differ"]
    from pymongo import MongoClient
    names = MongoClient(os.environ["MONGO_URL"]).list_database_names()
    assert not [n for n in names if n.startswith("scratch_restoredrill")]


def test_no_unknown_env_objects():
    with svc() as c:
        top = [e["name"] for e in ls(c, "backups", "")]
    print("BACKUPS TOP", top)
    assert "unknown-env" not in top
