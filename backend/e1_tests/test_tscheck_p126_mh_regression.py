import gzip, json, httpx, pytest
@pytest.mark.parametrize("c",["MBBS","BDS"])
def test_mh_r1_unchanged(c):
    f=json.load(gzip.open("/app/backend/data/rank/neet_state/MH.json.gz"))  # pre-P127 R1 file (unchanged since P116)
    j=httpx.get("http://localhost:8001/api/rank/neet/state",params={"state":"MH","course":c,"round":"R1"},timeout=30).json()
    assert j["status"]=="ok" and j["rank_label"]=="AIR"
    assert sorted(map(json.dumps,j["rows"]))==sorted(json.dumps(r) for r in f["rows"] if r[1]==c and r[4]=="R1")
