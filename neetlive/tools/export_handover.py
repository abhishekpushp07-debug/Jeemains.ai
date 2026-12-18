"""What the Witcircle app gives neetlive.ai (17 Dec 2026): a read-only export of the live NEET data, made fresh each run.

Writes neetlive/exports/handover/<date>/ and neetlive/exports/NEETLIVE_Data_Handover.zip. Only the cards a NEET student
can play today: not retired, not held (wc_neet.held: the reviewed list, the checks' holds, owner / student holds and the
card factory's waiting cards) and in an open chapter. No student data, phone numbers, sessions or keys. Nothing in the
database is written or deleted; the 25 Oct neetlive-content.zip stays as it is.

    cd /app && python neetlive/tools/export_handover.py
"""
import asyncio
import collections
import hashlib
import json
import os
import re
import shutil
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

NEETLIVE = Path(__file__).resolve().parents[1]
APP = NEETLIVE.parent
sys.path.insert(0, str(APP / "backend"))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(APP / "backend" / ".env")
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

import wc_neet  # noqa: E402

TODAY = datetime.now(timezone.utc).strftime("%Y-%m-%d")
OUT = NEETLIVE / "exports" / "handover" / TODAY
ZIP = NEETLIVE / "exports" / "NEETLIVE_Data_Handover.zip"
GUIDE = APP / "memory" / "NEETLIVE_DATA_GUIDE.md"
REPLY = APP / "memory" / "NEETLIVE_REPLY_P108.md"
FETCH = NEETLIVE / "tools" / "fetch_pictures.py"
KEEP = ("id", "subject", "chapter", "topic", "prompt", "options", "answer", "explain", "formula", "diagram", "reveal", "year",
        "source", "provenance", "review_status")
# What each source allows (the guide, part 3), kept with every count. The owner cleared all four for public use on
# neetlive.ai on 17 Dec 2026 (own cards: yes; examside and NCERT: agreements made). A CC BY / CC BY-SA picture's licence
# is its author's, so it is listed on one linked credits page (no credit text on the card); public-domain and CC0 need none.
CLEARED = "Cleared by the owner for public use on neetlive.ai (17 Dec 2026)"
REUSE = {
    "witcircle-original": f"Witcircle's own cards. {CLEARED}.",
    "neet-pyq-examside": f"NTA past-paper question (AIPMT/NEET), text from questions.examside.com. {CLEARED}: agreement with examside.",
    "wikimedia-commons": f"Picture from Wikimedia Commons. {CLEARED}. Each picture's licence is its author's (pictures.json): "
                         "Shown with no credit text on the card; CC BY and CC BY-SA pictures (credit_needed: true) are listed on one "
                         "linked 'Picture credits' page; public domain and CC0 need none.",
    "ncert-exemplar": f"NCERT Exemplar question. {CLEARED}: agreement with NCERT.",
    "ncert-figure": f"NCERT textbook figure, lettered by Witcircle. {CLEARED}: agreement with NCERT.",
}


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")


def write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1, default=str) + "\n")


def licence_from(credit: str, pid: str) -> str:
    m = re.search(r"CC BY(-SA)? [\d.]+|CC0[\d. ]*|Public domain", credit or "", re.I)
    if m:
        return m.group(0).strip()
    return "© NCERT" if pid.startswith("ncert") or "NCERT" in (credit or "") else "see credit"


async def main():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    held = await wc_neet.held(db, fresh=True)
    waiting = wc_neet.waiting_now()
    open_ = await wc_neet.approved(db, fresh=True)
    holds = {h["_id"]: h async for h in db.wc_card_holds.find({})}
    by, held_rows, closed, pics = collections.defaultdict(list), [], 0, set()
    async for c in db.rf_cards.find({"exam": "NEET", "retired": {"$ne": True}}).sort("id", 1):
        cid, subject, chapter = c["id"], c.get("subject"), c.get("chapter")
        if cid in held:
            why = list(wc_neet.FILE_REASONS.get(cid, []))
            why += [f"{f.get('check')}: {f.get('why') or f.get('detail') or ''}".strip(": ") for f in wc_neet.FINDINGS.get(cid, [])]
            if holds.get(cid, {}).get("held"):
                why.append(holds[cid].get("reason") or holds[cid].get("why") or "held from a report")
            if cid in waiting:
                why.append("card factory: its batch or source is not on yet, or it is an older twin of a sourced card")
            held_rows.append({"id": cid, "subject": subject, "chapter": chapter, "why": [w for w in why if w] or ["held"]})
            continue
        if chapter not in open_.get(subject, set()):
            closed += 1
            continue
        card = {k: c[k] for k in KEEP if c.get(k) not in (None, "", [])}
        part = wc_neet.part_of(subject, chapter)
        if part:
            card["part"] = part
        card["class"] = wc_neet.class_of(subject, chapter)
        d = c.get("diagram")
        if isinstance(d, dict) and d.get("kind") == "picture":
            pics.add(d["picture"]["id"])
        by[(subject, chapter)].append(card)

    chapters = []
    for shown, names in wc_neet.SHOWN:
        subject = wc_neet.real_subject(shown)
        for i, ch in enumerate(names, 1):
            chapters.append({"subject": subject, "shown_as": shown, "order": i, "chapter": ch, "key": wc_neet.key_of(subject, ch),
                             "class": wc_neet.class_of(subject, ch), "open": ch in open_.get(subject, set()), "cards": len(by[(subject, ch)])})

    pictures = []
    async for p in db.wc_pictures.find({"_id": {"$in": sorted(pics)}}).sort("_id", 1):
        pid, credit = p["_id"], p.get("credit") or ""
        fig = await db.wc_factory_figures.find_one({"_id": pid}, {"licence": 1, "page": 1}) \
            or await db.wc_factory_figures_pc.find_one({"_id": pid}, {"licence": 1, "page": 1}) or {}
        lic = fig.get("licence") or licence_from(credit, pid)
        pictures.append({"id": pid, "sha": p.get("sha"), "w": p.get("w"), "h": p.get("h"), "type": p.get("type") or "image/webp",
                         "title": p.get("title"), "credit": credit, "licence": lic, "credit_needed": lic.upper().startswith("CC BY"),
                         "page": fig.get("page"), "path": f"/api/rf/pictures/{pid}?v={p.get('sha')}"})

    src, parts = collections.Counter(), collections.Counter()
    for (subject, chapter), cards in by.items():
        parts[wc_neet.part_of(subject, chapter) or subject] += len(cards)
        for c in cards:
            src[(c.get("source") or {}).get("id") or "witcircle-original"] += 1
    sources = [{"id": k, "cards": n, "reuse": REUSE.get(k, "See each card's source credit.")} for k, n in src.most_common()]

    OUT.mkdir(parents=True, exist_ok=True)
    for (subject, chapter), cards in sorted(by.items()):
        write(OUT / "cards" / f"{slug(subject)}__{slug(chapter)}.json", cards)
    write(OUT / "chapters.json", {"exam": "NEET UG", "subjects": ["Physics", "Chemistry", "Botany", "Zoology"],
                                  "note": "The shared chapter names: use exactly these (with subject) on every test, question and analysis.",
                                  "chapters": chapters})
    write(OUT / "held_cards.json", {"note": "Held cards: not in the cards folder and never to be shown until a person checks them.",
                                    "cards": held_rows})
    write(OUT / "pictures.json", {"note": "Fetch once with fetch_pictures.py. No credit text on the cards; list the credit of "
                                          "each picture with credit_needed: true on one linked 'Picture credits' page.",
                                  "pictures": pictures})
    write(OUT / "sources.json", {"sources": sources})
    shutil.copyfile(GUIDE, OUT / "README.md")
    shutil.copyfile(REPLY, OUT / "APP_TEAM_REPLY_P108.md")
    shutil.copyfile(FETCH, OUT / "fetch_pictures.py")
    total = sum(len(v) for v in by.values())
    files = sorted(p for p in OUT.rglob("*") if p.is_file() and p.name != "manifest.json")
    write(OUT / "manifest.json", {
        "product": "NEETLIVE.AI data handover from the Witcircle app", "generated_at": datetime.now(timezone.utc).isoformat(),
        "exam": "NEET UG", "includes_student_data": False, "includes_keys": False, "public_use": CLEARED,
        "counts": {"cards": total, "chapters": len(chapters), "open_chapters": sum(c["open"] for c in chapters),
                   "held_cards": len(held_rows), "cards_in_closed_chapters": closed, "pictures": len(pictures)},
        "cards_by_part": dict(parts.most_common()), "cards_by_source": dict(src.most_common()),
        "files": [{"path": str(p.relative_to(OUT)), "bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in files],
    })
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob("*")):
            if p.is_file():
                z.write(p, f"NEETLIVE_Data_Handover/{p.relative_to(OUT)}")
    print(json.dumps({"folder": str(OUT), "zip": str(ZIP), "zip_mb": round(ZIP.stat().st_size / 1e6, 2), "cards": total,
                      "by_part": dict(parts), "by_source": dict(src), "held": len(held_rows), "closed": closed,
                      "pictures": len(pictures), "chapters": len(chapters)}, indent=1))


if __name__ == "__main__":
    asyncio.run(main())
