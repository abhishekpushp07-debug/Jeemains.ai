# T1 iteration 114 (P128 retest): tie ranks (701A) reach the API, 1598 TN rows, MQ group structure, chip order, other states still serve.
import gzip
import json
import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv("/app/frontend/.env")
B = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api/rank/neet/state"
FILE = "/app/backend/data/rank/neet_state/TN.json.gz"
KEY = "TN068|MBBS|7.5 % Govt school reservation|SC|R2"


@pytest.fixture(scope="module")
def tn():
    return {c: requests.get(B, params={"state": "TN", "course": c}, timeout=30).json() for c in ("MBBS", "BDS")}


# data file: suffix rows kept
def test_file_has_1598_rows_and_printed_ranks():
    d = json.load(gzip.open(FILE))
    assert len(d["rows"]) == 1598
    assert d["printed_ranks"][KEY] == ["701A", "669"]
    assert any(r[:5] == ["TN082", "MBBS", "7.5 % Govt school reservation", "BCM", "R2"] for r in d["rows"])


# API: served rows count
def test_api_serves_1598_rows(tn):
    assert len(tn["MBBS"]["rows"]) + len(tn["BDS"]["rows"]) == 1598


# API: printed_ranks must be forwarded so the UI shows 701A (HIGH 1, UI side)
def test_api_forwards_printed_ranks(tn):
    pr = tn["MBBS"].get("printed_ranks") or {}
    assert pr.get(KEY) == ["701A", "669"], f"printed_ranks not in API response (keys: {sorted(tn['MBBS'])})"


def test_api_printed_ranks_with_filters():
    d = requests.get(B, params={"state": "TN", "course": "MBBS", "category": "SC", "round": "R2"}, timeout=30).json()
    assert (d.get("printed_ranks") or {}).get(KEY) == ["701A", "669"]


# MQ group structure
def test_mq_group(tn):
    g = {x["key"]: x for x in tn["MBBS"]["quota_groups"]}
    assert g["MQ"]["rounds"] == ["R1", "R2", "STRAY"]
    for c in ("Management Quota", "Christian Minority", "Telugu Minority", "NRI"):
        assert c in g["MQ"]["categories"]
    assert g["MQ"]["rank_label"] == "TN Management Quota rank"
    assert g["G75"]["categories"] == ["OC", "BC", "BCM", "MBC&DNC", "SC", "SCA", "ST"]


def test_nri_stray_empty_ok():
    d = requests.get(B, params={"state": "TN", "course": "MBBS", "category": "NRI", "round": "STRAY"}, timeout=30).json()
    assert d["status"] == "ok" and not [r for r in d["rows"] if r[2].startswith("Management Quota")]


# regression: other states still answer ok
@pytest.mark.parametrize("st", ["MH", "BR", "KL", "WB"])
def test_other_states_ok(st):
    d = requests.get(B, params={"state": st, "course": "MBBS"}, timeout=30).json()
    assert d["status"] == "ok" and len(d["rows"]) > 0
