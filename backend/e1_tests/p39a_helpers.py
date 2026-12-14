"""Phase 39a helpers: CLI importer against a scratch DB (live DB untouched unless a test says so)."""
import asyncio, copy, json, os, subprocess, sys
from pathlib import Path
from pymongo import MongoClient
sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv
load_dotenv("/app/backend/.env")
API = "http://localhost:8001/api"
SCRATCH = "tscheck_p39a_scratch"
MONGO = os.environ["MONGO_URL"]
LIVE_DB = os.environ["DB_NAME"]
V2 = Path("/app/backend/tests/fixtures/colleges/v2")
COLLS = ("colleges", "college_sections", "college_imports", "college_stories", "college_story_images", "college_images", "college_drawings")

def blocks(name="good_two.md"):
    t = (V2 / name).read_text()
    return [json.loads(b.split("\n```")[0]) for b in t.split("```json\n")[1:]]

def eng(): return copy.deepcopy(blocks()[0])
def med(): return copy.deepcopy(blocks()[1])

def scratch(fresh=True):
    from features.colleges import base as cb
    db = MongoClient(MONGO)[SCRATCH]
    if fresh:
        for c in COLLS: db.drop_collection(c)  # our own scratch DB only
        db.colleges.insert_many([dict(r) for r in cb.load()])
    return db

def cli(*args, db=SCRATCH):
    env = dict(os.environ, DB_NAME=db)
    return subprocess.run([sys.executable, "-m", "features.colleges.importer", *map(str, args)], cwd="/app/backend", env=env, capture_output=True, text=True, timeout=240)

def adb(fn, name=SCRATCH):
    from motor.motor_asyncio import AsyncIOMotorClient
    async def go():
        cl = AsyncIOMotorClient(MONGO)
        try: return await fn(cl[name])
        finally: cl.close()
    return asyncio.run(go())

def doc(cid):
    from features.colleges.router import college_doc
    return adb(lambda d: college_doc(d, cid))

def index(stream="engineering"):
    from features.colleges.router import build_index
    return adb(lambda d: build_index(d, stream))

def write(path, obj, fence=False):
    s = json.dumps(obj, ensure_ascii=False, indent=1)
    Path(path).write_text(f"Here you go:\n```json\n{s}\n```\n" if fence else s)
    return path
