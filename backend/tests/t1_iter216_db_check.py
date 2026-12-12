# T1 iteration 216: read-only checks of the Biology picture share (open_scope + retired), release credits,
# options/titles cleanup and the served bank. Never writes.
import asyncio
import json
import os
import re
import sys

import httpx
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

sys.path.insert(0, "/app/backend")
load_dotenv("/app/backend/.env")
load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
H = {"X-WC-Build": "1", "X-WC-Type": "neet"}
BAD_CREDIT = re.compile(r"No machine-readable author|Original:|Author info", re.I)
BAD_OPT_WORDS = {"deferens", "luteum", "corpus", "epididymis testis", "days", "hormone level", "fsh lh estrogen"}
BAD_TITLE = re.compile(r"for quizzing|[a-z]{4,}of(the|a)[a-z]|withoutthe|Conductionsystem", re.I)
GONE = ["wcf-6156ae09002de692", "wcf-99aa52b458492a28", "wcf-e73e592145a48501"]


def contained(opts):
    lo = [str(o).strip().lower() for o in opts]
    out = []
    for i, a in enumerate(lo):
        for j, b in enumerate(lo):
            if i != j and a and re.search(r"\b" + re.escape(a) + r"\b", b):
                out.append((opts[i], opts[j]))
    return out


def release_part():
    rel = json.load(open("/app/backend/wc_cards_sourced.json"))
    credits = []
    for p in rel["pictures"]:
        credits.append(("pic", p.get("id") or p.get("file"), p.get("credit") or ""))
    for c in rel["cards"]:
        credits.append(("card", c.get("id"), ((c.get("diagram") or {}).get("credit")) or ""))
    for a in rel["attach"]:
        credits.append(("attach", a.get("card"), ((a.get("diagram") or {}).get("credit")) or ""))
    bad = [x for x in credits if BAD_CREDIT.search(x[2])]
    print(f"release credits checked={len(credits)} bad={len(bad)}", bad[:5])
    raw = open("/app/backend/wc_cards_sourced.json").read()
    print("raw JSON hits:", {w: raw.count(w) for w in ["No machine-readable author", "Original:", "Author info"]})
    ids = {c.get("id") for c in rel["cards"]}
    print("gone cards still in release:", [g for g in GONE if g in ids or g in raw])
    lettered = [c for c in rel["cards"] if (c.get("diagram") or {}).get("kind") == "picture"]
    bad_opts, cont, dup, bad_t = [], [], [], []
    for c in rel["cards"]:
        opts = [str(o) for o in (c.get("options") or [])]
        if any(o.strip().lower() in BAD_OPT_WORDS for o in opts):
            bad_opts.append((c["id"], opts))
        k = contained(opts)
        if k:
            cont.append((c["id"], k))
        if len({o.strip().lower() for o in opts}) != len(opts):
            dup.append((c["id"], opts))
        t = (c.get("diagram") or {}).get("title") or ""
        if BAD_TITLE.search(t):
            bad_t.append((c["id"], t))
    for a in rel["attach"]:
        t = (a.get("diagram") or {}).get("title") or ""
        if BAD_TITLE.search(t):
            bad_t.append((a["card"], t))
    print(f"release cards={len(rel['cards'])} with picture={len(lettered)}")
    print("release bad option words:", len(bad_opts), bad_opts[:6])
    print("release contained options:", len(cont), cont[:10])
    print("release duplicate options:", len(dup), dup[:5])
    print("release bad titles:", len(bad_t), bad_t[:6])
    ncert = [x for x in credits if "NCERT" in x[2]]
    two = [x for x in ncert if " · " in x[2]]
    print(f"NCERT credits={len(ncert)} two-part(' · ')={len(two)} sample={ncert[:1]}")
    return rel


async def share_part():
    import wc_neet
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    held = await wc_neet.held(db, fresh=True)
    print("held total:", len(held), "waiting:", len(wc_neet._held.get("waiting") or []))
    tot = pics = pic_kind = 0
    per = {}
    for subj in ("Botany", "Zoology"):
        scope = await wc_neet.open_scope(db, "NEET", subj)
        q = {"$and": [{"exam": "NEET"}, scope, {"retired": {"$ne": True}}]}
        async for c in db.rf_cards.find(q, {"_id": 0, "chapter": 1, "diagram": 1}):
            tot += 1
            d = c.get("diagram") or {}
            has = bool(d)
            pics += has
            pic_kind += d.get("kind") == "picture"
            k = (subj, c.get("chapter"))
            per.setdefault(k, [0, 0])
            per[k][0] += 1
            per[k][1] += has
    print(f"SERVED BIO (open_scope Botany+Zoology, retired!=True): {pics}/{tot} = {pics/max(1,tot):.2%} (kind=picture {pic_kind})")
    under = sorted([(round(v[1] / v[0], 2), k[1], v) for k, v in per.items() if v[1] * 2 < v[0]])
    zero = [k for k, v in per.items() if v[1] == 0]
    print(f"chapters={len(per)} under-half={len(under)} with-0-pictures={zero}")
    print("NEET docs:", await db.rf_cards.count_documents({"exam": "NEET"}))
    print("versions total:", await db.wc_card_versions.count_documents({}))


def served_part():
    http = httpx.Client(base_url=BASE + "/api/rf", timeout=60)
    cards, page = [], 0
    while True:
        r = http.get("/cards", params={"exam": "NEET", "limit": 200, "page": page + 1}, headers=H)
        assert r.status_code == 200, r.text[:300]
        j = r.json()
        items = j.get("cards") or j.get("items") or []
        cards += items
        page += 1
        if page >= j.get("pages", 0) or not items or page > 120:
            break
    bio = [c for c in cards if (c.get("subject") or "").lower() in ("biology", "botany", "zoology")]
    pics = [c for c in bio if c.get("diagram")]
    print(f"served NEET={len(cards)} bio={len(bio)} with-diagram={len(pics)} ({len(pics)/max(1,len(bio)):.2%})")
    badc, bado, cont, dup, badt, gone = [], [], [], [], [], []
    for c in cards:
        d = c.get("diagram") or {}
        opts = [str(o) for o in (c.get("options") or [])]
        if c["id"] in GONE:
            gone.append(c["id"])
        if d.get("kind") != "picture":
            continue
        if BAD_CREDIT.search(d.get("credit") or ""):
            badc.append((c["id"], d.get("credit")))
        if any(o.strip().lower() in BAD_OPT_WORDS for o in opts):
            bado.append((c["id"], opts))
        k = contained(opts)
        if k:
            cont.append((c["id"], k))
        if len({o.strip().lower() for o in opts}) != len(opts):
            dup.append((c["id"], opts))
        if BAD_TITLE.search(d.get("title") or ""):
            badt.append((c["id"], d.get("title")))
    print("served bad credits:", len(badc), badc[:4])
    print("served bad option words:", len(bado), bado[:6])
    print("served contained options:", len(cont), cont[:10])
    print("served duplicate options:", len(dup), dup[:5])
    print("served bad titles:", len(badt), badt[:6])
    print("served GONE cards:", gone)
    nc = [(c["id"], c.get("chapter"), c["diagram"]["credit"]) for c in cards if "NCERT" in ((c.get("diagram") or {}).get("credit") or "")]
    print("served NCERT cards:", len(nc), nc[:3])


release_part()
asyncio.run(share_part())
served_part()
