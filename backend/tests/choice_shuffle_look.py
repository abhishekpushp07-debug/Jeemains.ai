"""Student Choice's "Random sawaal" for the OWNER to look at on the preview (not part of the app, never run by a test).

    python3 /app/backend/tests/choice_shuffle_look.py show    # the screen opens on the preview
    python3 /app/backend/tests/choice_shuffle_look.py hide    # it closes again. Nothing is deleted.

"Random sawaal" (tick chapters, then only say how many questions) opens for students when the website's door A says
"shuffle": true. Until the website has built its part, this row opens the screen on the workspace's own server only
(workspace.py), whatever the database holds: the chapters and their counts are the real ones, and the screen says
PREVIEW. "Haan, paper banao" still asks jeelive.ai, which makes the paper only once its part exists.
The row is written into THIS machine's database only (the one in backend/.env). The app's server keeps the chapter list
for two minutes: after show / hide, restart it (sudo supervisorctl restart backend) or wait."""
import sys
import time
from pathlib import Path

from dotenv import dotenv_values
from pymongo import MongoClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import workspace
from choice import LOOK_META


def main(what):
    if what not in ("show", "hide"):
        sys.exit(__doc__)
    env = dotenv_values(Path(__file__).resolve().parents[1] / ".env")
    if not workspace.own(env["MONGO_URL"]):  # the row is never written into a database that is not the workspace's own
        sys.exit("This database is not the workspace's own: the look is for the preview only. Nothing was written.")
    MongoClient(env["MONGO_URL"])[env["DB_NAME"]].rf_meta.update_one({"_id": LOOK_META}, {"$set": {"value": what == "show", "ts": time.time()}}, upsert=True)
    print(what, "done - restart the app's server or wait two to four minutes")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
