# Iter 28: gang-name abuse filter (API rejects obfuscated abuse; clean_name allows good names)
import os, sys, pytest, requests
from dotenv import load_dotenv
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
sys.path.insert(0, "/app/backend")
load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
from fastapi import HTTPException
from features.duels.gangs import clean_name

BAD = ['F*ck Gang', 'Fvck Gang', 'B*tch Gang', 'Ch*tiya', 'Ph*ck', 'f.u.c.k', 'B1tch', 'Sh!t Crew']
GOOD = ['Kshitij Squad', 'Scunthorpe', 'Therapists', 'Kuttappan Crew', 'Gandhi Fans', 'Night Owls', 'Peacock']


@pytest.fixture(scope="module")
def tok():
    r = requests.post(f"{BASE}/account/signin", json={"phone": T.phone(3), "pin": T.pin(3)})
    assert r.status_code == 200, r.text
    return r.json()["token"]


@pytest.mark.parametrize("name", BAD)
def test_api_rejects(tok, name):
    r = requests.post(f"{BASE}/rf/gangs", json={"name": name, "emblem": "lion"}, headers={"Authorization": f"Bearer {tok}"})
    assert r.status_code == 400, r.text
    assert r.json()["detail"] == "Please pick a different gang name."


@pytest.mark.parametrize("name", GOOD)
def test_clean_allows(name):
    assert clean_name(name) == name


@pytest.mark.parametrize("name", BAD + ["FUUUCK", "Madarch0d", "B.C. Squad", "Ch_tiya", "Bh0sdi"])
def test_clean_blocks(name):
    with pytest.raises(HTTPException):
        clean_name(name)
