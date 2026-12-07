"""Stories 2.0, pocket 5: puts the three coming-soon story pictures in Emergent Object Storage, once, and records them.
python3 /app/backend/stories_art_upload.py [/dir/with/<id>.webp]   (default /tmp/story_art)
Each picture gets a new path (nothing is overwritten); db.story_art keeps the current one per story and every earlier
one under history (nothing is deleted). GET /api/app/stories/art/<id> (stories.py) serves the current one."""
import hashlib
import os
import sys
import uuid
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv
from PIL import Image
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
STORAGE_BASE = (os.environ.get("INTEGRATION_PROXY_URL") or "").strip() or "https://integrations.emergentagent.com"
STORAGE_URL = STORAGE_BASE.rstrip("/") + "/objstore/api/v1/storage"
APP_NAME = "jeelive-ai"
IDS = ("comedk", "wb", "advanced")
MAX_BYTES = 64_000


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "/tmp/story_art"
    key = requests.post(f"{STORAGE_URL}/init", json={"emergent_key": os.environ["EMERGENT_LLM_KEY"]}, timeout=30)
    key.raise_for_status()
    storage_key = key.json()["storage_key"]
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    for sid in IDS:
        data = open(f"{src}/{sid}.webp", "rb").read()
        if len(data) > MAX_BYTES:
            sys.exit(f"{sid}: {len(data)} bytes, more than {MAX_BYTES}")
        w, h = Image.open(f"{src}/{sid}.webp").size
        path = f"{APP_NAME}/stories/{sid}-{uuid.uuid4().hex}.webp"
        r = requests.put(f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": storage_key, "Content-Type": "image/webp"}, data=data, timeout=120)
        r.raise_for_status()
        now = datetime.now(timezone.utc)
        rec = {"path": r.json().get("path", path), "size": len(data), "type": "image/webp", "width": w, "height": h,
               "sha": hashlib.sha256(data).hexdigest()[:16], "at": now}
        db.story_art.update_one({"_id": sid}, {"$set": rec, "$push": {"history": {"$each": [rec], "$slice": -20}}}, upsert=True)
        print(sid, rec["path"], rec["size"], "bytes", f"{w}x{h}", rec["sha"], flush=True)


if __name__ == "__main__":
    main()
