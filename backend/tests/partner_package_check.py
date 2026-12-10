#!/usr/bin/env python3
"""Builds the partner data package from the preview's live data (as the owner's "Build the package now" does) and
checks it: the ZIP is whole, every checksum matches, every dataset and file of the manifest is there, and nothing in it
looks like a student's data or a key. Writes only what the build writes (the feed's snapshot and the package).

    cd /app/backend && python3 tests/partner_package_check.py"""
import asyncio
import hashlib
import json
import os
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

import partner_feed as pf  # noqa: E402
import partner_package as pp  # noqa: E402

STUDENT_KEYS = re.compile(r'"(phone|pin|pin_hash|password|uid|email|contacts|cookie|token|secret|key_sha256)"\s*:')
OK, BAD = [], []


def check(name, cond, info=""):
    (OK if cond else BAD).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{str(info)[:300]}]" if info and not cond else ""), flush=True)


async def main():
    client = AsyncIOMotorClient(os.environ["MONGO_URL"])
    db = client[os.environ["DB_NAME"]]
    try:
        done = await pp.build(db, "agent check")
        state = await db.partner_package.find_one({"_id": "package"})
    finally:
        client.close()
    check("the build says ready", state and state.get("state") == "ready", state)
    raw = pp.ZIP.read_bytes()
    check("the panel's sha256 is the file's", hashlib.sha256(raw).hexdigest() == done["sha256"])
    with zipfile.ZipFile(pp.ZIP) as z:
        check("the ZIP is whole", z.testzip() is None)
        names = set(z.namelist())
        manifest = json.loads(z.read("manifest.json"))
        sums = [line.split("  ", 1) for line in z.read("SHA256SUMS").decode().splitlines()]
        bad = [p for h, p in sums if hashlib.sha256(z.read(p)).hexdigest() != h]
        check(f"SHA256SUMS: every one of {len(sums)} lines matches", not bad, bad[:5])
        listed = {f["path"]: f for f in manifest["files"]}
        check("every file of the manifest is in the ZIP with its bytes and sha256",
              all(p in names and len(z.read(p)) == f["bytes"] and hashlib.sha256(z.read(p)).hexdigest() == f["sha256"] for p, f in listed.items()))
        check("the ZIP holds nothing the manifest does not list", names == set(listed) | {"manifest.json", "README.md", "SHA256SUMS"},
              sorted(names - set(listed))[:5])
        check("every dataset has a feed version", all(d["feed_version"] >= 1 for d in manifest["datasets"].values()), manifest["datasets"])
        cards = json.loads(z.read("data/rf_cards.json"))
        live = sum(1 for c in cards if c["state"] == "live")
        check("all the cards, retired ones kept and marked", len(cards) == manifest["datasets"]["rf_cards"]["items"] + manifest["datasets"]["rf_cards"]["retired"]
              and live == manifest["datasets"]["rf_cards"]["items"] and any(c["state"] == "retired" for c in cards), (len(cards), live))
        check("NEET cards are in it", any(c.get("exam") == "NEET" for c in cards))
        check("every asset is in it (fonts and design tokens too)", sum(1 for p in names if p.startswith("assets/")) == manifest["datasets"]["assets"]["items"]
              and "assets/app/website-2026-10-26/figtree-latin-700-normal.ttf" in names)
        check("every Rank file, and a CSV of its tables", all(f"data/rank/{n}" in names for n in ("comedk_2026.json", "bitsat_cutoffs.json", "jee_main_2026.json.gz"))
              and any(n.startswith("data/rank/") and n.endswith(".csv") for n in names))
        rules = {n.removeprefix("data/rf_rules/").removesuffix(".json") for n in names if n.startswith("data/rf_rules/") and n.endswith(".json")}
        check("every Rapid Fire table", rules == set(pf.rules()), sorted(set(pf.rules()) ^ rules))
        milestones = json.loads(z.read("data/rf_rules/diamond_milestones.json"))
        check("the diamond table says right answers in a row", milestones[0] == {"correct_in_a_row": 3, "diamond": "red"}, milestones[0])
        found = [p for p in names if p.endswith((".json", ".csv", ".md")) and STUDENT_KEYS.search(z.read(p).decode("utf-8", "replace"))]
        check("no file carries a student's or a key's field", not found, found[:5])
        csv_head = z.read("data/rf_cards.csv")[:3]
        check("the CSVs open right in a spreadsheet (byte-order mark)", csv_head == "\ufeff".encode())
    print(f"\n{len(OK)} passed, {len(BAD)} failed: {BAD}   ({done['bytes'] // 1024} KB, {done['files']} files)")
    return not BAD


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(main()) else 1)
