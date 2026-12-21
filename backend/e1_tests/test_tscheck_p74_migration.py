"""JRN-7406/7407/7408/7409: migration completeness and integrity (read-only on live Mongo)."""
import gzip
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from p74_common import svc, live, ls

FIELDS = ("_id", "url", "value", "status", "blob", "at", "chapter")


def page_bytes(d):
    return json.dumps({k: d.get(k) for k in FIELDS}, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str).encode()


def test_every_text_row_recorded_and_no_pending():
    db = live().wc_harvest
    total = db.count_documents({"kind": "fetch"})
    with_text = {"kind": "fetch", "value": {"$nin": [None, ""]}}
    unrec = db.count_documents({**with_text, "supa.sha256": {"$exists": False}})
    rec = db.count_documents({"kind": "fetch", "supa.sha256": {"$exists": True}})
    pending = db.count_documents({"supa_pending": True})
    todo = db.count_documents({"kind": "fetch", "supa.sha256": {"$exists": False}, "value": {"$exists": True, "$ne": None}})
    print("FETCH total", total, "recorded", rec, "text-unrecorded", unrec, "pending", pending, "rerun_would_upload", todo)
    assert unrec == 0 and pending == 0 and todo == 0
    assert rec > 80000


def test_object_count_in_bucket():
    # count objects under research-cache/fetch/ ~ recorded rows (unique by sha)
    db = live().wc_harvest
    uniq = len(db.distinct("supa.path", {"kind": "fetch", "supa.path": {"$exists": True}}))
    with svc() as c:
        n = len([e for e in ls(c, "research-cache", "fetch/") if e.get("id")])
    print("UNIQUE PATHS", uniq, "OBJECTS", n)
    assert n >= uniq


def test_200_random_objects_hash_and_equal_local():
    db = live().wc_harvest
    docs = list(db.aggregate([{"$match": {"kind": "fetch", "supa.sha256": {"$exists": True}, "value": {"$nin": [None, ""]}}},
                              {"$sample": {"size": 200}}]))
    assert len(docs) == 200
    c = svc()

    def chk(d):
        r = c.get(f"/object/research-cache/{d['supa']['path']}")
        if r.status_code != 200:
            return "missing"
        raw = gzip.decompress(r.content)
        ok = hashlib.sha256(raw).hexdigest() == d["supa"]["sha256"] and raw == page_bytes(d) and json.loads(raw)["value"] == d["value"]
        return "ok" if ok else "bad"

    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(chk, docs))
    print("SAMPLE200", {k: res.count(k) for k in set(res)})
    assert res.count("ok") == 200


def test_colleges_3477_matched():
    import os
    db = live().storage_objects
    recs = list(db.find({"_id": {"$regex": "^colleges/"}}))
    local = sum(len(f) for _, _, f in os.walk("/app/backend/data/colleges/research_cache"))
    c = svc()

    def chk(rec):
        r = c.get(f"/object/research-cache/{rec['_id']}")
        loc = open(rec["local"], "rb").read() if os.path.exists(rec["local"]) else None
        return r.status_code == 200 and loc is not None and hashlib.sha256(r.content).hexdigest() == hashlib.sha256(loc).hexdigest() == rec["sha256"]

    with ThreadPoolExecutor(8) as ex:
        ok = sum(ex.map(chk, recs))
    print("COLLEGES recs", len(recs), "local files", local, "ok", ok)
    assert len(recs) == 3477 and ok == 3477 and local == 3477
