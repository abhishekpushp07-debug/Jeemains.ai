# NEET Rank estimate API (POST /api/rank/neet/estimate) over the public URL: marks/rank/percentile, qualify, validation, gate
import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
URL = f"{BASE_URL}/api/rank/neet/estimate"
H = {"X-WC-Build": "1", "X-WC-Type": "neet.12", "Content-Type": "application/json"}


def post(body, headers=H):
    return requests.post(URL, json=body, headers=headers, timeout=30)


def yr(d, y):
    return next(x for x in d["years"] if x["year"] == y)


# gate: the same as NEET's official tables (/api/rank/neet): a Witcircle build (X-WC-Build) with NEET switched on. The
# answer is public arithmetic on NTA's numbers, so the student's type is not asked (main agent's decision, iter235).
def test_gate_matches_the_official_tables():
    r = post({"mode": "marks", "value": 550}, headers={"X-WC-Build": "1"})
    t = requests.get(f"{BASE_URL}/api/rank/neet", headers={"X-WC-Build": "1"}, timeout=30)
    assert r.status_code == t.status_code == 200, (r.text, t.text)


def test_gate_without_any_headers():
    r = requests.post(URL, json={"mode": "marks", "value": 550}, timeout=30)
    print("no headers:", r.status_code, r.text[:200])
    assert r.status_code in (403, 404, 410)


# marks -> rank
def test_marks_550_ur():
    r = post({"mode": "marks", "value": 550, "category": "UR/EWS", "pwbd": False})
    assert r.status_code == 200, r.text
    assert "no-store" in r.headers.get("cache-control", "")
    d = r.json()
    assert d["estimate"] is True and [x["year"] for x in d["years"]] == [2026, 2025, 2024]
    y = yr(d, 2026)
    assert y["ok"] is True
    rk = y["rank"]
    assert rk["low"] <= rk["mid"] <= rk["high"]
    assert 35000 <= rk["mid"] <= 40000, rk
    assert abs(y["percentile"] - 98.12) < 0.05, y["percentile"]
    assert y["qualifies"] == {"ok": True, "cutoff": 213}
    assert y["candidates"] == 1999895
    y24 = yr(d, 2024)
    assert y24["ok"] is False and isinstance(y24.get("why"), str) and y24["why"]
    assert len(d["sources"]) == 5 and all(s["url"].startswith("https://") for s in d["sources"])
    print("550:", rk, y["percentile"], "2025:", yr(d, 2025).get("rank"), "2024 why:", y24["why"])


def test_marks_715_top():
    d = post({"mode": "marks", "value": 715}).json()
    assert yr(d, 2026)["rank"]["mid"] == 2


def test_marks_720_and_neg():
    d = post({"mode": "marks", "value": 720}).json()
    print("720:", [(x["year"], x["ok"], x.get("rank"), x.get("why")) for x in d["years"]])
    d = post({"mode": "marks", "value": -180}).json()
    print("-180:", [(x["year"], x["ok"], x.get("why")) for x in d["years"]])


def test_marks_200_qualify_by_category():
    d = post({"mode": "marks", "value": 200, "category": "UR/EWS"}).json()
    assert yr(d, 2026)["qualifies"] == {"ok": False, "cutoff": 213}
    d = post({"mode": "marks", "value": 200, "category": "OBC"}).json()
    assert yr(d, 2026)["qualifies"] == {"ok": True, "cutoff": 177}
    d = post({"mode": "marks", "value": 200, "category": "UR/EWS", "pwbd": True}).json()
    assert yr(d, 2026)["qualifies"] == {"ok": True, "cutoff": 194}


# rank -> marks
def test_rank_50000():
    d = post({"mode": "rank", "value": 50000}).json()
    m = yr(d, 2026)["marks"]
    assert m["low"] <= 535 <= m["high"] or m["mid"] == 535, m
    print("rank 50000:", [(x["year"], x.get("marks"), x.get("why")) for x in d["years"]])


def test_rank_25000():
    d = post({"mode": "rank", "value": 25000}).json()
    m = yr(d, 2026)["marks"]
    print("rank 25000:", m)
    assert 555 <= m["mid"] <= 580


# percentile -> rank
def test_percentile_995():
    d = post({"mode": "percentile", "value": 99.5}).json()
    assert yr(d, 2026)["rank"]["mid"] == 10000


@pytest.mark.parametrize("body", [
    {"mode": "marks", "value": 721}, {"mode": "marks", "value": 10.5}, {"mode": "rank", "value": 0},
    {"mode": "percentile", "value": 101}, {"mode": "marks", "value": 500, "category": "GEN"},
    {"mode": "foo", "value": 5}, {"mode": "marks", "value": "abc"}])
def test_validation_422(body):
    r = post(body)
    assert r.status_code == 422, r.text
    print(body, "->", r.json().get("detail") if isinstance(r.json().get("detail"), str) else "pydantic list")


def test_monotonic_rank():
    prev = 0
    for m in range(715, 150, -25):
        y = yr(post({"mode": "marks", "value": m}).json(), 2026)
        assert y["ok"], (m, y)
        assert y["rank"]["mid"] >= prev, (m, y["rank"], prev)
        prev = y["rank"]["mid"]
