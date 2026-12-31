"""iteration_151: the official rank PDFs the rank tests read. Persistent copy = private research-cache bucket
(data/rank/neet_state/source_pdfs.json: object + SHA-256); local cache = backend/data/rank/pdfs/ (gitignored, survives
restarts). ensure() fetches a missing or changed file from the bucket and checks its SHA-256."""
import hashlib, json, os, sys
sys.path.insert(0, "/app/backend")
CACHE = "/app/backend/data/rank/pdfs"
MAN = "/app/backend/data/rank/neet_state/source_pdfs.json"


def ensure() -> int:
    from features.storage import supa
    got = 0
    for rel, m in json.load(open(MAN)).items():
        p = os.path.join(CACHE, rel)
        if os.path.exists(p) and hashlib.sha256(open(p, "rb").read()).hexdigest() == m["sha256"]:
            continue
        data = supa.get("research-cache", m["object"], timeout=180)
        assert data is not None and hashlib.sha256(data).hexdigest() == m["sha256"], rel
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(data); got += 1
    return got
