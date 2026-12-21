"""JRN-7410/7411/7412/7425/7426: read path (builder pytest) + remote_only new pages spot check."""
import gzip
import hashlib
import subprocess
from p74_common import svc, live


def test_builder_pytest_passes():
    r = subprocess.run(["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_phase74_storage.py"],
                       cwd="/app/backend", capture_output=True, text=True, timeout=900)
    tail = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:]
    print("BUILDER", tail)
    assert r.returncode == 0, tail


def test_remote_only_pages():
    db = live().wc_harvest
    n = db.count_documents({"kind": "fetch", "remote_only": True})
    with_val = db.count_documents({"kind": "fetch", "remote_only": True, "value": {"$exists": True}})
    pending = db.count_documents({"supa_pending": True})
    docs = list(db.find({"kind": "fetch", "remote_only": True}).sort("at", -1).limit(10))
    with svc() as c:
        good = 0
        for d in docs:
            r = c.get(f"/object/research-cache/{d['supa']['path']}")
            good += r.status_code == 200 and hashlib.sha256(gzip.decompress(r.content)).hexdigest() == d["supa"]["sha256"]
    print("REMOTE_ONLY", n, "with_value", with_val, "pending", pending, "recent10 ok", good)
    assert n > 0 and with_val == 0 and pending == 0 and good == len(docs)
