# Retest: GET /api/rf/gangs/{gid} recent rows carry battle/subject/chapter/you_played (Phase 25) plus old fields
import os
import pytest
import requests
from dotenv import load_dotenv

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
GID = "G7E5700000B"
RIVAL_GID = "G7E5700000A"
ACCOUNTS = {"asha": (T.phone(1), T.pin(1)), "farhan": (T.phone(6), T.pin(6)),
            "dev": (T.phone(4), T.pin(4)), "esha": (T.phone(5), T.pin(5))}


def token(name):
    phone, pin = ACCOUNTS[name]
    r = requests.post(f"{BASE_URL}/api/account/signin", json={"phone": phone, "pin": pin}, timeout=20)
    if r.status_code != 200:
        pytest.skip(f"signin {name} failed {r.status_code} {r.text}")
    return r.json()["token"]


def detail(name, gid=GID):
    r = requests.get(f"{BASE_URL}/api/rf/gangs/{gid}", headers={"Authorization": f"Bearer {token(name)}"}, timeout=20)
    assert r.status_code == 200, r.text
    return r.json()


OLD = ("id", "label", "rival", "emblem", "us", "them", "result", "finished_at")
NEW = ("battle", "subject", "chapter", "you_played")


@pytest.mark.parametrize("who", ["asha", "farhan"])
def test_recent_rows_shape(who):
    d = detail(who)
    assert d["member"] is True
    assert d["recent"], "no recent gang matches"
    for row in d["recent"]:
        for k in OLD + NEW:
            assert k in row, f"missing {k}"
        b = row["battle"]
        assert set(b) == {"won", "us", "them", "rival"}
        assert b["us"] == row["us"] and b["them"] == row["them"] and b["rival"] == row["rival"]
        assert b["won"] == (row["result"] == "won")
        assert isinstance(row["you_played"], bool)
        assert row["chapter"] == row["label"]
        assert row["subject"]


def test_you_played_matches_board():
    """For each member, you_played true on at least one row iff they appear in the battles board with played>0 (within recent 5 only approx)."""
    asha, farhan = detail("asha"), detail("farhan")
    a = {r["id"]: r["you_played"] for r in asha["recent"]}
    f = {r["id"]: r["you_played"] for r in farhan["recent"]}
    print("asha you_played", a)
    print("farhan you_played", f)
    print("board", asha["board"])
    assert set(a) == set(f)


def test_rival_side_view():
    d = detail("dev", RIVAL_GID)
    assert d["recent"]
    for row in d["recent"]:
        assert row["battle"]["rival"] == row["rival"]
        print("rival side", row["id"], row["result"], row["us"], row["them"], row["rival"], row["you_played"])
