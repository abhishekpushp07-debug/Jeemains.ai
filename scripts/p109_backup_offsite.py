"""Phase 109 (REQ-10912): off-machine copy of the latest DB backup in Emergent Object Storage (private bucket; every read
needs the app's storage key, there are no public URLs).

  upload:   python3 scripts/p109_backup_offsite.py upload [/tmp/backups/<file>.archive.gz]   (default: the newest archive)
  fetch:    python3 scripts/p109_backup_offsite.py fetch <name> /tmp/restore.archive.gz          (download + sha256 check)
  list:     python3 scripts/p109_backup_offsite.py manifest <name>

The archive is split into 24 MB parts (the storage proxy cuts any request at 60 s and has no Range/resume), each part's
sha256 goes in manifest.json, uploaded last. Paths: witcards/backups/<name>/part-0000 … + manifest.json.
Nothing is written to /app or to the live database.
"""
import glob
import hashlib
import json
import os
import sys
import time

import requests

sys.path.insert(0, "/app/backend")
from features.colleges.storage import _url, init  # noqa: E402  (same key handling as the app's existing storage code)

PART = 24 * 1024 * 1024
ROOT = "witcards/backups/"


def _put(path: str, data: bytes, ctype="application/octet-stream"):
    for attempt in range(5):
        try:
            r = requests.put(f"{_url()}/objects/{path}", headers={"X-Storage-Key": init(force=attempt > 0), "Content-Type": ctype}, data=data, timeout=58)
            if r.status_code < 300:
                return
        except requests.RequestException:
            pass
        time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"upload failed: {path}")


def _get(path: str) -> bytes:
    for attempt in range(5):
        try:
            r = requests.get(f"{_url()}/objects/{path}", headers={"X-Storage-Key": init(force=attempt > 0)}, timeout=58)
            if r.status_code == 200:
                return r.content
        except requests.RequestException:
            pass
        time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"download failed: {path}")


def upload(src: str):
    name = os.path.basename(src).replace(".archive.gz", "")
    parts, whole, n = [], hashlib.sha256(), 0
    with open(src, "rb") as f:
        while True:
            chunk = f.read(PART)
            if not chunk:
                break
            whole.update(chunk)
            _put(f"{ROOT}{name}/part-{n:04d}", chunk)
            parts.append({"n": n, "bytes": len(chunk), "sha256": hashlib.sha256(chunk).hexdigest()})
            n += 1
            print("part", n, flush=True)
    man = {"name": name, "file": os.path.basename(src), "bytes": os.path.getsize(src), "sha256": whole.hexdigest(), "parts": parts,
           "uploaded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "format": "mongodump --archive --gzip"}
    _put(f"{ROOT}{name}/manifest.json", json.dumps(man).encode(), "application/json")
    back = json.loads(_get(f"{ROOT}{name}/manifest.json"))
    probe = parts[len(parts) // 2]
    ok = hashlib.sha256(_get(f"{ROOT}{name}/part-{probe['n']:04d}")).hexdigest() == probe["sha256"]
    print("UPLOADED", name, len(parts), "parts", man["bytes"], "bytes", "manifest ok" if back["sha256"] == man["sha256"] else "MANIFEST MISMATCH",
          "probe part ok" if ok else "PROBE MISMATCH")


def fetch(name: str, dest: str):
    man = json.loads(_get(f"{ROOT}{name}/manifest.json"))
    whole = hashlib.sha256()
    with open(dest, "wb") as f:
        for p in man["parts"]:
            b = _get(f"{ROOT}{name}/part-{p['n']:04d}")
            assert hashlib.sha256(b).hexdigest() == p["sha256"], f"part {p['n']} corrupt"
            whole.update(b)
            f.write(b)
    assert whole.hexdigest() == man["sha256"]
    print("FETCHED", dest, man["bytes"], "bytes, sha256 ok")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "upload":
        upload(sys.argv[2] if len(sys.argv) > 2 else sorted(glob.glob("/tmp/backups/*.archive.gz"))[-1])
    elif cmd == "fetch":
        fetch(sys.argv[2], sys.argv[3])
    elif cmd == "manifest":
        print(json.dumps(json.loads(_get(f"{ROOT}{sys.argv[2]}/manifest.json")), indent=1)[:2000])
