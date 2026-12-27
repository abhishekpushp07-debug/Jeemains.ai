"""Phase 31 (REQ-804): the Colleges read API, isolated from the rest of the app (nothing else imports it).
GET /api/colleges/index  a tiny search index of every college (ETag + cache; 304 on a repeat).
GET /api/colleges/{id}   one college: its base row and all 10 sections with their status ("published" / "coming soon"),
                         sources and last update. Cut offs always come from our Rank data where we have it; COMEDK
                         colleges get their official fees from our data when the owner's file has none.
Phase 39a (REQ-939): `?stream=engineering|medical` on the index (engineering is the default, so today's callers get the
same answer), and the college carries `format: "college.v2"` and its 12 `stories` in order: the owner's v2 story, else
the live v1 section read as a story (from_v1), else "coming soon". `sections` stays exactly as before.
Phase 42a (REQ-1012): GET /api/colleges/{id} stays the whole page, exactly as before (installed app builds read it).
GET /api/colleges/{id}?cover=1 is the light cover the new app reads: head, hero, sources, the 12 stories as stubs (status,
tab count for college.v3, the ring photo and only the quick facts the cover / Compare read) under 8 KB gzip;
GET /api/colleges/{id}/section/{key} is one whole story (a college.v3 story's photo tabs carry their picture)."""
import base64
import hashlib
import io
import asyncio
import json
import re
from collections import Counter
from pathlib import Path
from functools import lru_cache

import time
from typing import Optional

from core.pregzip import gz, wants_gzip
from fastapi import APIRouter, Header, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field
from fastapi.concurrency import run_in_threadpool
from PIL import Image

from core.db import get_db
from features.colleges.base import TYPES
from features.colleges.check import SECTIONS
from features.colleges.cutoffs import comedk_fees, cutoffs
from features.colleges.importer import COLLEGES, SECTIONS_COLL, STORIES_COLL
from features.colleges import photos
from features.colleges import medical_present  # noqa: E402  Phase 50
from features.colleges import mode, v2, v3
from features.colleges.story_pictures import STORY_IMAGES, THEME
from features.accounts.merge import register
from features.colleges import storage
from features.rapid.router import player
from features.colleges.pictures import IMAGES
from features.colleges.updates_feed import feed as updates_feed

router = APIRouter(prefix="/colleges", tags=["colleges"])
HEAD = {"_id": 0, "id": 1, "name": 1, "short": 1, "city": 1, "state": 1, "type": 1, "exams": 1}


IMG = "/api/colleges/img/"
YEAR = 31536000  # picture keys never change: cache them for a year (immutable)

# ---------- Phase 32 search: short forms students type (built with the index; tiny: a few letters per college) ----------
_STOP = {"of", "and", "the", "for", "in", "at"}
ALIASES = {  # well-known forms: each belongs to that college only (initials alone would be shared, e.g. IIT Bhilai "iitb")
    "iit-bombay": ["iitb"], "iit-delhi": ["iitd"], "iit-madras": ["iitm"], "iit-kanpur": ["iitk"], "iit-kharagpur": ["iitkgp"],
    "iit-roorkee": ["iitr"], "iit-guwahati": ["iitg"], "iit-hyderabad": ["iith"], "iit-gandhinagar": ["iitgn"], "iit-ropar": ["iitrpr"],
    "iit-bhu-varanasi": ["iitbhu", "bhu"], "iit-ism-dhanbad": ["iitism", "ism"], "nit-trichy": ["nitt"], "nit-warangal": ["nitw"],
    "nit-calicut": ["nitc"], "nit-rourkela": ["nitr"], "nit-surathkal": ["nitk"], "iiit-allahabad": ["iiita"], "iiit-delhi": ["iiitd"],
    "mnnit-allahabad": ["mnnit"], "mnit-jaipur": ["mnit"], "vnit-nagpur": ["vnit"], "bits-pilani": ["bits"],
}
# Phase 43b (REQ-1072): well-known forms that may ALSO be another college's own initials (Vemana Institute of Technology
# keeps its "vit"; Q-425: no non-pilot row changes). Not in _KNOWN; search puts the 200-list college first on a tie.
SHARED = {"vellore-institute-of-technology-vellore": ["vit", "vitvellore"],
          # Phase 44 (REQ-1098): the batch's well-known short forms
          "s-r-m-institute-of-science-and-technology-chennai": ["srm", "srmist", "srmchennai"], "siksha-o-anusandhan-bhubaneswar": ["soa", "soauniversity"],
          # Phase 45 (engineering 26-50)
          "koneru-lakshmaiah-education-foundation-university-k-l-colleg": ["kl", "klu", "kluniversity", "klef", "kluniversityvijayawada"],
          "international-institute-of-information-technology-hyderabad": ["iiithyderabad", "iiith"], "institute-of-chemical-technology-mumbai": ["ict", "ictmumbai", "udct"],
          "thapar-institute-of-engineering-and-technology": ["thapar", "tiet", "thaparuniversity"],
          # Phase 46 (engineering 51-75)
          "manipal-institute-of-technology-manipal": ["mitmanipal", "manipalinstituteoftechnology"], "indian-institute-of-space-science-and-technology-thiruvanant": ["iist"],
          "international-institute-of-information-technology-bangalore": ["iiitb", "iiitbangalore", "iiitbengaluru"], "nsut-delhi": ["nsit"],
          "university-of-hyderabad": ["uoh", "hcu", "hyderabadcentraluniversity"],
          # Phase 47 (engineering 76-100)
          "christ-university-bengaluru": ["christ", "christuniversity"], "sliet-longowal": ["sliet"], "vignan-s-foundation-for-science-technology-and-research": ["vignan", "vfstr"],
          "manit-bhopal": ["manit", "nitbhopal"], "jain-university-bangalore": ["jain", "jainuniversity"], "nit-kurukshetra": ["nitkkr"], "nit-raipur": ["nitrr"],
          "coep-technological-university-pune": ["coep"], "defence-institute-of-advanced-technology-pune": ["diat"], "panjab-university-chandigarh": ["panjabuniversity"],
          "jawaharlal-nehru-technological-university-hyderabad": ["jntuh", "jntu"], "c-v-raman-global-university-odisha": ["cgu", "cvraman"],
          "iiitm-gwalior": ["abviiitm", "iiitmgwalior"], "pandit-deendayal-energy-university-gandhinagar": ["pdeu", "pdpu"],
          "sri-krishna-college-of-engineering-and-technology-coimbatore": ["skcet"],
          "presidency-university": ["pu"],  # Phase 47: Panjab University (new) shares the initials; Presidency keeps its alias (non-batch unchanged)
          "chanakya-university": ["cu"],  # Phase 45: Chandigarh University (new) shares the initials; Chanakya keeps its alias (non-batch unchanged)
          "anna-university-chennai": ["annauniversity", "annauniv"], "amrita-vishwa-vidyapeetham-coimbatore": ["amrita", "amritacoimbatore"]}
# Phase 42c (REQ-1030): well-known medical forms, matched by name + city (medical ids are made when their pages come)
NAMED = [(r"^All India Institute of Medical Sciences,? (New )?Delhi|^AIIMS,? (New )?Delhi", ["aiimsdelhi", "aiimsnewdelhi", "aiims"]),
         (r"^Christian Medical College.*Vellore", ["cmcvellore", "cmc"]), (r"^King George'?s Medical University", ["kgmu"]),
         (r"^Maulana Azad Medical College", ["mamc"]), (r"^Jawaharlal Institute of Post ?graduate Medical Education.*Puducherry", ["jipmer"]),
         (r"^Post Graduate Institute of Medical Education and Research", ["pgimer", "pgi"]), (r"^Armed Forces Medical College", ["afmc"]),
         (r"^Lady Hardinge Medical College", ["lhmc"]), (r"^Seth G\.?S\.? Medical College", ["gsmc", "kem"]),
         (r"^Kasturba Medical College.*Manipal", ["kmcmanipal", "kmc"]), (r"^Sanjay Gandhi Post ?graduate Institute", ["sgpgi"]),
         (r"^Madras Medical College", ["mmc", "mmcchennai"]),  # Phase 43b (REQ-1072)
         # Phase 48 (medical 1-25, NEET names)
         (r"^King George.s Medical University", ["kgmu"]), (r"^Banaras Hindu University", ["imsbhu", "bhumedical"]),
         (r"^National Institute of Mental Health", ["nimhans"]), (r"^Sree Chitra Tirunal", ["sctimst", "sreechitra"]),
         (r"^Vardhman Mahavir Medical College", ["vmmc", "safdarjung"]), (r"^Institute of Post Graduate Medical Education.*Kolkata", ["ipgmer", "sskm"]),
         (r"^Datta Meghe Institute", ["dmiher", "dattameghe"]), (r"^Sri Ramachandra Institute", ["sriher", "sriramachandra"]),
         (r"^Dr\.? D\.? ?Y\.? Patil Vidyapeeth", ["dypatil", "dpu"])]
_KNOWN = {a for v in ALIASES.values() for a in v} | {a for _, v in NAMED for a in v}
_GENERIC = {"iit", "nit", "iiit", "gfti", "bits"}  # a bare type would put one college on top of all its kind


def initials(s: str) -> str:
    """"R V College of Engineering" → "rvce", "BMS College of Engineering-Basavanagudi, Bengaluru" → "bmsce",
    "IIT Bombay" → "iitb", "National Institute of Technology Karnataka, Surathkal" → "nitk". A short all-caps word
    (IIT, BMS, BHU) counts whole. Pass the name without its "-place" tail (see aliases)."""
    out = ""
    for w in re.findall(r"[A-Za-z]+", s):
        if w.lower() not in _STOP:
            out += w.lower() if w.isupper() and len(w) <= 6 else w[0].lower()
    return out


def derived(c: dict) -> list:
    joined = re.sub(r"[^a-z0-9]", "", c["short"].lower())
    name = re.split(r"(?<=\S)-", c["name"])[0]  # COMEDK names end "-Basavanagudi, Bengaluru"
    out = []
    for a in [initials(c["short"]), initials(name), initials(name.split(",")[0])]:
        if len(a) >= 2 and a != joined and a not in _GENERIC and a not in _KNOWN and a not in out:
            out.append(a)
    return out


def list_order(stream: str) -> dict:
    """id -> position in data/colleges/lists/<stream>_top200.json, for certainly matched entries, and (Phase 43b,
    REQ-1073) "new" entries whose college now exists under the list's own id (a pilot import)."""
    f = Path(__file__).resolve().parents[2] / "data" / "colleges" / "lists" / f"{stream}_top200.json"
    if not f.exists():
        return {}
    return {c.get("public_id") or c["id"]: c["pos"] for c in json.loads(f.read_text())["colleges"] if c.get("match") in ("matched", "new") and c.get("id")}  # Phase 45: public_id = the imported college's id when it differs (a > 60-letter name's short)


def aliases(rows: list) -> dict:
    """id → its search aliases: its own initials when no other college shares them (RVCE, BMSCE, DTU), plus ALIASES."""
    mine = {c["id"]: [a for a in derived(c) if a not in SHARED.get(c["id"], [])] for c in rows}  # a SHARED form is not counted twice
    n = Counter(a for v in mine.values() for a in v)
    named = {c["id"]: [a for pat, al in NAMED if re.search(pat, f"{c['name']} {c.get('city', '')}", re.I) for a in al] for c in rows}
    return {i: [a for a in v if n[a] == 1] + ALIASES.get(i, []) + named[i] + SHARED.get(i, []) for i, v in mine.items()}


@lru_cache(maxsize=2048)
def _colour(preview: str) -> str:
    """The picture's average colour (#rrggbb) from its tiny preview: the index's placeholder, so the index stays tiny."""
    im = Image.open(io.BytesIO(base64.b64decode(preview.split(",", 1)[1]))).convert("RGB").resize((1, 1))
    return "#%02x%02x%02x" % im.getpixel((0, 0))


def picture(r: dict) -> dict:
    """A picture for the API: thumb + full URL (our backend), preview, size, kind, caption and the credit line's parts."""
    return {"kind": r["kind"], "thumb": IMG + r["key_thumb"].removeprefix(storage.PREFIX), "full": IMG + r["key_full"].removeprefix(storage.PREFIX),
            **({"mid": IMG + r["key_mid"].removeprefix(storage.PREFIX)} if r.get("key_mid") else {}),
            "preview": r["preview"], "colour": _colour(r["preview"]), "width": r["width"], "height": r["height"], "caption": r["caption"],
            "credit": None if r["kind"] == "drawing" else {"title": r["title"], "author": r["author"], "license": r["license"],
                                                           "license_url": r["license_url"], "source_page": r["source_page"]},
            **({"of_college": r["of_college"]} if r["kind"] == "representative" else {})}


async def build_index(db, stream: str = "engineering") -> list:
    heroes = {r["college_id"]: r async for r in db[IMAGES].find({"slot": "hero", "live": True}, {"_id": 0, "college_id": 1, "key_thumb": 1, "preview": 1})}
    if stream == "medical":  # Phase 51 (iteration_67): a medical hero is its first Campus photo; the row carries it, so the page paints it at once
        async for r in db[STORY_IMAGES].find({"story": "campus", "live": True}, {"_id": 0, "college_id": 1, "key_thumb": 1, "preview": 1, "n": 1}).sort("n", 1):
            heroes.setdefault(r["college_id"], r)
    live, told = {}, {}
    async for s in db[SECTIONS_COLL].find({"live": True}, {"_id": 0, "college_id": 1, "section": 1, "data.NIRF": 1}):
        live.setdefault(s["college_id"], {})[s["section"]] = s.get("data", {})
    async for s in db[STORIES_COLL].find({"live": True, "data.applicable": {"$ne": False}}, {"_id": 0, "college_id": 1, "story": 1, "data.items": 1, "data.tabs.rows": 1, "data.tabs.kind": 1, "data.quick.items": 1}):
        told.setdefault(s["college_id"], {})[s["story"]] = s.get("data", {})
    out = []
    async for c in db[COLLEGES].find({"stream": "medical"} if stream == "medical" else {"stream": {"$ne": "medical"}}, HEAD):
        secs, st = live.get(c["id"], {}), told.get(c["id"], {})
        nirf = secs.get("rankings", {}).get("NIRF", {}).get("rank")
        v3rows = [r for t in st.get("rankings", {}).get("tabs", []) if t.get("kind") == "ranks" for r in t.get("rows", [])]  # Phase 42c: college.v3
        best = None
        v2e = st.get("rankings", {}).get("quick", {}).get("items", [])  # Phase 57: an engineering v2 Rankings keeps its NIRF rows in quick
        for r in st.get("rankings", {}).get("items", []) + v3rows + v2e:  # a v2 / v3 rankings story wins
            if r.get("type") == v2.NIRF[stream] and (best is None or (r.get("year") or 0) >= (best.get("year") or 0)):
                best = r  # Phase 43b: the newest year's rank (a v3 story has NIRF 2025, 2024, 2023)
        if best:
            nirf = best.get("rank")
        h = heroes.get(c["id"])
        ok = isinstance(nirf, (int, str)) and nirf not in ("Not available", "Not ranked")
        yr = {"nirf_year": best["year"]} if stream == "medical" and ok and best and best.get("year") else {}  # Phase 54 polish: the NEET rail says which year
        out.append({**c, "nirf": nirf if ok else None, **yr, "has_content": bool(secs) or bool(st),
                    **({"hero_thumb": IMG + h["key_thumb"].removeprefix(storage.PREFIX), "preview": _colour(h["preview"])} if h else {})})
    pos = list_order(stream)
    for c in out:
        if c["id"] in pos:  # Phase 42c (REQ-1028): the 200-list's order, for the Top rail
            c["list_pos"] = pos[c["id"]]
    al = await asyncio.to_thread(aliases, out)  # Phase 102 p2 (P3): ~400 regex searches, off the event loop (same result)
    for c in out:
        c["aliases"] = al[c["id"]]
    if stream == "medical":  # Phase 53: a city's spelling variants for search ('BJ Ahmedabad' finds 'Ahmadabad'); medical rows only
        from features.colleges.research import gazetteer
        for c in out:
            c["city_alt"] = list(gazetteer.variants(c.get("city") or ""))
    order = TYPES if stream != "medical" else v2.TYPES["medical"]
    out.sort(key=lambda c: (order.index(c["type"]) if c["type"] in order else 99, c["short"].lower()))
    return out


# Phase 102 (load test at 0.25 CPU: the index was rebuilt from 5 collection scans on EVERY request, p50 4.5 s at 100
# students): the built body is kept for 60 s (the app already caches it 300 s by ETag), one rebuild at a time per stream.
_INDEX: dict = {}
_INDEX_LOCK: dict = {}
INDEX_TTL = 60.0


HERO_FIELDS = ("hero", "hero_thumb", "preview")  # Phase 108 (REQ-10806): v=2 builds show names only and skip these


async def _index_body(stream: str, v: int = 1) -> tuple:
    stream_key = (get_db().name, stream, v)
    hit = _INDEX.get(stream_key)
    if hit and time.monotonic() - hit[2] < INDEX_TTL:
        return hit[0], hit[1]
    lock = _INDEX_LOCK.setdefault(stream_key, asyncio.Lock())
    if hit and lock.locked():
        return hit[0], hit[1]  # a rebuild is running: the previous body meanwhile
    async with lock:
        hit = _INDEX.get(stream_key)
        if hit and time.monotonic() - hit[2] < INDEX_TTL:
            return hit[0], hit[1]
        from core.overload import DB_DOWN
        try:
            rows = await build_index(get_db(), stream)
        except DB_DOWN:  # P118 REQ-11804: Mongo unreachable -> keep serving the previous list
            if hit:
                return hit[0], hit[1]
            raise
        if stream == "medical":  # Phase 51: "King George`s" -> "King George’s" (medical only; engineering frozen)
            rows = [medical_present.fix_names(r) for r in rows]
        if mode.production():  # Phase 43c (REQ-1084): no test-marked row reaches students
            rows = [r for r in rows if not mode.is_test(r["id"])]
        if v >= 2:  # Phase 108: names-only builds; v=1 (installed older builds) keep the photo fields
            rows = [{k: x for k, x in r.items() if k not in HERO_FIELDS} for r in rows]
        def pack():  # off the event loop: ~115 KB of JSON, its hash and its gzip (loop-lag probe, 0.25 CPU)
            b = json.dumps({"v": v, "count": len(rows), "colleges": rows}, ensure_ascii=False, separators=(",", ":")).encode()
            t = '"' + hashlib.sha1(b).hexdigest()[:20] + '"'
            gz(t, b)
            return b, t
        body, tag = await asyncio.to_thread(pack)
        _INDEX[stream_key] = (body, tag, time.monotonic())
        return body, tag


@router.get("/index")
async def index(request: Request, stream: str = Query("engineering", pattern="^(engineering|medical)$"), v: int = Query(1, ge=1, le=2)):
    body, tag = await _index_body(stream, v)
    head = {"ETag": tag, "Cache-Control": "public, max-age=300"}
    inm = request.headers.get("if-none-match") or ""
    if tag in [t.strip().removeprefix("W/") for t in inm.split(",")]:  # Phase 102: weak tags and tag lists match too
        return Response(status_code=304, headers=head)
    if wants_gzip(request.headers.get("accept-encoding")):  # Phase 102: gzipped once per ETag
        return Response(gz(tag, body), media_type="application/json", headers={**head, "Content-Encoding": "gzip", "Vary": "Accept-Encoding"})
    return Response(body, media_type="application/json", headers=head)


# ---------- Phase 32 (REQ-822): the student's one primary Dream college (account; a guest's on the device, merged once) ----------
DREAM = "college_dream"


class DreamIn(BaseModel):
    college_id: Optional[str] = Field(None, max_length=80)  # None = no dream
    at: int = Field(..., ge=0)  # the phone's time of the change (ms): the newest change wins


async def _dream_view(db, doc) -> dict:
    if not doc or not doc.get("college_id"):
        return {"college_id": None, "at": (doc or {}).get("at", 0), "college": None}
    c = await db[COLLEGES].find_one({"id": doc["college_id"]}, HEAD)
    h = await db[IMAGES].find_one({"college_id": doc["college_id"], "slot": "hero", "live": True}, {"_id": 0})
    # Phase 39b: a v2 college with no base hero shows its first Campus story photo (as its cover does)
    h = h or await db[STORY_IMAGES].find_one({"college_id": doc["college_id"], "story": "campus", "live": True}, {"_id": 0}, sort=[("n", 1)])
    return {"college_id": doc["college_id"], "at": doc["at"], "college": c and {**c, "hero": picture(h) if h else None}}


@router.get("/dream/me")
async def get_dream(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    db = get_db()
    return await _dream_view(db, await db[DREAM].find_one({"_id": await player(authorization, x_guest_id)}))


@router.put("/dream/me")
async def put_dream(body: DreamIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid, db = await player(authorization, x_guest_id), get_db()
    if body.at > (time.time() + 86400) * 1000:
        raise HTTPException(422, "Phone ki ghadi theek karo.")
    if body.college_id and (mode.hidden(body.college_id) or not await db[COLLEGES].find_one({"id": body.college_id}, {"_id": 1})):
        raise HTTPException(404, "Ye college hamari list mein nahi mila.")
    doc = {"college_id": body.college_id, "at": body.at, "ts": time.time()}
    res = await db[DREAM].update_one({"_id": uid, "at": {"$lt": body.at}}, {"$set": doc})
    if not res.matched_count and not await db[DREAM].find_one({"_id": uid}, {"_id": 1}):
        try:
            await db[DREAM].insert_one({"_id": uid, **doc})
        except Exception:  # a racing save got there first
            pass
    return await _dream_view(db, await db[DREAM].find_one({"_id": uid}))


async def merge_dream(db, account: dict, guest_id: str, payload: dict) -> dict:
    """Once, on sign-up / first sign-in from a guest phone: the guest's dream becomes the account's unless the account's is newer."""
    g = await db[DREAM].find_one({"_id": f"g:{guest_id}"})
    if not g or not g.get("college_id"):
        return {"college_dream": "none"}
    uid = f"a:{account['_id']}"
    res = await db[DREAM].update_one({"_id": uid, "at": {"$lt": g["at"]}}, {"$set": {"college_id": g["college_id"], "at": g["at"], "ts": time.time()}})
    if res.matched_count:
        return {"college_dream": "moved"}
    if await db[DREAM].find_one({"_id": uid}, {"_id": 1}):
        return {"college_dream": "kept"}
    await db[DREAM].insert_one({"_id": uid, "college_id": g["college_id"], "at": g["at"], "ts": time.time()})
    return {"college_dream": "moved"}


register("college_dream", merge_dream)


def _no_pics(d):
    """Phase 55: a story's data without photo tabs or picture fields."""
    if not isinstance(d, dict):
        return d
    tabs = [{k: v for k, v in t.items() if k not in ("picture", "pic")} for t in d.get("tabs", []) if t.get("kind") != "photo"]
    return {**{k: v for k, v in d.items() if k not in ("pictures",)}, **({"tabs": tabs} if "tabs" in d else {})}


@router.get("/img/{path:path}")
async def image(path: str):
    """A stored picture (WebP), only if it belongs to a college or drawing record. Immutable: the name holds its checksum."""
    if photos.OFF:  # Phase 55: college photos are removed; nothing under /img is served
        raise HTTPException(404, "Not found")
    key = storage.PREFIX + path
    either = {"$or": [{"key_full": key}, {"key_thumb": key}, {"key_mid": key}]}
    rec = path.endswith(".webp") and (await get_db()[IMAGES].find_one(either, {"_id": 0, "college_id": 1}) or await get_db()["college_drawings"].find_one(either, {"_id": 1})
                                      or await get_db()[STORY_IMAGES].find_one(either, {"_id": 0, "college_id": 1}))
    if not rec or mode.hidden(rec.get("college_id")):  # Phase 43c: a test college's picture is not served in production
        raise HTTPException(404, "Ye picture nahi mili.")
    data = await run_in_threadpool(lean, key)
    return Response(data, media_type="image/webp", headers={"Cache-Control": f"public, max-age={YEAR}, immutable", "ETag": '"' + hashlib.sha1((key + LEAN_V).encode()).hexdigest()[:20] + '"'})


# Phase 49 (REQ-1153): every variant is served re-encoded within its byte budget (thumb 8 KB / mid 40 KB / full 90 KB),
# the same photo at the same size; cached on disk by key, so each is encoded once. The stored original is untouched.
LEAN_V = "lean1"
LEAN_BUDGET = {"thumb": 8_000, "mid": 40_000, "full": 90_000}
LEAN_DIR = Path(__file__).resolve().parents[2] / "data" / "colleges" / "img_lean"


def lean_bytes(data: bytes, budget: int) -> bytes:
    import io
    from PIL import Image
    if len(data) <= budget:
        return data
    im = Image.open(io.BytesIO(data))
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
    best = data
    for scale in (1.0, 0.85, 0.72, 0.6):
        frame = im if scale == 1.0 else im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
        for q in (78, 68, 58, 48, 40):
            out = io.BytesIO()
            frame.save(out, "WEBP", quality=q, method=6)
            b = out.getvalue()
            if len(b) < len(best):
                best = b
            if len(b) <= budget:
                return b
    return best


def lean(key: str) -> bytes:
    kind = next((k for k in LEAN_BUDGET if key.endswith(f"-{k}.webp")), None)
    f = LEAN_DIR / (hashlib.sha1((key + LEAN_V).encode()).hexdigest() + ".webp")
    if kind and f.exists():
        return f.read_bytes()
    data = storage.get(key)
    if not kind:
        return data
    b = lean_bytes(data, LEAN_BUDGET[kind])
    LEAN_DIR.mkdir(parents=True, exist_ok=True)
    f.write_bytes(b)
    return b


async def college_doc(db, cid: str) -> dict:
    c = None if mode.hidden(cid) else await db[COLLEGES].find_one({"id": cid}, {"_id": 0})  # Phase 43c: no test college in production
    if not c:
        raise HTTPException(404, "Ye college hamari list mein nahi mila.")
    live = {s["section"]: s async for s in db[SECTIONS_COLL].find({"college_id": cid, "live": True}, {"_id": 0})}
    pics = {r["slot"]: picture(r) async for r in db[IMAGES].find({"college_id": cid, "live": True}, {"_id": 0})}
    secs, sources, updated = {}, [], []
    for name in SECTIONS:
        s = live.get(name)
        if name == "cutoffs" and c.get("rank_ids"):
            data = cutoffs(c["rank_ids"])
            secs[name] = {"status": "published" if data["rows"] else "coming soon", "from": "rank_data", "data": data}
        elif s:
            secs[name] = {"status": "published", "from": "owner", "version": s["version"], "updated": s["imported_at"], "data": s["data"]}
            updated.append(s["imported_at"])
        elif name == "fees" and "comedk" in c.get("rank_ids", {}) and (f := comedk_fees(c["rank_ids"]["comedk"])):
            secs[name] = {"status": "published", "from": "rank_data", "data": f}
        else:
            secs[name] = {"status": "coming soon", "picture": pics.get(name)}
            continue
        secs[name]["picture"] = pics.get(name)
        sources += secs[name]["data"].get("sources", [])
    shown = {n: v["data"] for n, v in secs.items() if v["status"] == "published" and not (n == "cutoffs" and v.get("from") == "rank_data")}
    stories = await stories_of(db, c, shown)
    if photos.OFF:  # Phase 55: no photos - the Campus story (photos only) is hidden, and no tab carries a picture
        stories = [{**x, "data": _no_pics(x.get("data"))} for x in stories if x.get("key") != "campus"]
    for s in stories:
        if s["from"] == "owner" and s["status"] == "published":
            sources += s["data"].get("sources", [])
            updated.append(s["updated"])
    return {**c, "hero": None if photos.OFF else pics.get("hero"), "sections": secs, "sources": list(dict.fromkeys(sources)), "last_updated": max(updated) if updated else None,
            "format": v2.FORMAT, "stream": c.get("stream", "engineering"), "stories": stories}


def story_picture(r: dict, fill: bool = False) -> dict:
    """A story picture: like picture() but with its average colour instead of the inline preview (12 stories stay light)."""
    p = picture(r)
    p.pop("preview")
    return {**p, **({"fill": True} if fill else {})}


async def stories_of(db, c: dict, shown_v1: dict) -> list:
    """REQ-937/939: the 12 stories in order. Picture-led stories with fewer than 3 own photos are filled (fill: true) from
    the college's existing pictures, then our drawing for that theme, and say needs_pictures."""
    cid, stream = c["id"], c.get("stream", "engineering")
    told = {s["story"]: s async for s in db[STORIES_COLL].find({"college_id": cid, "live": True}, {"_id": 0})}
    mapped = v2.from_v1(shown_v1) if stream != "medical" else {}  # what the v1 sections show today, Rank-data fees included
    own = {}
    async for r in db[STORY_IMAGES].find({"college_id": cid, "live": True}, {"_id": 0}).sort("n", 1):
        own.setdefault(r["story"], []).append(r)
    pool = [r async for r in db[IMAGES].find({"college_id": cid, "live": True}, {"_id": 0})]
    out = []
    for key in v2.ORDER[stream]:
        s, row = told.get(key), {"key": key, "title": v2.TITLES[key]}
        if s and s["data"].get("applicable") is False:
            out.append({**row, "status": "skipped", "from": "owner", "version": s["version"], "updated": s["imported_at"], "data": {}, "pictures": []})
            continue
        if s and s["data"].get("v2e"):  # Phase 56: an engineering v2 pilot section has its own title (templates/engineering_copy.json)
            row["title"] = s["data"].get("section_title") or row["title"]
        if s:
            row.update(status="published", **{"from": "owner"}, version=s["version"], updated=s["imported_at"],
                       data={k: v for k, v in s["data"].items() if k != "pictures"})
        elif key in mapped:
            row.update(status="published", **{"from": "v1"}, data=mapped[key])
        else:
            row.update(status="coming soon", **{"from": None}, data={}, pictures=[])
            if key == "admission" and c.get("rank_ids"):
                row["cutoffs_from"] = "rank_data"
            out.append(row)
            continue
        if key == "admission" and c.get("rank_ids"):
            row["cutoffs_from"] = "rank_data"  # the rows are sections.cutoffs (our Rank data), not repeated here
        mine = own.get(key, [])
        pics = [story_picture(r) for r in mine]
        if row["data"].get("format") == v3.FORMAT:  # Phase 42a: each photo / band tab shows its own picture (a dropped one: no tab)
            by = {r["source"]: story_picture(r) for r in mine}
            tabs = [{**t, "pic": by[t["picture"]["source"]]} if "picture" in t else t for t in row["data"]["tabs"] if "picture" not in t or t["picture"]["source"] in by]
            row.update(data={**row["data"], "tabs": tabs}, tabs=len(tabs), pictures=pics)
            out.append(row)
            continue
        if key in v2.PICTURE_LED:
            row["needs_pictures"] = len(mine) < v2.PICS_NEED
            used = {r["sha"] for r in mine}
            slot = THEME[key]
            for r in sorted(pool, key=lambda r: (r["slot"] != slot, r["kind"] != "real")):
                if len(pics) >= v2.PICS_NEED:
                    break
                if r["sha"] not in used and r["kind"] != "drawing":
                    used.add(r["sha"])
                    pics.append(story_picture(r, fill=True))
            if len(pics) < v2.PICS_NEED:
                d = await db["college_drawings"].find_one({"theme": slot, "live": True}, {"_id": 0})
                if d:
                    pics.append(story_picture({**d, "kind": "drawing"}, fill=True))
        row["pictures"] = [] if photos.OFF else pics  # Phase 55: no photos
        if photos.OFF:
            row["needs_pictures"] = False
        out.append(row)
    if any(((s.get("data") or {}).get("v2e")) for s in out):  # Phase 56: a v2 pilot reads in the template file's section order
        from features.colleges import eng_v2
        order = list(eng_v2.C()["sections"])
        out.sort(key=lambda s: order.index(s["key"]) if s["key"] in order else len(order))
    return out


# ---------- Phase 42a (REQ-1012): the light cover + one section at a time ----------
QUICK = {"rankings": lambda d: {"items": [r for r in d.get("items", []) if r.get("type") in v2.NIRF.values()]},
         "about": lambda d: {"cards": [{"title": c["title"], "facts": {k: v for k, v in c["facts"].items() if k in ("Established", "Founded")}}
                                       for c in d.get("cards", []) if any(k in ("Established", "Founded") for k in c.get("facts") or {})]},
         "courses": lambda d: {"programs": [{"name": p.get("name"), "seats": {"total": (p.get("seats") or {}).get("total")}} for p in d.get("programs", [])]},
         "placements": lambda d: {k: d[k] for k in ("median_lpa",) if k in d},
         "clinical": lambda d: {k: d[k] for k in ("beds",) if k in d},
         "fees": lambda d: {**({"tuition_per_year_inr": d["tuition_per_year_inr"]} if "tuition_per_year_inr" in d else {}),
                            **({"by_quota": {"govt": d["by_quota"].get("govt")}} if isinstance(d.get("by_quota"), dict) else {})},
         "contact": lambda d: {k: d[k] for k in ("website",) if isinstance(d.get(k), str) and d[k].startswith("http")}}  # Phase 43a: the Official website link
STUB = ("key", "title", "status", "from", "version", "updated", "needs_pictures", "cutoffs_from", "tabs")


def stub(s: dict) -> dict:
    """A story on the cover: no body; its ring photo; the quick facts only; `lazy` until its section is fetched."""
    d = s.get("data") or {}
    q = v3.quick(s["key"], d) if d.get("format") == v3.FORMAT else QUICK.get(s["key"], lambda d: {})(d) if d else {}
    return {**{k: s[k] for k in STUB if k in s}, "lazy": True, "data": {k: v for k, v in q.items() if v not in ([], {})}, "pictures": s.get("pictures", [])[:1]}


def eng_hero(doc: dict) -> dict:
    """Phase 56 (REQ-1224): an engineering v2 pilot carries its hero (type chip + 3 stat chips) as `eng`; others unchanged."""
    a = next((s for s in doc.get("stories", []) if s.get("key") == "about"), None)
    h = ((a or {}).get("data") or {}).get("hero")
    return {**doc, "eng": h} if h and ((a or {}).get("data") or {}).get("v2e") else doc


def cover(doc: dict) -> dict:
    """Phase 49 (REQ-1155): the first published section comes whole with the cover (one request to a readable page)."""
    first = next((i for i, s in enumerate(doc["stories"]) if s.get("status") == "published" and not s.get("cutoffs_from") and s.get("key") != "updates"), None)
    stories = [with_lqip(s) if i == first else stub(s) for i, s in enumerate(doc["stories"])]
    head = {k: v for k, v in doc.items() if k not in ("sections", "stories")}
    if isinstance(head.get("hero"), dict):
        head["hero"] = lqip_pic(head["hero"])
    return {**head, "stories": stories}


# Phase 50 (REQ / Q-481): a tiny inline preview (LQIP, <= 1 KB data URI) of the hero and the first section's first
# photo rides in the cover, so a photo is on screen with the first answer. Made from the stored thumb, cached by key.
_LQIP: dict = {}


def _lqip(thumb_path: str | None) -> str | None:
    if not thumb_path or not thumb_path.startswith("/api/colleges/img/"):
        return None
    if thumb_path in _LQIP:
        return _LQIP[thumb_path]
    import base64
    import io
    from PIL import Image
    try:
        im = Image.open(io.BytesIO(lean(storage.PREFIX + thumb_path.removeprefix("/api/colleges/img/")))).convert("RGB")
    except Exception:
        _LQIP[thumb_path] = None
        return None
    im.thumbnail((24, 24))
    out = io.BytesIO()
    im.save(out, "WEBP", quality=35)
    uri = "data:image/webp;base64," + base64.b64encode(out.getvalue()).decode()
    _LQIP[thumb_path] = uri if len(uri) <= 1024 else None
    return _LQIP[thumb_path]


def lqip_pic(p: dict) -> dict:
    return p if p.get("preview") or not (u := _lqip(p.get("thumb"))) else {**p, "preview": u}


def with_lqip(s: dict) -> dict:
    pics = s.get("pictures") or []
    return {**s, "pictures": [lqip_pic(pics[0])] + pics[1:]} if pics else s


@router.get("/updates", summary="The shared exam Updates feed of a stream (Phase 42c): official links only")
async def shared_updates(stream: str = Query("engineering", pattern="^(engineering|medical)$")):
    return updates_feed(stream)


_REP: dict | None = None


async def rep_pictures(db) -> dict:
    """Phase 51 (pocket d): the one-time representative set as API pictures, {(subject, flavour): picture}, loaded once."""
    global _REP
    if _REP is None:
        from features.colleges.research import representative
        _REP = {k: {"kind": "representative", "generated": True, "thumb": IMG + r["key_thumb"].removeprefix(storage.PREFIX), "full": IMG + r["key_full"].removeprefix(storage.PREFIX),
                    "mid": IMG + r["key_mid"].removeprefix(storage.PREFIX), "colour": r["colour"], "width": r["width"], "height": r["height"],
                    "caption": r["caption"], "credit": None} for k, r in (await representative.load(db)).items()}
    return _REP


async def medical_doc(db, cid: str) -> dict:
    doc = await college_doc(db, cid)
    if doc.get("stream") == "medical":  # Phase 51: Hostel / Campus life need the representative set (medical only)
        doc["_rep"] = await rep_pictures(db)
    return doc


@router.get("/{cid}/section/{key}", summary="One whole section of a college (Phase 42a lazy sections)")
async def college_section(cid: str, key: str):
    doc = await medical_doc(get_db(), cid)
    s = next((x for x in doc["stories"] if x["key"] == key), None)
    if not s:
        raise HTTPException(404, "Ye section nahi mila.")
    if s.get("cutoffs_from") == "rank_data":  # the closing ranks come from our Rank data (as sections.cutoffs on the full page)
        s = {**s, "rank_rows": ((doc["sections"].get("cutoffs") or {}).get("data") or {}).get("rows", [])}
    if key == "updates" and s["status"] == "published":  # Phase 42c (REQ-1030): the stream's exam feed, under the college's own notices
        s = {**s, "shared": updates_feed(doc["stream"])}
    return medical_present.present_section(doc, s)  # Phase 50: medical only (engineering unchanged)


@router.get("/{cid}", summary="One college: the whole page (as before), or with ?cover=1 the light cover whose stories are lazy stubs")
async def college(cid: str, cover_only: int = Query(0, ge=0, le=1, alias="cover", description="1 = the light cover (stories as lazy stubs; fetch each from /section/{key})")):
    # Phase 102: the assembled page is kept 60 s per (college, cover) - it was rebuilt from several collections per request
    key = (get_db().name, cid, cover_only)
    hit = _PAGE.get(key)
    if hit and time.monotonic() - hit[1] < INDEX_TTL:
        return hit[0]
    doc = eng_hero(medical_present.present(await medical_doc(get_db(), cid)))  # Phase 50: medical; Phase 56: engineering v2 pilots
    out = cover(doc) if cover_only else doc
    _PAGE[key] = (out, time.monotonic())
    while len(_PAGE) > 400:
        _PAGE.pop(next(iter(_PAGE)))
    return out


_PAGE: dict = {}
