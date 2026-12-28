import re, subprocess, pytest
from p126_spot import br_check, kl_check, D
@pytest.mark.parametrize("rnd",["R2","R3","STRAY"])
def test_br_rows_match_pdf(rnd):
    bad=[x for x in br_check(rnd,5,1261) if not x[0]]; assert not bad, bad
@pytest.mark.parametrize("rnd",["P1","P2","P3"])
def test_kl_rows_match_final_pdf(rnd):
    bad=[x for x in kl_check(rnd,5,1261) if not x[0]]; assert not bad, bad
def _pairs():
    t=subprocess.run(["pdftotext","-layout",D+"KL_mbbsranklist.pdf","-"],capture_output=True,text=True).stdout
    return {int(a):int(b) for a,b in re.findall(r"\d+\.\s+\d{7}\s+\d+\s+(\d+)\s+(\d+)",t)}
@pytest.mark.parametrize("air",[5000,20000,100000])
def test_kl_lookup_matches_ranklist(air):
    import httpx
    j=httpx.get("http://localhost:8001/api/rank/neet/state/lookup",params={"state":"KL","air":air}).json()
    p=_pairs(); assert j["status"]=="ok"; assert j["row_air"]<=air and p[j["row_air"]]==j["rank"]
    assert j["row_air"]==max(a for a in p if a<=air)
