"""Made-up question tags for the OWNER to look at on the preview (not part of the app, never run by a test).

    python3 /app/backend/tests/tags_sample.py show    # tags for the chapter test "08 Redox Reactions" (16 questions)
    python3 /app/backend/tests/tags_sample.py hide    # takes them back (listed: false). Nothing is deleted.

The paper is a real chapter test of the website (set 832b6608-…); the tags, the notes, the highlight cards and the "JEE
Main" question under Q3 are MADE UP, to show the five shapes. Written into THIS machine's database only (the one in
backend/.env), and read only by the workspace's own server (workspace.py), whatever the database holds. The day the
website's own door answers for this paper, its answer is shown instead (question_tags.load).
The app's server keeps a paper's answer for five minutes: after show / hide, restart it (sudo supervisorctl restart
backend) or wait."""
import sys
import time
from pathlib import Path

from dotenv import dotenv_values
from pymongo import MongoClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import workspace

SET_ID = "832b6608-0575-545a-b906-cf7beecccbee"
Q = ["ac1bc9bf-c47c-5185-96d2-b908410c5825", "396d0ee5-5633-55ff-8336-59730fa525ec", "9e5de87a-87b1-5f20-893b-8f876409bf62", "77e6f3af-082e-5db6-aae3-79708be3a995",
     "9845326d-2ca9-5973-99a2-d34c1a2e11ec", "26207fd0-226a-5120-9e48-8666869a978c", "421d4c3e-307e-5d65-86b2-2abcdea04cc5", "7c91ad73-e7b9-53ee-b7f5-b7e703405462",
     "6afce752-7629-54af-9c3d-992ddd5ef6a0", "3dc16ad9-fe0b-5d7d-9942-ad54d3e2d9e7", "8ce11686-55bc-5b0f-a024-b3af543d293f", "2b7bfab8-51d4-5d43-af38-8859b54a6e10",
     "66f258a1-f6fb-5d4f-aec0-7593979a5c2a", "f0b2840a-297c-5e48-abdf-049fb972ca9f", "1b2bbbdf-ffd3-51a9-9950-41b92cc21830", "bf59761b-1790-5430-9a96-92abff90e622"]
TOPIC = ["Redox titration", "Redox titration", "Oxidation number", "Oxidation number", "Balancing redox", "Balancing redox", "Redox titration", "Oxidation number",
         "Disproportionation", "Disproportionation", "Balancing redox", "Electrode potential", "Electrode potential", "Oxidation number", "Redox titration", "Balancing redox"]
TYPE = ["Numerical", "Numerical", "Conceptual", "Conceptual", "Formula based", "Formula based", "Numerical", "Conceptual",
        "Conceptual", "Statement based", "Formula based", "Numerical", "Conceptual", "Statement based", "Numerical", "Formula based"]
NCERT = {2: "NCERT ki line", 3: "NCERT ki line", 7: "NCERT ki line", 8: "NCERT example", 9: "NCERT ki line", 13: "NCERT example"}  # by place from 0
# MADE UP as well: one of the four levels for each question (5 Easy, 5 Medium, 4 Hard, 2 Extremely hard), to show the
# four levels in Analysis and Solutions. A real paper's levels come in the website's own analysis.
LEVEL = ["easy", "medium", "easy", "hard", "medium", "extreme", "easy", "medium", "hard", "easy", "medium", "hard", "extreme", "easy", "medium", "hard"]
JEE = {"text": "SAMPLE (made up): The oxidation number of chromium in $K_2Cr_2O_7$ is", "options": ["+3", "+6", "+7", "+12"], "correct": "B",
       "solution": "SAMPLE (made up): $2(+1) + 2x + 7(-2) = 0$, so $x = +6$."}


def body():
    rows = []
    for i, qid in enumerate(Q):
        tags = {"topic": TOPIC[i], "type": TYPE[i]}
        if i in (0, 1, 6):
            tags["skill"] = ["Calculation", "Mole concept"]
        if i in NCERT:
            tags["ncert_line"] = NCERT[i]  # a name the app was never told about: shown under its own name
        row = {"question_id": qid, "tags": tags, "level": LEVEL[i]}
        if i == 1:
            row["notes"] = [{"title": "Common mistake", "text": "SAMPLE (made up): the n-factor of $K_2Cr_2O_7$ in acid is 6, not 3. Each Cr goes from +6 to +3 and there are two of them."}]
        if i == 2:
            row["matched"] = [{"shift": "2027-01-22-s1", "n": 4, "tag": "Same concept", "jee": JEE}]
        rows.append(row)
    return {"updated_at": int(time.time()), "questions": rows,
            "cards": [{"title": "NCERT se seedhe", "text": f"{len(NCERT)} sawaal NCERT ki line ya example se (sample)", "question_ids": [Q[i] for i in NCERT]},
                      {"title": "JEE Main 2027 mein aaya", "text": "1 sawaal 22 Jan · Shift 1 jaisa (sample)", "question_ids": [Q[2]]}]}


def main(what):
    env = dotenv_values(Path(__file__).resolve().parents[1] / ".env")
    if not workspace.own(env["MONGO_URL"]):  # a sample is never written into a database that is not the workspace's own
        sys.exit("This database is not the workspace's own: samples are for the preview only. Nothing was written.")
    tags = MongoClient(env["MONGO_URL"])[env["DB_NAME"]].question_tags
    if what == "show":
        tags.update_one({"_id": SET_ID}, {"$set": {"body": body(), "sample": True, "listed": True, "ts": time.time()}}, upsert=True)
    elif what == "hide":
        tags.update_one({"_id": SET_ID, "sample": True}, {"$set": {"listed": False, "ts": time.time()}})
    else:
        sys.exit(__doc__)
    print(what, "done for", SET_ID, "- restart the app's server or wait five minutes")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
