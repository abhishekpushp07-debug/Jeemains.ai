"""Phase 39a (REQ-921..923): the pictures a college.v2 story asks for, through the existing pictures pipeline
(pictures.py: free-licence check, WebP sizes, object storage, credit). Each entry names one file (a Wikimedia Commons
file URL, or a direct photo with an explicitly free licence); nothing is searched. A picture whose licence is not
free, or that cannot be fetched, is dropped and the reason recorded. Stored once per (college, story, source) in
college_story_images; a new picture list for a story makes a new live set, and the old one is kept (live: false).
Phase 42a (REQ-1010, 1011): deduplicated by content across colleges: a file any college already has is not downloaded
again, and a download whose content hash we already store reuses those stored WebPs (thumb / 720 / 1080, keys named by
the hash, served immutable)."""
import datetime as dt
import io
import re
from typing import Callable, Optional
from urllib.parse import unquote

from PIL import Image

from features.colleges import storage
from features.colleges.v2 import COMMONS, FREE_DECLARED, PICS_NEED, PICTURE_LED

STORY_IMAGES = "college_story_images"
# The section-theme drawings a picture-led story falls back to (the drawings exist for the v1 slots).
THEME = {"campus": "hero", "campus_life": "campus_life", "hostel_life": "campus_life", "about": "about", "placements": "placements",
         "clinical": "special", "opportunities": "special"}


def colour(preview: str) -> str:
    import base64
    im = Image.open(io.BytesIO(base64.b64decode(preview.split(",", 1)[1]))).convert("RGB").resize((1, 1))
    return "#%02x%02x%02x" % im.getpixel((0, 0))


def _pp():
    from features.colleges import pictures  # late: pictures.py imports the importer, which imports this module
    return pictures


def commons(entry: dict) -> dict:
    """The real resolver: one Commons file -> {bytes, title, author, license, license_url, source_page} or {"drop": reason}."""
    pp, src = _pp(), entry["source"]
    if not COMMONS.match(src):  # a direct photo with a declared free licence (checked by v2.pictures)
        return {"bytes": pp._download(src), "title": src.rsplit("/", 1)[-1], "author": entry.get("credit") or "Not credited",
                "license": entry["license"], "license_url": None, "source_page": src}
    m = re.search(r"/wiki/File:([^?#]+)", src) or re.search(r"/commons/(?:thumb/)?[0-9a-f]/[0-9a-f]{2}/([^/?#]+)", src)
    if not m:
        return {"drop": "Commons file ka naam link se nahi mila."}
    title = "File:" + unquote(m.group(1)).replace("_", " ")
    pages = pp._api(action="query", titles=title, prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=1600,
                    iiextmetadatafilter="LicenseShortName|License|LicenseUrl|Artist|NonFree")["query"]["pages"]
    ii = (pages[0].get("imageinfo") or [None])[0] if pages else None
    if not ii:
        return {"drop": "Commons par ye file nahi mili."}
    if ii.get("mime") not in ("image/jpeg", "image/png"):
        return {"drop": f"photo nahi ({ii.get('mime')})."}
    lic = pp.licence(ii.get("extmetadata", {}))
    if not lic:
        short = pp._plain(ii.get("extmetadata", {}).get("LicenseShortName", {}).get("value", "")) or "unknown"
        return {"drop": f"licence '{short}' free nahi (sirf CC0 / PD / CC BY / CC BY-SA)."}
    author = pp._plain(ii.get("extmetadata", {}).get("Artist", {}).get("value", ""))
    if not author:
        return {"drop": "photographer ka naam (credit) nahi mila."}
    return {"bytes": pp._download(ii.get("thumburl") or ii["url"]), "title": title, "author": author[:200], "license": lic[0],
            "license_url": lic[1], "source_page": ii.get("descriptionurl") or src}


async def process(db, cid: str, key: str, entries: list, resolve: Optional[Callable] = None, now: str = "") -> dict:
    """-> {"kept": n, "dropped": [{source, reason}], "status": "published" | "unchanged"} for one story's pictures."""
    resolve, pp = resolve or commons, _pp()
    now = now or dt.datetime.now(dt.timezone.utc).isoformat()
    live = [r async for r in db[STORY_IMAGES].find({"college_id": cid, "story": key, "live": True}, {"_id": 0, "source": 1}).sort("n", 1)]
    if [r["source"] for r in live] == [e["source"] for e in entries] and live:
        return {"kept": len(live), "dropped": [], "status": "unchanged"}
    recs, dropped, shas = [], [], set()
    for e in entries:
        old = await db[STORY_IMAGES].find_one({"college_id": cid, "story": key, "source": e["source"]}, {"_id": 0}, sort=[("fetched_at", -1)])
        # fetched before for this story, or by any college (Phase 42a): never downloaded twice
        old = old or await db[STORY_IMAGES].find_one({"source": e["source"], "kind": "real"}, {"_id": 0}, sort=[("fetched_at", -1)])
        if old:
            rec = {k: v for k, v in old.items() if k not in ("live", "n", "caption", "fetched_at", "college_id", "story")}
        else:
            try:
                got = resolve(e)
            except Exception as ex:  # network / format: the picture is simply not used
                got = {"drop": f"photo laa nahi paaye ({type(ex).__name__})."}
            if "drop" in got:
                dropped.append({"source": e["source"], "reason": got["drop"]})
                continue
            if not FREE_DECLARED.match(got["license"].strip()) and not pp.FREE.match(got["license"].strip()):
                dropped.append({"source": e["source"], "reason": f"licence '{got['license']}' free nahi."})
                continue
            try:
                made = pp.make(got["bytes"])
                # the same bytes already stored for THIS college are reused; another college's copy never is (Phase 43b:
                # a pilot photo must not live in a TEST college's folder that 43c's fixture removal may clean up)
                same = await db[STORY_IMAGES].find_one({"sha": made["sha"], "college_id": cid, "key_full": {"$regex": f"^{re.escape(storage.PREFIX + cid)}/"}}, {"_id": 0, "key_full": 1, "key_thumb": 1, "key_mid": 1, "bytes_full": 1, "bytes_thumb": 1,
                                                                             "bytes_mid": 1, "width": 1, "height": 1, "preview": 1, "sha": 1})
                stored = same if same and same.get("key_mid") else pp._store(f"{cid}/story-{key}", made)
            except Exception as ex:
                dropped.append({"source": e["source"], "reason": f"photo kholi nahi ja saki ({type(ex).__name__})."})
                continue
            rec = {**stored, "colour": colour(stored["preview"]), "kind": "real", "source": e["source"], "title": got["title"], "author": got["author"],
                   "license": got["license"], "license_url": got["license_url"], "source_page": got["source_page"]}
        if rec["sha"] in shas:
            dropped.append({"source": e["source"], "reason": "yahi photo is story mein pehle se hai."})
            continue
        shas.add(rec["sha"])
        recs.append({**rec, "caption": e["caption"]})
    await db[STORY_IMAGES].update_many({"college_id": cid, "story": key, "live": True}, {"$set": {"live": False}})  # kept, never deleted
    for n, r in enumerate(recs):
        await db[STORY_IMAGES].insert_one({**r, "college_id": cid, "story": key, "n": n, "live": True, "fetched_at": now})
    return {"kept": len(recs), "dropped": dropped, "status": "published"}


def needs_pictures(key: str, kept: int) -> bool:
    return key in PICTURE_LED and kept < PICS_NEED
