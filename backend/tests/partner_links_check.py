#!/usr/bin/env python3
"""The owner's 7-day links for the partner (book PDF, book text, book ZIP, data package): each is made the way the
"Partner app" page makes it (partner_panel.mint), downloaded through the public address like the new team would, its
bytes compared with the file, and then the link is revoked at once (revoked_at set; nothing is deleted). The links
themselves are never printed.

    cd /app/backend && python3 tests/partner_links_check.py"""
import asyncio
import hashlib
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

import partner_panel  # noqa: E402
from owner_downloads import ARTIFACTS  # noqa: E402

BASE = next(line.split("=", 1)[1].strip().strip('"').rstrip("/") for line in open("/app/frontend/.env") if line.startswith("EXPO_PUBLIC_BACKEND_URL="))


async def main():
    client = AsyncIOMotorClient(os.environ["MONGO_URL"])
    db = client[os.environ["DB_NAME"]]
    ok = True
    try:
        async with httpx.AsyncClient(timeout=120) as web:
            for what, kind in partner_panel.LINKS.items():
                made = await partner_panel.mint(db, kind)
                left = (datetime.fromisoformat(made["expires_at"]) - datetime.now(timezone.utc)).total_seconds() / 86400
                r = await web.get(BASE + made["path"])
                want = ARTIFACTS[kind][0].read_bytes()
                good = r.status_code == 200 and hashlib.sha256(r.content).digest() == hashlib.sha256(want).digest() and 6.99 < left <= 7.0
                print(("PASS " if good else "FAIL ") + f"{what}: {r.status_code}, {len(r.content):,} bytes, {left:.2f} days, name {made['name']}")
                ok &= good
                token = made["path"].rsplit("/", 1)[-1]
                await db.owner_download_grants.update_one({"token_sha256": hashlib.sha256(bytes.fromhex(token)).hexdigest()},
                                                          {"$set": {"revoked_at": datetime.now(timezone.utc)}})
                gone = await web.get(BASE + made["path"])
                print(("PASS " if gone.status_code in (403, 404, 410) else "FAIL ") + f"{what}: revoked link answers {gone.status_code}")
                ok &= gone.status_code in (403, 404, 410)
    finally:
        client.close()
    return ok


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(main()) else 1)
