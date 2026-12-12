# T1 iteration 215: read-only DB + served-content checks for the Biology picture fixes (stale context pictures,
# NCERT credits, cleaned titles/credits/options, twin_of projection). Prints findings; never writes.
import asyncio
import json
import os
import re

import httpx
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv("/app/backend/.env")
load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
H = {"X-WC-Build": "1", "X-WC-Type": "neet"}
STALE_WORDS = re.compile(r"menstrua|skeletal muscle|sarcomere|transcription|seagrass", re.I)
BAD_TITLES = re.compile(r"SynapseIllustration2|Neuron3|HatchSlackpathway2|CRUK 299|MIT 20\.201|Fall 2005|PSM D010|fig1|Wiggers Diagram 2", re.I)
BAD_CREDIT = re.compile(r"No machine-readable author|Original: .*Derivative:", re.I)
BAD_OPTS = {"pressure", "volume", "inputs"}
HORMONE_Q = re.compile(r"\bhCG\b|\bhPL\b|placenta[l]? hormone|hormone.*placenta", re.I)


async def db_part():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    rel = json.load(open("/app/backend/wc_cards_sourced.json"))
    attach = {a["card"]: a for a in rel["attach"]}
    ctx = [c async for c in db.rf_cards.find({"exam": "NEET", "diagram.context": True}, {"_id": 0, "id": 1, "diagram": 1, "q": 1, "chapter": 1, "subject": 1})]
    stale = [c["id"] for c in ctx if c["id"] not in attach]
    mismatch = [c["id"] for c in ctx if c["id"] in attach and c["diagram"] != attach[c["id"]]["diagram"]]
    print(f"DB context cards={len(ctx)} release attach={len(attach)} stale={len(stale)} diagram!=release={len(mismatch)}")
    for cid in ["wcf-4381114de8a9eb81", "wcf-eb0be602f5e3163b", "wcf-f6b693fb0c61fa7a", "wcf-868540985f6bf870"]:
        c = await db.rf_cards.find_one({"id": cid}, {"_id": 0, "diagram": 1, "options": 1, "chapter": 1})
        print(cid, "exists" if c else "MISSING", "diagram=", (c or {}).get("diagram") and (c["diagram"].get("title")), "opts=", (c or {}).get("options") if cid.endswith("f870") else "")
    vers = await db.wc_card_versions.count_documents({"card": {"$in": ["wcf-4381114de8a9eb81", "wcf-eb0be602f5e3163b", "wcf-f6b693fb0c61fa7a"]}})
    print("versions kept for the 3 cards:", vers)
    # any picture with a context-like title (menstrual etc.) on a card not in attach (any NEET picture, context or not)
    bad = []
    async for c in db.rf_cards.find({"exam": "NEET", "diagram.kind": "picture"}, {"_id": 0, "id": 1, "diagram.title": 1, "diagram.context": 1, "factory_out": 1}):
        t = (c.get("diagram") or {}).get("title") or ""
        if STALE_WORDS.search(t) and c["diagram"].get("context") and c["id"] not in attach:
            bad.append((c["id"], t))
    print("stale-topic context pictures not in attach:", bad[:10], len(bad))
    print("NEET docs:", await db.rf_cards.count_documents({"exam": "NEET"}))
    return attach


def served_part(attach):
    http = httpx.Client(base_url=BASE + "/api/rf", timeout=60)
    cards, cursor, page = [], None, 0
    while True:
        params = {"exam": "NEET", "limit": 200, "page": page + 1}
        r = http.get("/cards", params=params, headers=H)
        assert r.status_code == 200, r.text[:300]
        j = r.json()
        items = j.get("cards") or j.get("items") or []
        cards += items
        page += 1
        if page >= j.get("pages", 0) or not items or page > 120:
            break
    bio = [c for c in cards if (c.get("subject") or "").lower() in ("biology", "botany", "zoology")]
    pics = [c for c in bio if (c.get("diagram") or {}).get("kind") == "picture" or c.get("diagram")]
    print(f"served NEET={len(cards)} bio={len(bio)} bio-with-diagram={len(pics)} ({len(pics)/max(1,len(bio)):.1%}) pages={page}")
    leaks = [k for k in ("twin_of", "added_at", "factory_out", "answer", "explain", "_id") if any(k in c for c in cards)]
    print("forbidden keys present:", leaks)
    ncert, no_credit, bad_t, bad_c, bad_o, contained, hormone, stale_served, nospace = 0, [], [], [], [], [], [], [], []
    for c in cards:
        d = c.get("diagram") or {}
        if d.get("kind") != "picture":
            continue
        cr, t, opts = d.get("credit") or "", d.get("title") or "", [str(o) for o in (c.get("options") or [])]
        if "NCERT" in cr:
            ncert += 1
            if not cr.rstrip().endswith("© NCERT"):
                bad_c.append((c["id"], cr))
        if not cr:
            no_credit.append(c["id"])
        if BAD_TITLES.search(t):
            bad_t.append((c["id"], t))
        if BAD_CREDIT.search(cr):
            bad_c.append((c["id"], cr))
        if any(o.strip().lower() in BAD_OPTS for o in opts):
            bad_o.append((c["id"], opts))
        lo = [o.lower() for o in opts]
        for i, a in enumerate(lo):
            for j2, b in enumerate(lo):
                if i != j2 and a and re.search(r"\b" + re.escape(a) + r"\b", b):
                    contained.append((c["id"], opts[i], opts[j2]))
        if re.search(r"\w\(", " ".join(opts)):
            nospace.append((c["id"], opts))
        if "placenta" in t.lower() and HORMONE_Q.search(c.get("prompt") or ""):
            hormone.append((c["id"], (c.get("prompt"))[:80]))
        if d.get("context") and c["id"] not in attach:
            stale_served.append((c["id"], t))
    print("NCERT-credit pictures served:", ncert)
    print("no credit:", len(no_credit), no_credit[:5])
    print("bad titles:", len(bad_t), bad_t[:8])
    print("bad credits:", len(bad_c), bad_c[:8])
    print("axis-label options:", len(bad_o), bad_o[:5])
    print("contained options:", len(contained), contained[:8])
    print("no space before '(':", len(nospace), nospace[:5])
    print("placenta+hormone:", len(hormone), hormone[:5])
    print("served context pictures not in attach:", len(stale_served), stale_served[:5])
    for cid in ["wcf-4381114de8a9eb81", "wcf-eb0be602f5e3163b", "wcf-f6b693fb0c61fa7a", "wcf-868540985f6bf870"]:
        c = next((x for x in cards if x["id"] == cid), None)
        print("served", cid, "absent" if not c else ("diagram=" + str((c.get("diagram") or {}).get("title")) + " opts=" + str(c.get("options"))))
    # long credits for UI hunting
    longc = sorted([(len((c["diagram"].get("credit") or "")), c["id"], c.get("chapter"), c["diagram"].get("title")) for c in cards
                    if (c.get("diagram") or {}).get("kind") == "picture"], reverse=True)[:8]
    print("longest credits:", longc)


attach = asyncio.run(db_part())
served_part(attach)
