"""Phase 31b (REQ-810..814): college pictures. Command line, resumable:

    cd /app/backend && python -m features.colleges.pictures --drawings                 # once: our 11 section-theme drawings
    cd /app/backend && python -m features.colleges.pictures iit-bombay nit-trichy ...   # fetch for these colleges
    cd /app/backend && python -m features.colleges.pictures --all                       # every college (skips finished ones)
    add --refresh to fetch a college again (the old records are kept, live: false; nothing is deleted)

Real photos come from Wikimedia Commons (MediaWiki API, File namespace): free licences only (CC0, public domain, CC BY,
CC BY-SA; never NC / ND / unknown), with the author, licence, licence link and source page kept as the credit. Logos,
maps, documents, people and animals are skipped; campus / building / landscape photos >= 1200 px wide are preferred.
Each picture is downloaded once, made into WebP (full 1080 px <= 150 KB, thumb 360 px <= 25 KB, a tiny inline preview)
and stored in Emergent Object Storage. Slots without a real photo get a representative photo of another college of the
same type ("Representative photo, not this campus", its own credit), else one of our drawings (never a real campus).
Rejected photos (by eye) are listed in data/colleges/pictures_review.json and never used."""
import asyncio
import base64
import datetime as dt
import hashlib
import html
import io
import json
import re
import sys
import time

import requests
from PIL import Image

from features.colleges import storage
from features.colleges.check import SECTIONS
from features.colleges.importer import COLLEGES

API = "https://commons.wikimedia.org/w/api.php"
UA = "WitCardsCollegePictures/1.0 (Wit Cards study app; one-time fetch, low rate; contact support@witcards.app)"
SLOTS = ["hero"] + SECTIONS
IMAGES, DRAWINGS = "college_images", "college_drawings"
REVIEW = storage.__file__.replace("features/colleges/storage.py", "data/colleges/pictures_review.json")
DRAW_SRC = storage.__file__.replace("features/colleges/storage.py", "data/colleges/drawings/sources.json")
FULL_W, THUMB_W, FULL_MAX, THUMB_MAX, PREVIEW_MAX = 1080, 360, 150_000, 25_000, 2_000
MID_W, MID_MAX = 720, 70_000  # Phase 39b (Q-388): the story viewer's photo pages on phones
REPRESENTATIVE = "Representative photo, not this campus"
SKIP = re.compile(r"logo|emblem|seal|crest|coat of arms|\bmap\b|locator|plan\b|diagram|chart|graph|\.svg|\.pdf|\.djvu|\.gif|\.tif|document|certificate|letter|"
                  r"signature|stamp|portrait|selfie|people|students|crowd|group photo|team|ceremony|convocation|professor|director|minister|"
                  r"award|lecture|talk|speech|meeting|python|snake|bird|butterfly|moth|insect|spider|monkey|dog|cat\b|deer|frog|lizard|flower|"
                  r"fungus|leaf|bees?\b|koel|kingfisher|sparrow|members|organi[sz]ational structure|chapter\b|screenshot|poster|banner|ticket|book cover|newspaper|\bid card", re.I)
FREE = re.compile(r"^(cc0|pd([-\s].*)?|public ?domain|cc[-\s]by([-\s]sa)?([-\s][\d.]+.*)?)$", re.I)
S = requests.Session()
S.headers["User-Agent"] = UA
_last = [0.0]


def _api(**params) -> dict:
    wait = 1.0 - (time.time() - _last[0])  # polite: at most one request a second
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.time()
    r = S.get(API, params={"format": "json", "formatversion": 2, **params}, timeout=60)
    r.raise_for_status()
    return r.json()


def _plain(v: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", v or "")).strip()


def licence(meta: dict):
    """-> (short name, licence URL) for a free licence, else None. NC / ND / non-free / unknown are refused."""
    short = _plain(meta.get("LicenseShortName", {}).get("value", ""))
    code = _plain(meta.get("License", {}).get("value", "")) or short
    if meta.get("NonFree", {}).get("value") or re.search(r"\bnc\b|-nc|\bnd\b|-nd|non-?commercial|no ?deriv", f"{short} {code}", re.I):
        return None
    if not (FREE.match(code.strip()) or FREE.match(short.strip())):
        return None
    url = _plain(meta.get("LicenseUrl", {}).get("value", ""))
    if not url:
        url = "https://creativecommons.org/publicdomain/zero/1.0/" if "cc0" in code.lower() else "https://creativecommons.org/publicdomain/mark/1.0/"
    return short or code, url


def _full_key(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower().replace("&", "and"))


def _categories(c: dict) -> list:
    """The college's own Commons category (its whole name must match), plus its sub-categories one level down."""
    want = {_full_key(c["name"]), _full_key(c["short"]), _full_key(re.split(r"-(?=[A-Z][a-z])", c["name"])[0])}
    cats = [f"Category:{c['commons_category']}"] if c.get("commons_category") else []  # Phase 47: Wikidata P373 = the college's own category
    for q in dict.fromkeys([c["name"], c["short"], re.sub(r"\b([A-Z])\.? (?=[A-Z]\b)", r"\1", c["name"])]):
        for h in _api(action="query", list="search", srnamespace=14, srsearch=q, srlimit=8)["query"]["search"]:
            if _full_key(h["title"].removeprefix("Category:")) in want and h["title"] not in cats:
                cats.append(h["title"])
        if cats:
            break
    for cat in list(cats):
        subs = _api(action="query", list="categorymembers", cmtitle=cat, cmtype="subcat", cmlimit=30)["query"]["categorymembers"]
        cats += [x["title"] for x in subs if not SKIP.search(x["title"]) and not re.search(r"people|alumni|faculty|students|events|festival|video|audio|logos?", x["title"], re.I)]
    return cats


def _candidates(c: dict, reject: set, min_width: int = 800) -> list:
    """Free-licence campus photos of this college, best first (Phase 42b: the research Commons finder asks min_width 1200)."""
    params = dict(action="query", prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=1600,
                  iiextmetadatafilter="LicenseShortName|License|LicenseUrl|Artist|Credit|ImageDescription|ObjectName|Categories|NonFree")
    pages = []
    if c.get("p18"):  # Phase 47 (CTO): the Wikidata item's own main image, a trusted (curated) candidate, ranked first
        pages += [(p, 10, "", True) for p in _api(titles=f"File:{c['p18']}", **params).get("query", {}).get("pages", [])]
    own = f"Category:{c['commons_category']}" if c.get("commons_category") else None
    for cat in _categories(c):
        pages += [(p, 8 if cat == own else 6, cat) for p in _api(generator="categorymembers", gcmtitle=cat, gcmtype="file", gcmlimit=60, **params).get("query", {}).get("pages", [])]
    for q in (f'"{c["short"]}" campus', f'"{c["name"]}"'):
        pages += [(p, 0) for p in _api(generator="search", gsrnamespace=6, gsrsearch=q, gsrlimit=30, **params).get("query", {}).get("pages", [])]
    keys = [w for w in re.findall(r"[a-z]{3,}", f"{c['short']} {c['name']} {c['city']}".lower()) if w not in {"and", "the", "of", "institute", "college", "technology", "engineering"}]
    out, seen = [], set()
    for p, bonus, *in_cat in pages:
        trusted = len(in_cat) > 1 and in_cat[1] is True
        in_cat = in_cat[:1]  # Phase 43a: the category a file was found in (the photo picker's sub-place)
        ii = (p.get("imageinfo") or [None])[0]
        if not ii or p["title"] in seen or p["title"] in reject:
            continue
        seen.add(p["title"])
        m = ii.get("extmetadata", {})
        text = " ".join([p["title"], _plain(m.get("ImageDescription", {}).get("value", "")), _plain(m.get("Categories", {}).get("value", ""))])
        if ii.get("mime") not in ("image/jpeg", "image/png") or ii.get("width", 0) < min_width or SKIP.search(text):
            continue
        lic, author = licence(m), _plain(m.get("Artist", {}).get("value", ""))
        if not lic or not author:
            continue
        hits = sum(w in text.lower() for w in keys)
        if not bonus and hits < 2:  # a search hit must clearly name this college
            continue
        score = bonus + hits + min(ii["width"], 4000) / 2000 + (1 if re.search(r"campus|building|gate|hall|hostel|library|lake|main|view|aerial", text, re.I) else 0)
        out.append({"title": p["title"], "score": score, "url": ii.get("thumburl") or ii["url"], "page": ii.get("descriptionurl"), "license": lic[0],
                    "license_url": lic[1], "author": author[:200], "width": ii["width"], "height": ii.get("height"), "found_in": "category" if bonus else "search", "in_category": in_cat[0] if in_cat else None,
                    "categories": _plain(m.get("Categories", {}).get("value", ""))[:300], **({"trusted": "wikidata P18"} if trusted else {}),
                    "caption": re.sub(r"\.(jpe?g|png)$", "", p["title"].removeprefix("File:"), flags=re.I).replace("_", " ")[:140]})
    return sorted(out, key=lambda x: -x["score"])


def _webp(img: Image.Image, width: int, limit: int) -> bytes:
    """WebP at `width` (tall pictures are cut to 4:5 around the middle), the best quality under `limit`."""
    im = img.copy()
    if im.height > im.width * 1.25:
        h = round(im.width * 1.25)
        top = (im.height - h) // 2
        im = im.crop((0, top, im.width, top + h))
    w = width
    while w >= width * 0.6:
        x = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width > w else im
        for q in (82, 74, 66, 58, 50, 42, 34):
            buf = io.BytesIO()
            x.save(buf, "WEBP", quality=q, method=6)
            if buf.tell() <= limit:
                return buf.getvalue()
        w = round(w * 0.85)
    raise ValueError("could not compress under the limit")


def make(data: bytes) -> dict:
    """One downloaded picture -> full / thumb WebP and the tiny inline preview."""
    img = Image.open(io.BytesIO(data)).convert("RGB")
    full, thumb, mid = _webp(img, FULL_W, FULL_MAX), _webp(img, THUMB_W, THUMB_MAX), _webp(img, MID_W, MID_MAX)
    tiny = _webp(img, 24, PREVIEW_MAX)
    w, h = Image.open(io.BytesIO(full)).size
    return {"full": full, "thumb": thumb, "mid": mid, "preview": "data:image/webp;base64," + base64.b64encode(tiny).decode(), "width": w,
            "height": h, "sha": hashlib.sha256(data).hexdigest()}


def _store(prefix: str, pic: dict) -> dict:
    keys = {}
    for k in ("full", "thumb", "mid"):
        if k in pic:
            keys[k] = storage.put(f"{storage.PREFIX}{prefix}-{pic['sha'][:12]}-{k}.webp", pic[k])
    return {"key_full": keys["full"], "key_thumb": keys["thumb"], "bytes_full": len(pic["full"]), "bytes_thumb": len(pic["thumb"]),
            **({"key_mid": keys["mid"], "bytes_mid": len(pic["mid"])} if "mid" in keys else {}),
            "width": pic["width"], "height": pic["height"], "preview": pic["preview"], "sha": pic["sha"]}


def _download(url: str) -> bytes:
    time.sleep(0.5)
    r = S.get(url, timeout=120)
    r.raise_for_status()
    return r.content


async def drawings(db) -> int:
    src = json.load(open(DRAW_SRC))["drawings"]
    n = 0
    for theme, url in src.items():
        if await db[DRAWINGS].find_one({"theme": theme, "live": True}):
            continue
        rec = _store(f"drawings/{theme}", make(_download(url)))
        await db[DRAWINGS].insert_one({**rec, "theme": theme, "kind": "drawing", "caption": "Illustration", "author": "Wit Cards",
                                       "license": "Wit Cards illustration", "license_url": None, "source_page": None, "live": True,
                                       "made_at": dt.datetime.now(dt.timezone.utc).isoformat()})
        n += 1
    return n


async def fetch(db, cid: str, refresh=False, pool=None) -> dict:
    """Fill the 11 slots of one college. Resumable: a college whose 11 slots are live is skipped unless refresh."""
    c = await db[COLLEGES].find_one({"id": cid}, {"_id": 0})
    if not c:
        raise SystemExit(f"{cid}: no such college")
    live = await db[IMAGES].count_documents({"college_id": cid, "live": True})
    if live >= len(SLOTS) and not refresh:
        return {"college": cid, "skipped": "already has all 11 pictures"}
    review = json.load(open(REVIEW)) if __import__("os").path.exists(REVIEW) else {}
    reject = set(review.get("reject", {}))
    real = _candidates(c, reject)
    hero = review.get("hero", {}).get(cid)
    real = sorted(real, key=lambda x: x["title"] != hero)[:len(SLOTS)]  # the by-eye hero first, then by relevance
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    recs, used = [], set()
    for slot, cand in zip(SLOTS, real):
        rec = _store(f"{cid}/{slot}", make(_download(cand["url"])))
        if rec["sha"] in used:
            continue
        used.add(rec["sha"])
        recs.append({**rec, "slot": slot, "kind": "real", "title": cand["title"], "author": cand["author"], "license": cand["license"],
                     "license_url": cand["license_url"], "source_page": cand["page"], "caption": cand["caption"]})
    free = [s for s in SLOTS if s not in {r["slot"] for r in recs}]
    # Representative: real photos already stored for other colleges of the same type (never passed off as this one).
    if free:
        async for o in db[IMAGES].find({"live": True, "kind": "real", "college_id": {"$ne": cid}, "type": c["type"]}, {"_id": 0}):
            if not free:
                break
            if o["sha"] in used:
                continue
            used.add(o["sha"])
            recs.append({**{k: o[k] for k in ("key_full", "key_thumb", "bytes_full", "bytes_thumb", "width", "height", "preview", "sha", "title",
                                                "author", "license", "license_url", "source_page")},
                         "slot": free.pop(0), "kind": "representative", "of_college": o["college_id"],
                         "caption": f"{REPRESENTATIVE} ({o.get('college_short', o['college_id'])})"})
    for slot in free:  # else our own drawing for that section's theme
        d = await db[DRAWINGS].find_one({"theme": slot, "live": True}, {"_id": 0})
        if d:
            recs.append({**{k: d[k] for k in ("key_full", "key_thumb", "bytes_full", "bytes_thumb", "width", "height", "preview", "sha", "author", "license", "caption")},
                         "slot": slot, "kind": "drawing", "title": f"Wit Cards drawing: {slot}", "license_url": None, "source_page": None})
    await db[IMAGES].update_many({"college_id": cid, "live": True}, {"$set": {"live": False}})  # kept, never deleted
    for r in recs:
        await db[IMAGES].insert_one({**r, "college_id": cid, "college_short": c["short"], "type": c["type"], "live": True, "fetched_at": now})
    kinds = [r["kind"] for r in recs]
    return {"college": cid, "real": kinds.count("real"), "representative": kinds.count("representative"), "drawing": kinds.count("drawing")}


async def main(argv: list) -> int:
    from core.db import get_db
    db = get_db()
    await db[IMAGES].create_index([("college_id", 1), ("slot", 1), ("live", 1)], name="college_slot_live")
    if "--drawings" in argv:
        print("drawings stored:", await drawings(db))
    ids = [a for a in argv if not a.startswith("--")]
    if "--all" in argv:
        ids = [c["id"] async for c in db[COLLEGES].find({}, {"id": 1})]
    for cid in ids:
        print(await fetch(db, cid, refresh="--refresh" in argv))
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))
