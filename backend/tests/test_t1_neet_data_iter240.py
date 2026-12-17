# NEET dataset checks (iter 240): duplicate merges, UP minority codes merged, city clean-up, required separations (read-only)
import os
import re
import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
X = f"{BASE_URL}/api/rank/x/neet"
H = {"X-WC-Build": "1", "X-WC-Type": "neet.12", "Content-Type": "application/json"}


@pytest.fixture(scope="module")
def cols():
    r = requests.get(f"{X}/meta", headers=H, timeout=60)
    assert r.status_code == 200
    return r.json()["colleges"]


def rx(cols, pat, state=None, prog=None):
    p = re.compile(pat, re.I)
    return [c for c in cols if (p.search(c["name"]) or p.search(c["short"])) and (state is None or c.get("state") == state)]


def show(h):
    return [(c["id"], c["short"], c["kind"], c["city"], c.get("state")) for c in h]


# Duplicates that must now be a single entry
SINGLE = [
    ("kgmu_dental", r"(K\.? ?G\.?|king george).*(DEN|dental)|(DEN|dental).*(K\.? ?G\.?\b|king george)", "Uttar Pradesh"),
    ("r_ahmed_dental", r"R\.? ?Ahmed", None),
    ("lakhiram_raigarh", r"Lakhi ?Ram", None),
    ("siddhartha_vijayawada", r"Siddhartha Medical College, Vija", None),
    ("chapra_saran", r"medical college chapra|chapra \(saran\)", "Bihar"),
    ("lakhimpur_assam", r"Lakhimpur", "Assam"),
    ("asmc_lakhimpur_kheri", r"Lakhimpur", "Uttar Pradesh"),
    ("mahatma_vidur_bijnor", r"Vidur|Bijnor", "Uttar Pradesh"),
    ("kalyan_singh_bulandshahr", r"Kalyan Singh|Bulandshahr", "Uttar Pradesh"),
]


@pytest.mark.parametrize("name,pat,state", SINGLE, ids=[s[0] for s in SINGLE])
def test_single(cols, name, pat, state):
    h = rx(cols, pat, state)
    print(name, show(h))
    assert len(h) == 1, show(h)


def test_rims_imphal_mbbs_single(cols):
    h = [c for c in rx(cols, r"RIMS|Regional Institute of Medical", "Manipur")]
    print(show(h), [c.get("programs") for c in h])
    non_dental = [c for c in h if not re.search(r"dental|^DC\b", c["name"], re.I)]
    assert len(non_dental) == 1, show(h)


def test_siddhartha_has_mcc_and_ap_rows(cols):
    c = rx(cols, r"Siddhartha Medical College, Vija")[0]
    paths = {}
    for stt in ("Andhra Pradesh", "Delhi"):
        d = requests.post(f"{X}/college", json={"id": c["id"], "category": "GEN", "state": stt}, headers=H, timeout=60).json()
        paths[stt] = [r.get("path", "") for r in d["rows"]]
    print(paths)
    assert any(p.startswith("All India") for p in paths["Delhi"])
    assert any(p.startswith("AP") for p in paths["Andhra Pradesh"])


def test_mahatma_vidur_city_bijnor_and_has_state_rows(cols):
    c = rx(cols, r"Vidur|Bijnor", "Uttar Pradesh")[0]
    k = rx(cols, r"Kalyan Singh|Bulandshahr", "Uttar Pradesh")[0]
    assert c["city"] == "Bijnor" and k["city"] == "Bulandshahr", (c["city"], k["city"])
    for x in (c, k):
        d = requests.post(f"{X}/college", json={"id": x["id"], "category": "GEN", "state": "Uttar Pradesh"}, headers=H, timeout=60).json()
        paths = [r.get("path", "") for r in d["rows"]]
        print(x["short"], paths)
        assert any(p.startswith("UP state quota") for p in paths)


def test_must_stay_separate(cols):
    rani = rx(cols, r"Raniganj")
    raig = rx(cols, r"Raiganj")
    print(show(rani), show(raig))
    assert rani and raig and {c["id"] for c in rani}.isdisjoint({c["id"] for c in raig})
    assert all(c["kind"] == "Private" for c in rani) and all(c["kind"].lower().startswith("gov") for c in raig)
    dh = [c for c in rx(cols, r"Dhanalakshmi") if re.search(r"Perambalur", c["name"] + c["city"], re.I) and not re.search("dental", c["name"], re.I)]
    print(show(dh))
    assert len(dh) == 2


@pytest.mark.parametrize("pat", [r"F\.? ?H\.?.*Agra|Agra.*F\.? ?H\.?", r"\bEra", r"Integral", r"Teerthank.*Medical", r"Teerthank.*Dental", r"Career.*(Medical)", r"Career.*Dental", r"D\.? ?J\.? ?college Of Dental"])
def test_up_minority_once(cols, pat):
    h = rx(cols, pat, "Uttar Pradesh")
    print(pat, show(h))
    assert len(h) == 1, show(h)


def test_no_minority_cards(cols):
    h = [c for c in cols if re.search(r"minority", c["name"] + c["short"], re.I)]
    assert not h, show(h)


def test_city_and_name_cleanup(cols):
    bad = []
    for c in cols:
        city = c["city"] or ""
        if city in ("RR",) or re.search(r"Road|Vidyapeeth|C\.G\b", city) or (city and city[0].islower()):
            bad.append(("city", c["id"], c["short"], city))
        if c["name"].rstrip().endswith("&") or c["short"].rstrip().endswith("&"):
            bad.append(("name&", c["id"], c["short"]))
    print(bad)
    assert not bad


def test_counts(cols):
    print("colleges", len(cols))
    assert len(cols) == 1288
