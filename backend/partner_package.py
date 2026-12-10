"""The data package for the partner app (plan.md section 2): every Rapid Fire and Rank dataset as files, in one ZIP.

Built only when the owner asks (the "Partner app" panel), from the live data at that moment: the build first brings the
live data feed's snapshot up to date (partner_feed.scan_all), then writes that snapshot, so the package is exactly the
feed's version N of every dataset and the partner's server continues the feed from there (manifest.json: "feed_version").

In the ZIP:
  README.md                 what is where, and how to check the copy
  manifest.json             every dataset (version, items, set hash) and every file (path, bytes, sha256)
  SHA256SUMS                the same checksums, for `sha256sum -c SHA256SUMS`
  data/rf_cards.json|.csv   question cards, JEE and NEET (retired ones too, marked)
  data/rf_daily.json|.csv   All India Rapid daily sets
  data/rf_chapters/*.json   chapter lists
  data/rf_rules/*.json|.csv store, avatars, quests, badges, cups, leagues, bots and the other tables
  data/rank/*               the Rank data files as they are, and a CSV for every table inside them
  assets/...                every picture, sound and font
Never in it: any student's data (names, phones, scores, contacts), keys or passwords."""
import asyncio
import csv
import gzip
import hashlib
import io
import json
import logging
import os
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import partner_feed as pf

logger = logging.getLogger("jeelive")
CONTRACT = "jeelive.partner.package.v1"
OUT = pf.BACKEND / "partner_out"
ZIP_NAME = "JEELIVE_Partner_Package.zip"
ZIP = OUT / ZIP_NAME
LOCK_WAIT = 120  # seconds a build waits for a running scan to end
CARD_COLUMNS = ("id", "state", "exam", "syllabus", "subject", "chapter", "topic", "prompt", "options", "answer", "explain", "formula",
                "diagram", "review_status")
README = """# JEELIVE.AI data package for the partner app

Built {built} (UTC) from JEELIVE's live data. Contract: {contract}.

## Check the copy first
Every file is listed in `manifest.json` and `SHA256SUMS`. On a computer: `sha256sum -c SHA256SUMS` (every line must say OK).
A file that does not match was broken on the way: download the package again.

## What is where
- `data/rf_cards.json` / `.csv`: every Rapid Fire question card. `answer` is the 0-based position in `options`
  (0 = the first option). `state` is `live` or `retired` (a retired card is never dealt again; it stays for old results).
  `diagram`: drawn by the app from these numbers (the book, Part 1, explains every kind); `null` = no diagram.
- `data/rf_daily.json` / `.csv`: All India Rapid, the cards of each exam and day (`card_ids`, in order).
- `data/rf_chapters/`: the chapter lists (JEE: `chapters.json`, NEET: `neet_chapters.json`).
- `data/rf_rules/`: store, gem store, avatars, quests, badges, diamond milestones, rush tiers, cups, leagues, duels,
  daily, rooms, gangs, squads, social and bot names. Each `.json` is the exact table; lists also come as `.csv`.
- `data/rank/`: the Rank files exactly as JEELIVE uses them (`.json.gz` is gzip of JSON), and `<file>__<table>.csv`
  for every table inside them.
- `assets/app/...` and `assets/rf_art/...`: every picture, sound and font (names match the book, Part 6).

## Staying up to date
`manifest.json` → `datasets.<name>.feed_version` is the live data feed's version this package equals. Ask the feed for
`/api/partner/v1/feed/<name>/changes?since=<feed_version>` to get everything newer (the book, Part 5).
"""


def _flat(v):
    if v is None:
        return ""
    if isinstance(v, list) and all(not isinstance(x, (dict, list)) for x in v):
        return " | ".join(str(x) for x in v)
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False, sort_keys=True)
    return v


def to_csv(rows: list, columns=None) -> bytes:
    columns = list(columns or dict.fromkeys(k for r in rows for k in r))
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(columns)
    for r in rows:
        w.writerow([_flat(r.get(c)) for c in columns])
    return ("\ufeff" + buf.getvalue()).encode()  # BOM: Excel reads the Hindi / symbols right


def _tables(data) -> dict:
    """The tables inside a Rank file: every top-level list of objects."""
    if isinstance(data, list) and data and all(isinstance(x, dict) for x in data):
        return {"rows": data}
    if isinstance(data, dict):
        return {k: v for k, v in data.items() if isinstance(v, list) and v and all(isinstance(x, dict) for x in v)}
    return {}


async def snapshot(db) -> dict:
    """{dataset: [item rows]} from the feed's stored snapshot (data for JSON items, path for files), plus the versions."""
    out = {}
    for name in pf.DATASETS:
        out[name] = await db.partner_feed_items.find({"dataset": name}, {"_id": 0, "dataset": 0}).sort("id", 1).to_list(None)
    heads = {d["_id"]: d for d in await db.partner_feed_versions.find({}).to_list(None)}
    return {"items": out, "heads": heads}


def files_of(snap: dict) -> list:
    """[(path in the ZIP, bytes)] for every dataset."""
    items, files = snap["items"], []
    cards = [{**r["data"], "state": r["state"]} for r in items["rf_cards"]]
    files += [("data/rf_cards.json", pf.canonical(cards)), ("data/rf_cards.csv", to_csv(cards, CARD_COLUMNS))]
    daily = [{**r["data"], "state": r["state"]} for r in items["rf_daily"]]
    files += [("data/rf_daily.json", pf.canonical(daily)), ("data/rf_daily.csv", to_csv(daily, ("exam", "day", "state", "card_ids")))]
    files += [(f"data/rf_chapters/{r['id']}.json", pf.canonical(r["data"])) for r in items["rf_chapters"] if r["state"] == "live"]
    for r in items["rf_rules"]:
        if r["state"] != "live":
            continue
        files.append((f"data/rf_rules/{r['id']}.json", pf.canonical(r["data"])))
        d = r["data"]
        if isinstance(d, list) and d and all(isinstance(x, dict) for x in d):
            files.append((f"data/rf_rules/{r['id']}.csv", to_csv(d)))
        elif isinstance(d, list) and d and all(isinstance(x, str) for x in d):
            files.append((f"data/rf_rules/{r['id']}.csv", to_csv([{"name": x} for x in d])))
    for r in items["rank_tables"] + items["assets"]:
        if r["state"] != "live":
            continue
        raw = Path(r["path"]).read_bytes()
        if pf.digest(raw) != r["hash"]:
            raise RuntimeError(f"{r['id']} changed while the package was being built; build again")
        if r["id"].startswith("rank_data/"):
            rel = r["id"].removeprefix("rank_data/")
            files.append((f"data/rank/{rel}", raw))
            if rel.endswith((".json", ".json.gz")):
                data = json.loads(gzip.decompress(raw) if rel.endswith(".gz") else raw)
                stem = rel.removesuffix(".gz").removesuffix(".json")
                files += [(f"data/rank/{stem}__{k}.csv", to_csv(v)) for k, v in _tables(data).items()]
        else:
            files.append((f"assets/{r['id']}", raw))
    return files


def write_zip(files: list, heads: dict, built: str) -> dict:
    listed = [{"path": p, "bytes": len(b), "sha256": pf.digest(b)} for p, b in files]
    manifest = {"contract_version": CONTRACT, "feed_contract_version": pf.CONTRACT, "built_at_utc": built,
                "datasets": {n: {"about": about, "feed_version": int(heads.get(n, {}).get("version") or 0), "items": heads.get(n, {}).get("items", 0),
                                 "retired": heads.get(n, {}).get("retired", 0), "set_hash": heads.get(n, {}).get("hash")}
                             for n, about in pf.DATASETS.items()},
                "files": listed}
    extra = [("manifest.json", json.dumps(manifest, indent=1, ensure_ascii=False).encode()),
             ("README.md", README.format(built=built, contract=CONTRACT).encode())]
    sums = "".join(f"{pf.digest(b)}  {p}\n" for p, b in extra + files).encode()
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = ZIP.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p, b in extra + [("SHA256SUMS", sums)] + files:
            z.writestr(p, b)
    os.replace(tmp, ZIP)  # a half-written ZIP is never the one handed out
    payload = ZIP.read_bytes()
    return {"bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(), "files": len(files) + 3}


async def build(db, by: str = "owner") -> dict:
    """Bring the feed's snapshot up to date, then write the package. The panel shows the state (db.partner_package)."""
    await db.partner_package.update_one({"_id": "package"}, {"$set": {"state": "building", "started_at": datetime.now(timezone.utc), "by": by}},
                                        upsert=True)
    who, held = "package-" + uuid.uuid4().hex, []
    try:
        # Every dataset's scan lock, held until the ZIP is written: no scan can change the snapshot half-way through.
        for name in pf.DATASETS:
            for _ in range(LOCK_WAIT):
                if await pf.claim(db, name, who):
                    held.append(name)
                    break
                await asyncio.sleep(1)
            else:
                raise RuntimeError(f"A scan of {name} is still running. Please try again in a few minutes.")
        await pf.scan_all(db, held=who)
        snap = await snapshot(db)
        built = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        done = await asyncio.to_thread(lambda: write_zip(files_of(snap), snap["heads"], built))
        await db.partner_package.update_one({"_id": "package"}, {"$set": {"state": "ready", "built_at": datetime.now(timezone.utc), **done,
                                                                          "versions": {n: int(snap["heads"].get(n, {}).get("version") or 0) for n in pf.DATASETS}}})
        return done
    except Exception as e:  # noqa: BLE001 - the panel shows it; the last good package stays
        logger.exception("partner package build failed")
        await db.partner_package.update_one({"_id": "package"}, {"$set": {"state": "failed", "error": str(e)[:300]}})
        raise
    finally:
        for name in held:
            await pf.release(db, name, who)
