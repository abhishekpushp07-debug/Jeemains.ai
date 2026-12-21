import gzip, json, os, uuid
import httpx
from pymongo import MongoClient

B = "http://localhost:8001/api/match/v1"
CH_P, CH_C = "jee-phy-11-laws-of-motion", "jee-chem-11-chemical-bonding-and-molecular-structure"
_db = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]
CREATED = []


def gid(tag):
    return f"tscheck-p91-{tag}-{uuid.uuid4().hex[:8]}"


def H(g):
    return {"X-Guest-Id": g}


def pack(ch):
    r = httpx.get(f"{B}/packs/{ch}", timeout=30)
    raw = r.content
    try:
        raw = gzip.decompress(raw)
    except Exception:
        pass
    return json.loads(raw)


def start_session(g, ch=CH_P, level=40):
    r = httpx.post(f"{B}/sessions", json={"chapter_id": ch, "level": level}, headers=H(g), timeout=30)
    if r.status_code == 201:
        CREATED.append(r.json()["session_id"])
    return r


def play(cfg, sets, seed=11):
    from features.match.engine import start
    from features.match.engine.core import DIRS, move, rng_next, seed_state
    s, _ = start(cfg, sets)
    rs, mv = seed_state(seed), []
    while not s["over"] and len(mv) < 1500:
        r, rs = rng_next(rs)
        mv.append(DIRS[int(r * 4)])
        s, _ = move(s, mv[-1], sets)
    return s, {"rules_version": cfg["rules_version"], "config": cfg, "moves": "".join(d[0].upper() for d in mv), "n": len(mv)}


def cleanup():
    if CREATED:
        _db["match_sessions"].delete_many({"session_id": {"$in": list(CREATED)}})
        CREATED.clear()
