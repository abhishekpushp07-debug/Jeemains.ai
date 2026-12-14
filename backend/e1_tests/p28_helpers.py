import httpx, uuid, time
B = "http://localhost:8001/api"
MERI = {"exam": "jee", "rank": 15000, "category": "OBC-NCL", "female": True, "state": "Rajasthan"}
def guest(): return {"X-Guest-Id": "tscheck-p28-" + uuid.uuid4().hex[:12]}
def cut(**kw): return httpx.post(B + "/rank/cutoff", json={**MERI, **kw}, timeout=30)
