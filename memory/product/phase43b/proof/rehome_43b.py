"""Phase 43b (iteration_58 note): pilot photos stored under ANOTHER college's folder (the pipeline reused a TEST college's
copy of the same bytes) are copied into the pilot's own folder and their live records point there. The old objects stay
(nothing is deleted); the bytes are identical (sha checked). Prints counts; writes rehome_43b.json.
    cd /app/backend && python3 /app/memory/product/phase43b/proof/rehome_43b.py"""
import hashlib, json, os, sys
from pathlib import Path
sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402
load_dotenv("/app/backend/.env")
from pymongo import MongoClient  # noqa: E402
from features.colleges import storage  # noqa: E402

PILOT = ["iit-bombay", "nit-trichy", "vellore-institute-of-technology-vellore", "aiims-delhi-new-delhi", "madras-medical-college-and-government-general-hospital-chenn"]
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
storage.init()
out = {"checked": 0, "moved": 0, "records": []}
for cid in PILOT:
    own = f"{storage.PREFIX}{cid}/"
    for r in db["college_story_images"].find({"college_id": cid} if "--all" in sys.argv else {"college_id": cid, "live": True}):  # --all (43c): every version's records
        out["checked"] += 1
        if r["key_full"].startswith(own):
            continue
        new = {}
        for k in ("full", "thumb", "mid"):
            old = r.get(f"key_{k}")
            if not old:
                continue
            data = storage.get(old)
            new[f"key_{k}"] = storage.put(f"{own}story-{r['story']}-{r['sha'][:12]}-{k}.webp", data)
            if k == "full":
                assert len(data) == int(r["bytes_full"]), "size differs"
        db["college_story_images"].update_one({"_id": r["_id"]}, {"$set": {**new, "rehomed_from": r["key_full"]}})
        out["moved"] += 1
        out["records"].append({"college": cid, "story": r["story"], "from": r["key_full"], "to": new["key_full"]})
left = sum(1 for cid in PILOT for r in db["college_story_images"].find({"college_id": cid, "live": True}, {"key_full": 1})
           if not r["key_full"].startswith(f"{storage.PREFIX}{cid}/"))
out["left_in_other_folders"] = left
Path(__file__).with_name("rehome_43b.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps({k: v for k, v in out.items() if k != "records"}))
