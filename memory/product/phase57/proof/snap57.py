"""Phase 55: API snapshot of every college (index, cover, every published section/story) with picture fields removed, for Q-530.
python3 snap55.py <out.json>"""
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "http://localhost:8001/api/colleges"
PIC = {"picture", "pic", "pictures", "hero", "hero_thumb", "preview", "thumb", "image", "images", "photo", "photos", "lqip", "colour",
       "hero_preview", "hero_colour", "drawing", "drawings", "credit", "license", "license_url", "author", "caption", "rep", "representative"}


import threading, requests
_tl = threading.local()


def _sess():  # Phase 57: one kept-alive connection per thread (urllib ran out of the 1,024 local ports)
    if not hasattr(_tl, "s"):
        _tl.s = requests.Session()
    return _tl.s


def get(u):
    try:
        return _sess().get(API + u, timeout=90).json()
    except Exception as e:  # noqa: BLE001
        return {"_error": str(e)[:80]}


def strip(o):
    """Drop picture fields, photo tabs, photo-only stories (campus) and image URLs."""
    if isinstance(o, dict):
        if o.get("kind") in ("photo", "drawing") or o.get("key") == "campus":
            return None
        return {k: s for k, v in o.items() if k not in PIC and (s := strip(v)) is not None}
    if isinstance(o, list):
        return [s for v in o if (s := strip(v)) is not None]
    if isinstance(o, str) and "/api/colleges/img/" in o:
        return None
    return o


def college(row):
    cid = row["id"]
    cov = get(f"/{cid}")
    out = {"cover": strip({k: v for k, v in cov.items() if k not in ("updated", "version")})}
    secs = cov.get("sections") or []
    keys = [s.get("key") for s in cov.get("stories", []) if s.get("status") == "published"]
    keys += list(secs) if isinstance(secs, dict) else [s.get("key") for s in secs if s.get("status") == "published"]
    for k in dict.fromkeys(keys):
        if k and k != "campus":
            d = get(f"/{cid}/section/{k}")
            out[k] = strip({kk: vv for kk, vv in d.items() if kk not in ("version", "updated")})
    return cid, out


def main(path):
    snap = {}
    for stream in ("engineering", "medical"):
        idx = get(f"/index?stream={stream}")
        rows = idx if isinstance(idx, list) else idx.get("colleges") or idx.get("rows") or []
        rows = [r for r in rows if not r["id"].startswith("test-")]
        snap[f"index:{stream}"] = strip(rows)
        with ThreadPoolExecutor(3) as ex:
            for cid, out in ex.map(college, [r for r in rows if r.get("has_content")]):
                snap[cid] = out
    json.dump(snap, open(path, "w"), sort_keys=True)
    print(len(snap))


if __name__ == "__main__":
    main(sys.argv[1])
