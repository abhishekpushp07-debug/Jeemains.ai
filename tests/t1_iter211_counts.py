# T1 iteration 210: NEET counts (DB) vs catalog vs offline bank; held/retired never dealt in sprints.
import asyncio
import json
import os
import sys
import uuid

import httpx
from dotenv import load_dotenv

sys.path.insert(0, "/app/backend")
load_dotenv("/app/frontend/.env")
load_dotenv("/app/backend/.env")
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402
import wc_neet  # noqa: E402

BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api/rf"
WC = {"X-WC-Build": "1", "X-WC-Type": "neet.12"}


async def main():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    total = await db.rf_cards.count_documents({"exam": "NEET"})
    live = await db.rf_cards.count_documents({"exam": "NEET", "retired": {"$ne": True}})
    held = await wc_neet.held(db, fresh=True)
    held_live = await db.rf_cards.count_documents({"exam": "NEET", "retired": {"$ne": True}, "id": {"$in": list(held)}})
    print("total", total, "live", live, "held", len(held), "held&live", held_live, "playable", live - held_live)
    retired_ids = [c["id"] for c in json.load(open("/app/backend/wc_card_fixes_ncert.json"))["cards"] if c["action"] == "retired"]
    released = [c["id"] for c in json.load(open("/app/backend/wc_card_fixes_ncert.json"))["cards"] if c["action"] in ("fixed", "kept")]
    print("ncert retired really retired:", await db.rf_cards.count_documents({"id": {"$in": retired_ids}, "retired": True}), "/", len(retired_ids))
    print("released in held set:", [r for r in released if r in held])
    print("nephron-c held:", "neet-bio-diagram-nephron-c" in held)
    cat = httpx.get(BASE + "/catalog", params={"exam": "NEET"}, headers=WC, timeout=60).json()
    s = 0
    for sub in cat["subjects"]:
        s += sub.get("count", sub.get("total", 0)) if isinstance(sub, dict) else 0
    print("catalog subjects", [(x.get("subject") or x.get("name"), x.get("count", x.get("total"))) for x in cat["subjects"]][:6], "sum", s, "diagram_count", cat["diagram_count"])
    sys.path.insert(0, "/app/backend/tests")
    from _guest_maker import new_guest
    with httpx.Client(base_url=BASE, timeout=30) as hc:
        g = new_guest(hc, WC)
    gh = {"Authorization": "Bearer " + g["token"], **WC}
    b = httpx.get(BASE + "/bank", params={"exam": "NEET"}, headers=gh, timeout=120)
    bj = b.json()
    print("bank", b.status_code, list(bj)[:10] if isinstance(bj, dict) else type(bj))
    bad = set(held) | set(retired_ids)
    dealt_bad, n_bank = [], 0
    parts = bj.get("parts") if isinstance(bj, dict) else None
    if parts:
        print("first part", {k: v for k, v in parts[0].items() if k != "cards"} if isinstance(parts[0], dict) else parts[0])
        n_bank = sum(p.get("cards", 0) for p in parts)
        for p in parts:
            r = httpx.get(BASE + "/bank/part", params={"exam": "NEET", "subject": p["subject"], "h": p["hash"]}, headers=gh, timeout=120)
            body = r.json()
            cards = body.get("cards", body) if isinstance(body, dict) else body
            print(" part", p["subject"], r.status_code, len(cards))
            dealt_bad += [c.get("id") for c in cards if c.get("id") in bad]
    print("bank parts sum", n_bank, "bad in bank", dealt_bad[:5])
    seen = set()
    for subj, ch in (("Zoology", "Excretory Products and their Elimination"), ("Zoology", "Body Fluids and Circulation"), ("Botany", "Morphology of Flowering Plants"), ("Botany", None), ("Chemistry", None)):
        for _ in range(4):
            r = httpx.post(BASE + "/sessions", json={"subject": subj, "chapter": ch, "request_id": str(uuid.uuid4()), "exam": "NEET", "count": 50 if ch else 30}, headers=gh, timeout=60)
            if r.status_code != 200:
                print("sprint", subj, r.status_code, r.text[:120]); break
            for c in r.json().get("cards", []):
                seen.add(c.get("id"))
    r = httpx.post(BASE + "/sessions", json={"subject": "Zoology", "card_ids": ["neet-bio-diagram-nephron-c"] + retired_ids[:3], "request_id": str(uuid.uuid4()), "exam": "NEET"}, headers=gh, timeout=60)
    print("card_ids probe", r.status_code, [c.get("id") for c in r.json().get("cards", [])] if r.status_code == 200 else r.text[:150])
    print("sprint cards seen", len(seen), "bad dealt", [x for x in seen if x in bad])


asyncio.run(main())
