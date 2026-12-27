from acc_helpers import c
def test_rf_daily_loads():
    cl=c()
    for ex in ("JEE","NEET"):
        r=cl.get("/rf/daily",params={"exam":ex},headers={"X-Guest-Id":"tscheck-p119-rf"}); assert r.status_code==200, r.text[:200]
