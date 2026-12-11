# The one-time card files are applied at every start in order (wc_card_fixes.json, wc_card_fixes_ncert.json,
# wc_card_fixes_art.json; backend/server.py). A card done by two files keeps both refs (fix_refs), so applying an earlier
# file again never undoes a later one: the figure card the picture check held stays held. Reads the live database; the
# second apply changes nothing, so nothing is written.
import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))
import wc_cards  # noqa: E402
import wc_neet  # noqa: E402
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

B = Path(__file__).resolve().parents[1]


def test_earlier_file_never_undoes_a_later_one():
    async def run():
        db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
        art = json.loads((B / "wc_card_fixes_art.json").read_text())
        held = [c["id"] for c in art["cards"] if c["action"] == "held"]
        done = [await wc_cards.apply_fixes(db, f) for f in (wc_cards.FIXES, wc_cards.FIXES_NCERT, wc_cards.FIXES_ART)]
        now = await wc_neet.held(db, fresh=True)
        loose = await db.rf_cards.count_documents({"fix_ref": {"$exists": True}, "$expr": {"$not": {"$in": ["$fix_ref", {"$ifNull": ["$fix_refs", []]}]}}})
        return done, held, now, loose
    done, held, now, loose = asyncio.run(run())
    assert done == [0, 0, 0], done  # every file already applied: nothing again
    assert loose == 0
    assert held and all(h in now for h in held), held


def test_every_file_names_its_checks():
    for f in (wc_cards.FIXES, wc_cards.FIXES_NCERT, wc_cards.FIXES_ART):
        d = json.loads(f.read_text())
        assert d["ref"] and d["checkers"] and d["cards"]
        assert {c["action"] for c in d["cards"]} <= {"fixed", "kept", "retired", "held"}
        assert len({c["ref"] if "ref" in c else d["ref"] for c in d["cards"]}) == 1
    refs = [json.loads(f.read_text())["ref"] for f in (wc_cards.FIXES, wc_cards.FIXES_NCERT, wc_cards.FIXES_ART)]
    assert len(set(refs)) == 3, refs
