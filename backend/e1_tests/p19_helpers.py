"""Phase 19 helpers: QA clock, t19 guests (test board only), key lookup."""
import subprocess
import time
import uuid

import httpx
import pymongo
from dotenv import dotenv_values

ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
B = "http://localhost:8001/api"
C = httpx.Client(timeout=30)


def guest():
    g = "t19tscheck" + uuid.uuid4().hex[:10]
    return {"X-Guest-Id": g}, "g:" + g


def clock(arg):
    subprocess.run(["python", "-m", "features.daily.qa_clock", arg], cwd="/app/backend", check=True, capture_output=True)
    time.sleep(1.3)


def start(h, exam="JEE"):
    return C.post(f"{B}/rf/daily/start", headers=h, json={"exam": exam})


def answer(h, i, choice=None, skip=False, exam="JEE"):
    return C.post(f"{B}/rf/daily/answer", headers=h, json={"exam": exam, "i": i, "choice": choice, "skip": skip})


def finish(h, exam="JEE"):
    return C.post(f"{B}/rf/daily/finish", headers=h, json={"exam": exam})


def key(exam, day, i):
    ids = M.rf_daily.find_one({"_id": f"{exam}:{day}"})["card_ids"]
    return M.content_cards.find_one({"id": ids[i]}, {"answer": 1})["answer"]


def wait(t):
    time.sleep(t.get("show_in_ms", 0) / 1000 + 0.1)
