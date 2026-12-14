import httpx
B="http://localhost:8001/api/colleges"
def test_medical_index_only_test_medical():
    r=httpx.get(B+"/index",params={"stream":"medical"},timeout=30); assert r.status_code==200
    d=r.json(); rows=d if isinstance(d,list) else d.get("colleges") or d.get("rows") or d.get("items")
    ids=[x["id"] for x in rows]; assert "test-medical" in ids and "test-engineering" not in ids
def test_engineering_story_contact_updates():
    r=httpx.get(B+"/test-engineering",timeout=30); assert r.status_code==200
    st={s["key"]:s for s in r.json()["stories"]}
    assert "campus" in st and "contact" in st and "updates" in st
    import json; c=json.dumps(st["contact"]["data"]); assert "@" in c and "http" in c
def test_medical_fees_clinical():
    st={s["key"]:s for s in httpx.get(B+"/test-medical",timeout=30).json()["stories"]}
    assert "clinical" in st and "fees" in st
    import json; f=json.dumps(st["fees"]["data"]).lower(); assert "bond" in f and "stipend" in f
def test_unknown_college_404():
    assert httpx.get(B+"/tscheck-nope-xyz",timeout=30).status_code==404
