import httpx
U="http://localhost:8001/api/cron/maintenance"; J={"event":"schedule.triggered","run_id":"TEST_tscheck"}
def test_cron_rejects():
    assert httpx.post(U,json=J).status_code==401
    assert httpx.post(U,json=J,headers={"Authorization":"Bearer tscheck-fake"}).status_code==401
