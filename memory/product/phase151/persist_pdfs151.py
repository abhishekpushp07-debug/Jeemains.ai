"""iteration_151: the official rank PDFs move off ephemeral /tmp. Source of truth = private research-cache bucket. The P125
originals are reused at their register objects and the 5 MCC rounds are uploaded under evidence/rank_pdfs/. Writes
backend/data/rank/neet_state/source_pdfs.json ({relpath: object, sha256, bytes}) after checking every SHA-256 against the bucket copy."""
import hashlib, json, os, sys
sys.path.insert(0, "/app/backend")
from features.storage import supa
P = "/app/memory/product"
CACHE = "/app/backend/data/rank/pdfs"
reg = json.load(open(f"{P}/phase125/register.json"))["files"]
by_sha = {f["sha256"]: f["object"] for f in reg if f.get("object")}
out, bad = {}, []
for root, _, fs in os.walk(CACHE):
    for f in sorted(fs):
        full = os.path.join(root, f); rel = os.path.relpath(full, CACHE)
        data = open(full, "rb").read(); h = hashlib.sha256(data).hexdigest()
        obj = by_sha.get(h)
        if not obj:
            obj = f"evidence/rank_pdfs/{rel}"
            if not supa.put_verified("research-cache", obj, data, "application/pdf"):
                bad.append((rel, "upload failed")); continue
        back = supa.get("research-cache", obj, timeout=180)
        if back is None or hashlib.sha256(back).hexdigest() != h:
            bad.append((rel, "bucket copy differs")); continue
        out[rel] = {"object": obj, "sha256": h, "bytes": len(data)}
json.dump(dict(sorted(out.items())), open("/app/backend/data/rank/neet_state/source_pdfs.json", "w"), indent=1)
print(json.dumps({"files": len(out), "bad": bad}))
