"""Phase 51 (pocket d, REQ-1181/1182): the ONE-TIME representative image set for medical colleges.

12 images, generated once (owner/CTO decision 48q): 6 subjects x 2 flavours (government / private-deemed). Teen-safe, no
text, logos, gore or identifiable people. Stored in object storage like every college picture (WebP thumb / 720 / 1080)
and recorded in college_drawings as kind "representative" + generated: true, theme "rep:<subject>:<flavour>". They are
shown only in Hostel life / Campus life with a visible "Representative image" badge, never in the Campus story, never as
a college's hero. The one-time $ is booked in drafts/cost_ledger.jsonl (kind "images").

    python -m features.colleges.research.representative store      # once; idempotent (same bytes -> same keys)
"""
import asyncio
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[3] / "data" / "colleges"
LEDGER = DATA / "drafts" / "cost_ledger.jsonl"
BASE = "https://static.prod-images.emergentagent.com/jobs/85b19c14-2fc7-42c1-ba50-6c9a06467db9/images/"
MODEL = "gemini-3-pro-image-preview (nano-banana)"
USD_EACH = 0.134  # list price per generated 1K-2K image
SUBJECTS = {"hostel_room": "Hostel room", "hostel_corridor": "Hostel corridor", "mess": "Mess", "late_study": "Late-night study",
            "hospital_corridor": "Hospital corridor", "white_coat": "White-coat ceremony"}
SET = {
    ("hostel_room", "govt"): "9f8dae3a3eeeafd9c74b527b76ab3d8fe4e3aac930e7d069833d83e4064d9f61",
    ("hostel_corridor", "govt"): "b76e7fdd763d289408e20b042d6968f3bea9bd7293d04f3bffc47b56669baed0",
    ("mess", "govt"): "96fda154c61ab380defd9de189fce236855b235a13ebf863d8dc279c1f13a453",
    ("late_study", "govt"): "493c7349504217c26fbac1e7b03726e491117508d3c8c61b3d65e39b8d6f7c34",
    ("hospital_corridor", "govt"): "bf04431a21d12239a337623fe420102599a8ee1efc2e47c7a00344296834329e",
    ("white_coat", "govt"): "48965868639058b71a31c4dd5cfb161ab8df383cfbfaf735c01f9aee4da66e2d",
    ("hostel_room", "private"): "4373d2c1d10e8fdb49d408b05679f0a487f936c146aa831aeed8e476414dae15",
    ("hostel_corridor", "private"): "647208e96fe5cab65b436a82a7f8960423c49637a0692831fd89338538f55fba",
    ("mess", "private"): "b9b8f3e3e0a3c5cfcf3812a00fa7409952a0c75efe4a3ab88998b877db23eb25",
    ("late_study", "private"): "6ca66b7591a4c5e5d06cdee9121a1fe5e90244bb3697fe96a82bbab3493f95b1",
    ("hospital_corridor", "private"): "ae73e1749ef0211705c91055bbb9360116c06c00255f935982b160e9d9809326",
    ("white_coat", "private"): "e20e95228cddfe3735cc1c68531d58eccdf8b8787db7035dda3381c15943168b",
}
COLL = "college_drawings"
GOVT_TYPES = {"aiims", "jipmer", "govt medical", "institute of national importance", "central university", "state govt"}


def flavour(college_type: str | None) -> str:
    """Government look for government colleges and institutes of national importance; private look otherwise."""
    t = (college_type or "").lower()
    return "govt" if t in GOVT_TYPES or "govt" in t or "government" in t else "private"


async def store(db) -> list:
    from features.colleges import pictures as pp
    from features.colleges.story_pictures import colour
    out = []
    for (subject, fl), h in SET.items():
        theme = f"rep:{subject}:{fl}"
        old = await db[COLL].find_one({"theme": theme, "live": True}, {"_id": 0, "sha": 1})
        if old:
            out.append({"theme": theme, "status": "already stored"})
            continue
        made = pp.make(pp._download(BASE + h + ".jpeg"))
        stored = pp._store(f"representative/{subject}-{fl}", made)
        await db[COLL].insert_one({**stored, "theme": theme, "live": True, "kind": "representative", "generated": True, "subject": subject,
                                   "flavour": fl, "caption": SUBJECTS[subject], "colour": colour(stored["preview"]), "title": SUBJECTS[subject],
                                   "author": "Wit Cards (one-time generated set)", "license": "Representative image", "license_url": None,
                                   "source_page": None, "model": MODEL})
        out.append({"theme": theme, "status": "stored", "key": stored["key_mid"]})
    if any(o["status"] == "stored" for o in out):
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        with open(LEDGER, "a") as f:
            f.write(json.dumps({"kind": "images", "what": "Phase 51 one-time representative set", "model": MODEL, "images": len(SET),
                                "usd": round(USD_EACH * len(SET), 3), "note": "list price estimate; generated once"}) + "\n")
    return out


async def load(db) -> dict:
    """{(subject, flavour): record} of the live representative set."""
    return {(r["subject"], r["flavour"]): r async for r in db[COLL].find({"generated": True, "kind": "representative", "live": True, "subject": {"$exists": True}}, {"_id": 0})}


def main(argv: list) -> int:
    from features.colleges import photos
    if photos.OFF:  # Phase 55 (owner order): college photos are off; this step does not run
        print("photos are off (Phase 55 owner order): nothing to do")
        return 0
    if argv[:1] != ["store"]:
        print(__doc__)
        return 2
    from core.db import get_db
    print(json.dumps(asyncio.run(store(get_db())), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
