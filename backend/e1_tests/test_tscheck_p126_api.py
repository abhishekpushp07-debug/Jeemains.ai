import json, re, subprocess, httpx, pytest
B="http://localhost:8001/api/rank/neet/state"
@pytest.mark.parametrize("q",[{"state":"KL"},{"state":"BR"},{"state":"KL","round":"P2"},{"state":"BR","round":"STRAY"},{"state":"MH"}])
def test_ok_and_private(q):
    r=httpx.get(B,params=q,timeout=30); assert r.status_code==200; j=r.json(); assert j["status"]=="ok"
    if "round" in q: assert {x[4] for x in j["rows"]}=={q["round"]}
    s=r.text.lower(); assert "applno" not in s and "roll" not in s and "sq2025_hints" not in s
    if q["state"]=="KL": assert not re.search(r"\b1[12]\d{5}\b", r.text)  # KEAM application numbers
def test_no_round_all_rounds():
    j=httpx.get(B,params={"state":"BR"}).json(); assert {x[4] for x in j["rows"]}>={"R1","R2","R3","STRAY"}
@pytest.mark.parametrize("q",[{"state":"ZZ"},{"state":"GJ"},{"state":"KL","round":"X9"},{}])
def test_unknown_not_500(q):
    r=httpx.get(B,params=q); assert r.status_code<500
def test_lookup_private():
    r=httpx.get(B+"/lookup",params={"state":"KL","air":30000}); assert r.status_code==200
    assert set(r.json())<= {"status","state","air","row_air","rank","to","source","line"}
@pytest.mark.parametrize("q",["state=KL","state=BR","state=MH"])
def test_size_gz(q):
    o=subprocess.run(["curl","-s","--compressed","-o","/dev/null","-w","%{size_download}",f"{B}?{q}"],capture_output=True,text=True).stdout
    assert int(o)<=60*1024, o
