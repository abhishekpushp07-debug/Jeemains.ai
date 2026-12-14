import asyncio, httpx
from acc_helpers import *
def test_five_wrong_locks():
    cl=c(); p,d=make(cl)
    rs=[cl.post("/account/signin", json={"phone":p,"pin":"9999"}) for _ in range(5)]
    assert [r.status_code for r in rs[:4]]==[401]*4 and rs[4].status_code==429
    assert rs[4].json()["detail"]=="Please wait 15 min before trying again — or use Forgot PIN."
    assert cl.post("/account/signin", json={"phone":p,"pin":"1234"}).status_code==429
    drop(cl,d["token"],"1234")  # delete also uses pin limit; may be refused (residue ok, is_test)
def test_parallel_20_counts_at_most_5():
    cl=c(); p,d=make(cl)
    async def go():
        async with httpx.AsyncClient(base_url=API, timeout=60) as a:
            return await asyncio.gather(*[a.post("/account/signin", json={"phone":p,"pin":"9999"}, headers={"X-Forwarded-For":ip()}) for _ in range(20)])
    rs=asyncio.run(go())
    assert sum(r.status_code==401 for r in rs)<=4, [r.status_code for r in rs]
    lim=DB.auth_limits.find_one({"key":f"pin:{p}"})
    assert lim and lim.get("count",0)<=5, lim
