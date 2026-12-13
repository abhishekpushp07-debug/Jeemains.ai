"""Question pictures of a paper as signed, public, cache-friendly parts, so a CDN serves the exam-start rush instead of the API.
A link is handed out only to a student whose paper is open; it carries no answers and expires within two days."""

import asyncio, base64, hashlib, hmac, json, os, re, time
from concurrent.futures import ThreadPoolExecutor
from fastapi import APIRouter, HTTPException, Request, Response
from starlette.concurrency import run_in_threadpool
from .cache import ByteCache
from .db import files
from .derivatives import render_crop
from .packs import entry_for
from .pictures import etag_of, webp_of, epoch, number, on_replaced
from tejas_storage import StorageError

router = APIRouter(prefix="/api")
PART, DAY, YEAR = 12, 86400, 31536000
# What a part link holds. 0-3 are the links every app build knows; the rest are handed out only with the new picture answers.
TAGGED, SOLUTION, WEBP = 4, 8, 16
CDN = os.environ.get("MEDIA_CDN_URL", "").rstrip("/")
_KEY = hashlib.sha256(b"tejas-media-v1:" + os.environ["JWT_SECRET"].encode()).digest()
_PACK = re.compile(r"[0-9a-f]{64}")
# "v<number>-" is there only after saved pictures were replaced (pictures.epoch): the link's address is new, so a CDN or a browser
# never answers it with a part it kept from before. Until then a link is named exactly as it always was.
# Phase 38: with the picture number comes "<10 hex>-", the hash of the paper's current picture bytes: new pictures → a new name.
_NAME = re.compile(r"(\d{1,4})-(\d{1,2})-(\d{1,2})-(\d{10})-(?:v(\d{1,9})-([0-9a-f]{10})-)?([A-Za-z0-9_-]{22})\.bin")
_parts = ByteCache(64 * 1024 * 1024)
on_replaced.append(_parts.clear)  # saved pictures were replaced: the parts built from the old ones are forgotten
_flights = {}
stats = {"links": 0, "served": 0, "built": 0, "coalesced": 0, "rejected": 0, "warmed": 0}
_warm_at, _warming = {}, set()


def picture_refs(questions, bonus_open, cut=False, solution=False):
    """Pictures of a paper in order: (question id, index, ref, kind). cut=True gives a cut question's pieces instead of its whole picture;
    solution=True gives the solution pictures instead of the question pictures."""
    out = []
    for q in questions:
        if q.get("bonus") and not bonus_open:
            continue
        if solution:
            out += [(q["id"], i, r, "solution") for i, r in enumerate(q.get("s_refs", []))]
            continue
        pieces = q.get("c_refs") if cut else None
        out += [(q["id"], i, r, "piece" if pieces else "question") for i, r in enumerate(pieces or q.get("q_refs", []))]
    return out


def assemble(total, found, tagged=False):
    items = [{"question_id": qid, "index": i, "size": len(b), **({"kind": kind} if kind != "question" else {}),
              **({"etag": etag_of(b)} if tagged else {})} for qid, i, b, kind in found]
    head = json.dumps({"total": total, "items": items}).encode()
    return len(head).to_bytes(4, "big") + head + b"".join(b for _, _, b, _ in found)


def sign(pack_id, offset, limit, bonus, exp, v=0, content=""):
    """v: the picture number the link is made under (pictures.epoch). 0, as long as no saved picture was ever replaced, signs as it always did.
    content: the hash of the paper's picture bytes (Phase 38), signed with v."""
    raw = hmac.new(_KEY, (f"{pack_id}.{offset}.{limit}.{bonus}.{exp}" + (f".{v}" if v else "") + (f".{content}" if content else "")).encode(), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(raw[:16]).decode().rstrip("=")


_content = {}


async def content_of(pack_id, v):
    """The hash of every picture's bytes in a paper (their saved sha256), kept per picture number: a switch bumps the number, so it is read again."""
    key = (pack_id, v)
    if key not in _content:
        ids = sorted({r["file_id"] for q in (await entry_for(pack_id)).questions for k in ("q_refs", "c_refs", "s_refs") for r in q.get(k, []) if r.get("file_id")})
        shas = {f["id"]: f.get("sha256", "") async for f in files.find({"id": {"$in": ids}}, {"_id": 0, "id": 1, "sha256": 1})}
        if len(_content) > 4096:
            _content.clear()
        _content[key] = hashlib.sha256("|".join(f"{i}:{shas.get(i, '')}" for i in ids).encode()).hexdigest()[:10]
    return _content[key]


async def pack_links(a, cut=False, pack_id=None, extra=0):
    """Every student of one paper on one day gets the same links, so the CDN fetches each part from the server only once.
    extra (TAGGED, SOLUTION, WEBP) is for students on the new picture answers; a finished attempt lists every question."""
    pack_id = pack_id or a["pack_id"]
    bonus = int(bool(a.get("bonus_unlocked_at")) or a["status"] != "active") | (2 if cut else 0) | extra
    total = len(picture_refs((await entry_for(pack_id)).questions, bonus & 1, cut, bool(bonus & SOLUTION)))
    exp = (int(a["_database_now"] // DAY) + 2) * DAY
    base = f"{CDN}/api/media/pack/{pack_id}"
    stats["links"] += 1
    v = await epoch()
    c = await content_of(pack_id, v) if v else ""
    mark = f"v{v}-{c}-" if v else ""
    return {"total": total, "limit": PART, "cdn": bool(CDN), "expires_at": exp,
            "parts": [f"{base}/{o}-{PART}-{bonus}-{exp}-{mark}{sign(pack_id, o, PART, bonus, exp, v, c)}.bin" for o in range(0, total, PART)]}


def _one(sources, item, webp=False):
    qid, i, r, kind = item
    try:
        raw = render_crop(sources[r["file_id"]], r)
        return qid, i, (webp_of(raw) or raw) if webp else raw, kind
    except Exception:
        return None


def _render(sources, part, webp=False):
    """A part's pictures are fetched 8 at a time, so a far-away store costs about one round trip per part, not one per picture."""
    with ThreadPoolExecutor(8) as pool:
        return [x for x in pool.map(lambda item: _one(sources, item, webp), part) if x]


async def _build(key, pack_id, offset, limit, bonus):
    refs = picture_refs((await entry_for(pack_id)).questions, bonus & 1, bool(bonus & 2), bool(bonus & SOLUTION))
    part = refs[offset:offset + limit]
    if not part:
        return None, False
    ids = list({r["file_id"] for _, _, r, _ in part})
    sources = {f["id"]: f async for f in files.find({"id": {"$in": ids}, "is_deleted": {"$ne": True}}, {"_id": 0})}
    found = await run_in_threadpool(_render, sources, [p for p in part if p[2]["file_id"] in sources], bool(bonus & WEBP))
    if not found:  # not one picture could be read: a 503 (never cached) lets the client retry, an empty 200 would not
        raise StorageError("No picture of this part could be read.")
    body, complete = await run_in_threadpool(assemble, len(refs), found, bool(bonus & TAGGED)), len(found) == len(part)
    if complete:
        _parts.put(key, body)
    stats["built"] += 1
    return body, complete


async def part_bytes(pack_id, offset, limit, bonus):
    # The picture number is part of the name: a part being built from the old pictures is never handed to a link made after them.
    key = f"{pack_id}.{offset}.{limit}.{bonus}.{number()}"
    body = _parts.get(key)
    if body is not None:
        return body, True
    flight = _flights.get(key)
    if flight is None:
        flight = _flights[key] = asyncio.ensure_future(_build(key, pack_id, offset, limit, bonus))
        flight.add_done_callback(lambda _: _flights.pop(key, None))
    else:
        stats["coalesced"] += 1
    return await asyncio.shield(flight)


async def warm(pack_id):
    """Builds every picture part of a paper before its first student asks for it, two parts at a time."""
    questions = (await entry_for(pack_id)).questions
    cut = any(q.get("c_refs") for q in questions)
    look, total = 2 if cut else 0, len(picture_refs(questions, False, cut))
    for first in range(0, total, PART * 2):
        await asyncio.gather(*(part_bytes(pack_id, o, PART, look) for o in range(first, min(total, first + PART * 2), PART)))
    stats["warmed"] += 1


async def warm_set(s):
    from .packs import seal
    from .papers import paper
    entry = await paper(s)
    if entry.count:
        await warm(entry.pack_id or await seal(entry.questions))


def warm_soon(s):
    """Fire and forget, at most once per paper in 10 minutes. A failed warm-up only means the first student builds the parts, as before."""
    key, t = (s["id"], s.get("revision")), time.time()
    if t - _warm_at.get(key, 0) < 600:
        return
    _warm_at[key] = t
    if len(_warm_at) > 2000:
        for k in [k for k, v in _warm_at.items() if t - v > 600]:
            _warm_at.pop(k, None)

    async def go():
        try:
            await warm_set(s)
        except Exception:  # noqa: BLE001
            pass
    task = asyncio.ensure_future(go())
    _warming.add(task)  # a reference until it ends, so it is never collected half way
    task.add_done_callback(_warming.discard)


@router.get("/media/probe.bin")
async def media_probe():
    """Fixed public bytes to check a CDN in front of /api/media: fetch twice through the CDN, the second answer should be a cache HIT."""
    return Response(b"jeelive-media-probe-v1\n", media_type="application/octet-stream", headers={
        "Cache-Control": "public, max-age=300, s-maxage=3600", "Access-Control-Allow-Origin": "*",
        "Cross-Origin-Resource-Policy": "cross-origin", "X-Media-CDN": CDN or "same-server"})


@router.get("/media/pack/{pack_id}/{name}")
async def media_pack(pack_id: str, name: str, request: Request):
    m = _NAME.fullmatch(name)
    t = time.time()
    if not _PACK.fullmatch(pack_id) or not m:
        stats["rejected"] += 1
        raise HTTPException(404, "Picture not found.")
    offset, limit, bonus, exp, v, c, sig = int(m[1]), int(m[2]), int(m[3]), int(m[4]), int(m[5] or 0), m[6] or "", m[7]
    if not hmac.compare_digest(sig, sign(pack_id, offset, limit, bonus, exp, v, c)) or not 1 <= limit <= 16 or bonus > 31 or not t < exp <= t + 3 * DAY:
        stats["rejected"] += 1
        raise HTTPException(404, "This picture link is not valid. Reload the paper to get fresh links.")
    await epoch(v)  # the signed link itself proves its number: a server that has not heard of it yet forgets its old parts first
    if v < await epoch() or (v and c != await content_of(pack_id, v)):
        # Phase 38: a link made before a picture switch is gone: its name no longer matches the paper's pictures
        stats["rejected"] += 1
        raise HTTPException(404, "This picture was changed. Reload the paper to get fresh links.")
    if request.headers.get("if-none-match") in (f'"{sig}"', f'W/"{sig}"'):
        # Phase 93 REQ-486: the signed name fixes the bytes, so a revisit with its ETag needs none of them
        stats["not_modified"] = stats.get("not_modified", 0) + 1
        return Response(status_code=304, headers={"Cache-Control": f"public, max-age={YEAR}, s-maxage={min(DAY, int(exp - t))}, immutable",
                                                  "ETag": f'"{sig}"', "Access-Control-Allow-Origin": "*", "Cross-Origin-Resource-Policy": "cross-origin"})
    body, complete = await part_bytes(pack_id, offset, limit, bonus)
    if body is None:
        raise HTTPException(404, "Picture not found.")
    stats["served"] += 1
    age = min(DAY, int(exp - t))
    # A part with a picture that could not render is never cached, so a CDN never keeps a broken copy.
    # Phase 36 S1: the name is the paper's content hash (+ picture number), so a browser keeps a complete part for a year;
    # a shared cache (CDN) only while the signed link lives.
    cache = f"public, max-age={YEAR}, s-maxage={age}, immutable" if complete else "no-store"
    return Response(body, media_type="application/octet-stream", headers={
        "Cache-Control": cache, "ETag": f'"{sig}"', "Access-Control-Allow-Origin": "*",
        "Cross-Origin-Resource-Policy": "cross-origin"})
