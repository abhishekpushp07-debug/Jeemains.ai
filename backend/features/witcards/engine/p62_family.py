"""Root (iteration 89): every live Kit figure carries its family in the card's figure object, so the API (and the reviewer) can
verify a chapter's text-figure share. Back-fills from the chapter spec files; the card's figure key must match the spec's render."""
import glob
import json
import os

from .core import db


def sync_family() -> dict:
    W = db()["witcards"]
    files = [f for f in glob.glob("/app/memory/product/phase62/jee-*.json") if ".topup" not in f and "ckpt" not in f]
    files += ["/app/memory/product/phase61/gold.json"]
    specs = {}
    for f in files:
        if os.path.exists(f):
            specs.update((json.load(open(f)).get("specs") or {}))
    n = 0
    for d in W.find({"hidden": {"$ne": True}, "figure.kind": "kit"}, {"_id": 0, "id": 1, "figure": 1}):
        fam = (specs.get(d["id"]) or {}).get("family")
        if fam and d["figure"].get("family") != fam:
            W.update_one({"id": d["id"]}, {"$set": {"figure.family": fam}})
            n += 1
    return {"updated": n}


def rehash() -> dict:
    """Direct data repairs (figures, text fixes) must change the card's hash: the chapter API's ETag is built from the hashes,
    so an unchanged hash would keep serving the old card (304) to every app that cached it."""
    import hashlib
    W = db()["witcards"]
    n = 0
    for d in W.find({}, {"_id": 0, "created_at": 0}):
        old = d.pop("hash", None)
        new = hashlib.sha256(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()[:16]
        if new != old:
            W.update_one({"id": d["id"]}, {"$set": {"hash": new}})
            n += 1
    return {"rehashed": n}
