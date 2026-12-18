"""Phase 111: the preview gets the one-time launch switches too; preview suites read that state instead of assuming every switch Off."""
import os
import httpx

BASE = os.environ.get("REACT_APP_BACKEND_URL") or open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0]


def _db():
    from dotenv import dotenv_values
    from pymongo import MongoClient
    e = dotenv_values("/app/backend/.env")
    return MongoClient(e["MONGO_URL"])[e["DB_NAME"]]


def launched():
    """True once launch_switches_v1 has run on the preview (its marker; read-only)."""
    return (_db().tejas_site_flags.find_one({"_id": "launch_switches_v1"}) or {}).get("state") == "done"


def flag_on(fid):
    return bool((_db().tejas_site_flags.find_one({"_id": fid}) or {}).get("on"))
