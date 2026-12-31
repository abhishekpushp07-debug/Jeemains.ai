"""JRN-7418/7423/7419: archive in backups, local copies kept, rotated mongo logs gone."""
import glob
import hashlib
import os
import subprocess
from p74_common import svc, ls, live


def test_archive_163_verified():
    S = live().storage_objects
    recs = {r["_id"]: r for r in S.find({"_id": {"$regex": "^archive/phase62/"}})}
    with svc() as c:
        objs = {e["name"] for e in ls(c, "backups", "archive/phase62/") if e.get("id")}
        tar = "ckpt_archive_20261219.tar.gz"
        r = c.get(f"/object/backups/archive/phase62/{tar}", timeout=240)
        tar_ok = r.status_code == 200 and hashlib.sha256(r.content).hexdigest() == recs[f"archive/phase62/{tar}"]["sha256"]
    print("ARCHIVE objs", len(objs), "recs", len(recs), "verified", sum(bool(x.get("verified")) for x in recs.values()), "tar_ok", tar_ok)
    # the 163 P74 archive records stay verified; later phases added more objects under the same prefix (681 on 31 Dec)
    assert len(objs) >= 163 and len(recs) >= 163 and all(x.get("verified") for x in recs.values()) and tar_ok


def test_local_copies_kept_and_logs_gone():
    db = live().wc_harvest
    vals = db.count_documents({"kind": "fetch", "value": {"$nin": [None, ""]}})
    du = subprocess.run(["du", "-sm", "/app/backend/data/colleges/research_cache"], capture_output=True, text=True).stdout.split()[0]
    tar = os.path.exists("/app/memory/product/phase62/ckpt_archive_20261219.tar.gz")
    rot = [p for p in glob.glob("/var/log/mongodb*.out.log.*") + glob.glob("/var/log/supervisor/mongodb*.out.log.*")
           if p.rsplit(".", 1)[-1] in ("1", "2", "3", "4")]
    print("LOCAL fetch_values", vals, "colleges_MB", du, "tar", tar, "rotated", rot)
    assert vals > 80000 and 600 <= int(du) <= 760 and tar
    assert not rot, rot
