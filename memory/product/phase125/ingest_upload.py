"""Phase 125 ingest path: an official PDF the owner uploaded (see ingest.md). Usage: ingest_upload.py <file> <official_url>"""
import hashlib
import json
import re
import sys
from datetime import datetime, timezone

sys.path.insert(0, "/app/memory/product/phase125")
import intake  # noqa: E402

path, url = sys.argv[1], sys.argv[2]
st = intake.state_of(url)
if not st:
    sys.exit(f"REFUSED: {url} is not an official domain")
data = open(path, "rb").read()
is_pdf = data[:5] == b"%PDF-"
pages, txt = intake.text_of(data) if is_pdf else (None, "")
c = intake.classify(url, data, txt, is_pdf)
sha = hashlib.sha256(data).hexdigest()
name = re.sub(r"[^A-Za-z0-9._-]", "_", path.rsplit("/", 1)[-1])[:80]
obj = f"state-quota-2025/{st}/{sha[:12]}-{name}"
stored = intake.supa.put_verified(intake.BUCKET, obj, data, "application/pdf" if is_pdf else "application/octet-stream")
reg = json.load(open(intake.REG))
ok = c["cycle"] == "2025"
reg["files"].append({"url": url, "state": st, "official": True, "tries": {"owner_upload": "ok"}, "outcome": "fetched" if ok else "rejected",
                     "reason": None if ok else f"cycle {c['cycle']} (not 2025) in the file's own text", "via": "owner_upload", "bytes": len(data), "pages": pages,
                     "sha256": sha, "pdf": is_pdf, "object": obj if stored else None, "stored": bool(stored),
                     "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **c})
json.dump(reg, open(intake.REG, "w"), indent=1)
print("ingested" if ok else "rejected", st, c["doc_type"], pages, sha[:12], "stored" if stored else "NOT STORED")
