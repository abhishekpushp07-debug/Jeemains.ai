"""Sample shift papers of the 2027 Jan Attempt for the OWNER to look at on the preview (not part of the app, never run
by a test).

    python3 /app/backend/tests/shift_sample.py show    # lists five sample shifts (20-22 Jan 2027) in every card state
    python3 /app/backend/tests/shift_sample.py hide    # takes them back (listed: false). Nothing is deleted.

Each sample names a REAL paper of the website as its stand-in (a JEE Main 2026 PYQ paper), so "Start" / "Re-attempt"
opens a real paper page: starting it there is a real attempt on the account that taps it. The samples' own states
(Resume, Result, the first score and the rank) are made up and the same for every account on the preview: their Resume
and Result lead to no real attempt. Written into THIS machine's database only (the one in backend/.env), and shown only
by the workspace's own server (workspace.py), whatever the database holds. A real paper the website lists for the same
shift takes the sample's place by itself (shift_papers.sync_site)."""
import sys
import time
from pathlib import Path

from dotenv import dotenv_values
from pymongo import MongoClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import workspace


def paper(set_id, source, count, levels, of=75, minutes=180, maximum=300, mine=None):
    """`levels`: how many of its questions are Easy, Medium, Hard, Extremely hard (MADE UP, for the card's strip)."""
    return {"set_id": set_id, "source": source, "count": count, "of": of, "minutes": minutes, "maximum": maximum,
            "title": "Sample · " + set_id, "levels": dict(zip(("easy", "medium", "hard", "extreme"), levels)), "mine": mine or {}}


SAMPLES = {
    # A part of the paper, not yet taken: "MEMORY BASED · 62 / 75 sawaal", Start.
    "2027-01-20-s1": paper("jee-main-pyq-2026-04-08-s2", "memory", 62, (18, 24, 13, 7), minutes=149, maximum=248),
    # The whole paper, taken twice: the first attempt's score and its All India rank, Result + Re-attempt.
    "2027-01-20-s2": paper("jee-main-pyq-2026-04-06-s1", "memory", 75, (22, 28, 16, 9), mine={
        "attempt": {"id": "sample-attempt-0002", "status": "completed", "resumable": False}, "latest_result_id": "sample-attempt-0002",
        "attempt_count": 2, "first": {"score": 172, "maximum": 300, "rank": 123, "n": 4560}}),
    # NTA's paper, the first attempt marked but its rank not ready yet.
    "2027-01-21-s1": paper("jee-main-pyq-2026-04-06-s2", "official", 75, (20, 30, 15, 10), mine={
        "attempt": {"id": "sample-attempt-0003", "status": "completed", "resumable": False}, "latest_result_id": "sample-attempt-0003",
        "attempt_count": 1, "first": {"score": 201.5, "maximum": 300, "rank": None, "n": None}}),
    # 70 of 75 recalled, an attempt running: Resume.
    "2027-01-21-s2": paper("jee-main-pyq-2026-04-05-s1", "memory", 70, (21, 26, 15, 8), minutes=169, maximum=280, mine={
        "attempt": {"id": "sample-attempt-0004", "status": "active", "resumable": True}, "latest_result_id": None, "attempt_count": 1, "first": None}),
    # NTA's paper, not yet taken.
    "2027-01-22-s1": paper("jee-main-pyq-2026-04-05-s2", "official", 75, (24, 27, 14, 10)),
}


def main(what):
    env = dotenv_values(Path(__file__).resolve().parents[1] / ".env")
    if not workspace.own(env["MONGO_URL"]):  # a sample is never written into a database that is not the workspace's own
        sys.exit("This database is not the workspace's own: samples are for the preview only. Nothing was written.")
    db = MongoClient(env["MONGO_URL"])[env["DB_NAME"]]
    papers = db.shift_papers
    if what == "show":
        for sid, doc in SAMPLES.items():
            # Never over a paper the website itself listed for this shift.
            papers.update_one({"_id": sid, "from": {"$ne": "website"}},
                              {"$set": {**doc, "listed": True, "sample": True, "from": "sample", "updated_at": int(time.time())}}, upsert=False) \
                if papers.find_one({"_id": sid}) else papers.insert_one({"_id": sid, **doc, "listed": True, "sample": True, "from": "sample", "updated_at": int(time.time())})
            # The same paper by its own id, so its result on the preview shows the shift Rank Card.
            if not db.shift_sets.find_one({"_id": doc["set_id"], "from": "website"}):
                db.shift_sets.update_one({"_id": doc["set_id"]}, {"$set": {**{k: v for k, v in doc.items() if k != "mine"}, "shift": sid, "sample": True,
                                                                          "from": "sample", "updated_at": int(time.time())}}, upsert=True)
    elif what == "hide":
        papers.update_many({"_id": {"$in": list(SAMPLES)}, "sample": True}, {"$set": {"listed": False, "updated_at": int(time.time())}})
        # A sample's Rank Card goes with it: its paper id is pointed at no shift (the document stays).
        db.shift_sets.update_many({"_id": {"$in": [d["set_id"] for d in SAMPLES.values()]}, "sample": True}, {"$set": {"shift": "", "updated_at": int(time.time())}})
    else:
        sys.exit(__doc__)
    print([(d["_id"], d.get("source"), d.get("listed")) for d in papers.find({"sample": True}, {"source": 1, "listed": 1}).sort("_id", 1)])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
