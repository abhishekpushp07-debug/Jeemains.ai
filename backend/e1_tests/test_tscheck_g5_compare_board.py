import httpx
B="http://localhost:8001"
A933="8df58fba-f558-4e61-a122-b8bcbecc3cb4"; A054="5f3f63cf-0d8c-44eb-990d-3de3bb10acce"
def login(p,pin):
    c=httpx.Client(base_url=B,timeout=15); r=c.post("/api/auth/phone",json={"phone":p,"pin":pin}); assert r.status_code==200
    c.headers["Cookie"]="; ".join(f"{k}={v}" for k,v in r.cookies.items()); c.cookies.clear(); return c
def test_board_latest_key_and_ranks():
    c=login("6000000933","4821"); lb=c.get(f"/api/attempts/{A933}/leaderboard").json()["data"]
    assert lb["you"]["score"]==364
    rows=sorted(lb["rows"],key=lambda r:-r["score"])
    for a,b in zip(rows,rows[1:]):
        assert not (a["score"]>b["score"] and a["rank"]>=b["rank"]), f"rank order wrong: {rows}"
def test_compare_with_9000054054_matches_board():
    s=login("9000054054","5454"); me=s.get(f"/api/attempts/{A054}/leaderboard").json()["data"]["you"]
    assert me["score"]==364
    c=login("6000000933","4821")
    an=c.get(f"/api/attempts/{A933}/analysis",params={"mode":"comparative","compare":"user:"+me["handle"],"score_version":"latest"}).json()["data"]["compare"]
    assert an["available"], an.get("reason")
    assert an["profile"]["score"]==364 and an["gap"]==0
