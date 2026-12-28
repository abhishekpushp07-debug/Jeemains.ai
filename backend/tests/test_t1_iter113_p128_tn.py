# T1 iteration 113 (P128): Tamil Nadu state quota API + Karnataka reason + privacy / size checks.
import gzip
import json
import os
import re

import pytest
import requests
from dotenv import load_dotenv

load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api/rank/neet/state"


def get(**p):
    r = requests.get(BASE, params=p, timeout=30)
    assert r.status_code == 200
    return r


@pytest.fixture(scope="module")
def tn():
    return get(state="TN", course="MBBS").json()


# Meta / picker
class TestMeta:
    def test_tn_on_ka_off(self):
        m = requests.get(f"{BASE}/meta", timeout=30).json()
        s = {x["code"]: x for x in m["states"]}
        assert s["TN"]["on"] is True and "reason" not in s["TN"]
        assert s["KA"]["on"] is False
        assert "time out" in s["KA"]["reason"] and "Wayback" in s["KA"]["reason"]
        assert s["KA"]["link"].startswith("https://cetonline.karnataka.gov.in")

    def test_ka_answers_not_published(self):
        d = get(state="KA").json()
        assert d["status"] == "andaza" and d["andaza"]  # P130/130b (JRN-13051/13052/13056 supersede): RJ ON from its board site, UP/GJ/KA = labelled andaza


# TN view (no round, category, round)
class TestTN:
    def test_no_round_ok(self, tn):
        assert tn["status"] == "ok" and tn["rank_label"] == "TN merit rank (state)" and tn["close_label"] == "Last rank allotted"
        assert tn["info"] == "TN list candidate ki community chhaapti hai, seat ki category nahi"
        assert {r[4] for r in tn["rows"]} == {"R1", "R2", "R3", "STRAY"}

    def test_groups(self, tn):
        g = {x["key"]: x for x in tn["quota_groups"]}
        assert [x["key"] for x in tn["quota_groups"]] == ["GQ", "G75", "MQ"]
        assert g["GQ"]["label"] == "Government Quota" and g["GQ"]["rounds"] == ["R2", "R3"] and g["GQ"]["typed_rank"] is True
        assert g["G75"]["label"] == "7.5 % Govt school reservation" and g["G75"]["rank_label"] == "TN 7.5 % rank" and not g["G75"]["typed_rank"]
        assert g["MQ"]["rank_label"] == "TN Management Quota rank" and g["MQ"]["rounds"] == ["R1", "R2", "STRAY"]
        assert g["GQ"]["categories"][:7] == ["OC", "BC", "BCM", "MBC&DNC", "SC", "SCA", "ST"]
        for c in ("Management Quota", "Christian Minority", "Telugu Minority", "NRI"):
            assert c in g["MQ"]["categories"]
        assert "Provisional List of Candidates allotted on 03.11.2025" in g["GQ"]["sources"]["R3"]["title"]

    def test_groups_never_mixed(self, tn):
        g75 = [r for r in tn["rows"] if r[2].startswith("7.5")]
        assert g75 and all(r[2] == "7.5 % Govt school reservation" for r in g75)
        assert not any(r[2].startswith("Government Quota") and r[4] == "R1" for r in tn["rows"])  # GQ R1 isn't stored

    def test_no_cutoff_word(self, tn):
        s = json.dumps(tn).lower()
        assert "cut-off" not in s and "cutoff" not in s

    def test_category_oc(self):
        d = get(state="TN", course="MBBS", category="OC").json()
        assert d["status"] == "ok" and d["rows"] and all(r[3] == "OC" for r in d["rows"])

    def test_round_r3(self):
        d = get(state="TN", course="MBBS", round="R3").json()
        assert d["status"] == "ok" and d["rows"] and all(r[4] == "R3" for r in d["rows"])

    def test_bad_round_not_published(self):
        assert get(state="TN", course="MBBS", round="R9").json()["status"] == "not_published"

    def test_bds(self):
        d = get(state="TN", course="BDS").json()
        assert d["status"] == "ok" and d["rows"] and all(r[1] == "BDS" for r in d["rows"])

    @pytest.mark.parametrize("p", [{}, {"category": "OC"}, {"round": "R3"}, {"course": "BDS"}])
    def test_privacy_and_size(self, p):
        r = get(state="TN", **({"course": "MBBS"} | p))
        body = r.text
        d = r.json()
        txt = json.dumps(d["rows"]) + json.dumps(d["colleges"])
        assert not re.search(r"\d{9,}", txt) and "25UG" not in body
        assert len(gzip.compress(r.content)) <= 60_000

    def test_rows_sane(self, tn):
        for r in tn["rows"]:
            assert isinstance(r[5], int) and r[6] <= r[5] and r[7] >= 1 and r[0] in tn["colleges"]
