# NEET dataset checks (iter 239): S N Agra / F.H. Agra split, duplicate merges, kinds, cities, NEET compare shape
import os
import re
import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
X = f"{BASE_URL}/api/rank/x"
H = {"X-WC-Build": "1", "X-WC-Type": "neet.12", "Content-Type": "application/json"}
UP = {"category": "GEN", "state": "Uttar Pradesh"}
BAD_CITY = {"hospital", "college", "research", "up", "u.p.", "u.p", "medical", "sciences", "institute", "of", "ch", "rr", "gt"}


def post(ep, body):
    return requests.post(f"{X}/neet/{ep}", json=body, headers=H, timeout=60)


@pytest.fixture(scope="module")
def cols():
    r = requests.get(f"{X}/neet/meta", headers=H, timeout=60)
    assert r.status_code == 200
    return r.json()["colleges"]


def find(cols, *words):
    return [c for c in cols if all(w.lower() in c["name"].lower() for w in words)]


def test_sn_agra_govt_and_fh_separate(cols):
    sn = [c for c in find(cols, "agra") if re.search(r"\bS\.? ?N\.?\b|sarojini", c["name"], re.I)]
    fh = [c for c in find(cols, "agra") if re.search(r"F\.? ?H\.?", c["name"])]
    print("SN:", [(c["id"], c["name"], c["kind"], c["city"]) for c in sn])
    print("FH:", [(c["id"], c["name"], c["kind"], c["city"]) for c in fh])
    assert len(sn) == 1 and sn[0]["kind"].lower().startswith("gov")
    assert fh and all(c["kind"] == "Private" for c in fh) and all(c["id"] != sn[0]["id"] for c in fh)
    up = post("college", {**UP, "id": sn[0]["id"]}).json()["rows"][0]
    dl = post("college", {"category": "GEN", "state": "Delhi", "id": sn[0]["id"]}).json()["rows"][0]
    assert up["path"].startswith("UP state quota") and up["final"]["close"] == 12213
    assert dl["path"].startswith("All India") and dl["final"]["close"] == 9027


def test_fh_agra_single_entry(cols):
    # KNOWN ISSUE iter239: UP lists the '(muslim Minority)' code separately -> 2 F.H. Agra cards (also Era's, Career, Integral, Teerthankar, D.J.)
    fh = [c for c in find(cols, "agra") if re.search(r"F\.? ?H\.?", c["name"])]
    assert len(fh) == 1, [c["name"] for c in fh]


@pytest.mark.parametrize("words", [("jhansi",), ("siddharthnagar",), ("lohia", "lucknow"), ("king george",)])
def test_single_entry(cols, words):
    hits = find(cols, *words)
    print(words, [(c["id"], c["name"], c["kind"], c["city"], c.get("programs")) for c in hits])
    assert len(hits) == 1


def test_kgmu_dental_single_entry(cols):
    # KNOWN ISSUE iter239: 170 'FACULTY OF DEN SCI, KG MED UNIV', 655 'KG Dental College' (Arunachal list), 1203 'Kg Dental College' (Tripura list)
    hits = [c for c in cols if c.get("state") == "Uttar Pradesh" and re.search(r"\bK\.? ?G\b", c["name"], re.I) and re.search(r"\bDEN", c["name"], re.I)]
    assert len(hits) == 1, [(c["id"], c["name"]) for c in hits]


@pytest.mark.parametrize("words,kind", [(("karpaga vinayaga",), "priv"), (("madhubani",), "priv"), (("mysore medical college",), "gov"), (("belagavi institute",), "gov")])
def test_kinds(cols, words, kind):
    hits = find(cols, *words)
    print(words, [(c["name"], c["kind"]) for c in hits])
    assert hits and all(c["kind"].lower().startswith(kind) for c in hits)


def test_no_bad_cities(cols):
    states = {"Uttar Pradesh", "Bihar", "Tamil Nadu", "Karnataka", "Kerala", "Maharashtra", "Gujarat", "Rajasthan", "West Bengal",
              "Madhya Pradesh", "Andhra Pradesh", "Telangana", "Odisha", "Punjab", "Haryana", "Assam", "Jharkhand", "Chhattisgarh"}
    bad = [(c["id"], c["name"], c["city"]) for c in cols
           if (c["city"] or "").strip().lower() in BAD_CITY or re.search(r"\d{6}", c["city"] or "")]
    st = [(c["id"], c["name"], c["city"]) for c in cols if (c["city"] or "") in states]
    blank = sum(1 for c in cols if not c["city"])
    print("bad:", bad[:30]); print("state-as-city:", len(st), st[:40]); print("blank:", blank)
    assert not bad


def test_neet_compare_rows(cols):
    sn = [c for c in find(cols, "agra") if re.search(r"\bS\.? ?N\.?\b|sarojini", c["name"], re.I)][0]
    kg = find(cols, "king george")[0]
    ai = [c for c in cols if "all india institute" in c["name"].lower() and "delhi" in c["name"].lower() or c["short"].lower() in ("aiims, new delhi",)]
    ids = [sn["id"], kg["id"], ai[0]["id"]]
    d = post("compare", {**UP, "ids": ids}).json()
    for it in d["items"]:
        print({k: it.get(k) for k in ("short", "kind", "city", "path", "first", "final", "y25", "branches")})
        assert it.get("path") and it.get("final")
    finals = [it["final"]["close"] for it in d["items"]]
    assert len(set(finals)) == 3 and d["items"][0]["path"].startswith("UP state quota")
