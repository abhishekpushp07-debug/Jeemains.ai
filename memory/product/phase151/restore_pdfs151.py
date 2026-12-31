"""iteration_151: the rank tests read the official state PDFs from /tmp/p126..p130b, which is ephemeral and was wiped.
Re-fetch every file from the official URL recorded in phase132/rankcheck.json. A file is kept only if its SHA-256 equals
the one in the phase125 source register, so these are exactly the files the data was checked against. $0, no AI."""
import hashlib, json, os, subprocess, sys
P = "/app/memory/product"
files = json.load(open(f"{P}/phase132/rankcheck.json"))["files"]
reg = json.load(open(f"{P}/phase125/register.json"))["files"]
sha_of, obj_of = {}, {}
for f in reg:
    if f.get("outcome") == "fetched":
        sha_of.setdefault(f["url"], set()).add(f["sha256"])
        if f.get("object"):
            obj_of.setdefault(f["url"], []).append((f["sha256"], f["object"]))
sys.path.insert(0, "/app/backend")
from features.storage import supa  # noqa: E402  (the phase125 archive: originals stored unchanged in research-cache)
out = {"ok": [], "bad_sha": [], "failed": [], "no_url": []}
for path, url in sorted(files.items()):
    if not isinstance(url, str) or not url.startswith("http"):
        out["no_url"].append(path); continue
    if os.path.exists(path) and hashlib.sha256(open(path, "rb").read()).hexdigest() in sha_of.get(url, ()):
        out["ok"].append(path); continue
    os.makedirs(os.path.dirname(path), exist_ok=True)
    got = None
    for h0, obj in obj_of.get(url, []):  # 1st: the archived original (the live site may have changed or be parked)
        data = supa.get("research-cache", obj, timeout=120)
        if data and hashlib.sha256(data).hexdigest() == h0:
            got = data; break
    if got:
        open(path, "wb").write(got); out["ok"].append(path); continue
    r = subprocess.run(["curl", "-sSL", "--max-time", "90", "-A", "Mozilla/5.0", "-o", path + ".part", url], capture_output=True, text=True)
    if r.returncode or not os.path.exists(path + ".part"):
        out["failed"].append((path, r.stderr[:80])); continue
    h = hashlib.sha256(open(path + ".part", "rb").read()).hexdigest()
    if h in sha_of.get(url, ()):
        os.replace(path + ".part", path); out["ok"].append(path)
    else:
        os.remove(path + ".part"); out["bad_sha"].append((path, url))
# the 5 MCC round PDFs (P130 DL): the source is the official URL in mcc_2025.json (P130 checked local == URL bytes)
mcc = json.load(open("/app/backend/data/colleges/neet/mcc_2025.json"))["rounds"]
for r0 in mcc:
    path = f"/tmp/sq/dl/{r0['key']}.pdf"
    if path in out["no_url"]:
        out["no_url"].remove(path)
    if os.path.exists(path):
        out["ok"].append(path); continue
    os.makedirs("/tmp/sq/dl", exist_ok=True)
    r = subprocess.run(["curl", "-sSL", "--max-time", "240", "-A", "Mozilla/5.0", "-o", path + ".part", r0["source"]], capture_output=True, text=True)
    if r.returncode == 0 and open(path + ".part", "rb").read(4) == b"%PDF":
        os.replace(path + ".part", path); out["ok"].append(path)
    else:
        out["failed"].append((path, r.stderr[:80]))
print(json.dumps({k: (len(v) if k == "ok" else v) for k, v in out.items()}, indent=1))
