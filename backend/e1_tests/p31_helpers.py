"""Phase 31 helpers: scratch DB for CLI importer runs (preview DB never touched)."""
import asyncio, os, subprocess, sys
from pathlib import Path
import httpx
from pymongo import MongoClient
sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv
load_dotenv("/app/backend/.env")
API = "http://localhost:8001/api"
SCRATCH = "tscheck_p31_scratch"
FIX = Path("/app/backend/tests/fixtures/colleges")
MONGO = os.environ["MONGO_URL"]
LIVE_DB = os.environ["DB_NAME"]

def scratch_db(fresh=True):
    from features.colleges import base as cb
    db = MongoClient(MONGO)[SCRATCH]
    if fresh:
        for c in ("colleges", "college_sections", "college_imports"):
            db.drop_collection(c)  # only our own scratch DB
        db.colleges.insert_many([dict(r) for r in cb.load()])
    return db

def live_counts():
    db = MongoClient(MONGO)[LIVE_DB]
    return {c: db[c].count_documents({}) for c in ("colleges", "college_sections", "college_imports")}

def cli(*args):
    env = dict(os.environ, DB_NAME=SCRATCH)
    return subprocess.run([sys.executable, "-m", "features.colleges.importer", *map(str, args)], cwd="/app/backend", env=env, capture_output=True, text=True, timeout=180)

def doc(cid):
    from features.colleges.router import college_doc
    from motor.motor_asyncio import AsyncIOMotorClient
    async def go():
        cl = AsyncIOMotorClient(MONGO)
        try: return await college_doc(cl[SCRATCH], cid)
        finally: cl.close()
    return asyncio.run(go())
