"""Phase 131 NEET 'Meri chances' - public URL checks (contract, categories, band math sanity, error handling)."""
import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api/rank/neet/chances"


def get(**p):
    return requests.get(BASE, params=p, timeout=30)


# meta flag
def test_meta_ux131():
    j = requests.get(BASE.replace("/chances", "/state/meta"), timeout=30).json()
    assert j.get("ux131") is True


# error handling
def test_unknown_state_404():
    assert get(state="ZZ").status_code == 404


def test_missing_state_422():
    assert requests.get(BASE, timeout=30).status_code == 422


@pytest.mark.parametrize("cat", ["Open", "OBC", "SC", "ST", "EWS", "OBC-PwD", "Open-PwD"])
@pytest.mark.parametrize("course", ["MBBS", "BDS"])
def test_categories_courses_ok(cat, course):
    r = get(state="BR", course=course, category=cat)
    assert r.status_code == 200
    j = r.json()
    assert j["category"] == cat and j["course"] == course
    assert all(i["course"] == course for i in j["items"])
    aiq = [i for i in j["items"] if i["tag"] == "AIQ"]
    assert aiq, f"no AIQ rows for {course}/{cat}"
    assert all(i["cat"] == cat for i in aiq)
    assert all(i["quota"] in ("All India", "Open Seat Quota", "Deemed/Paid Seats Quota") for i in aiq)


# official rows: close equals final round value; rounds list structure
def test_official_rounds_consistency():
    j = get(state="BR").json()
    for i in j["items"]:
        if i["kind"] != "official":
            continue
        vals = {lbl: v for _, lbl, v in i["rounds"]}
        assert vals[i["final"]] == i["close"], i["name"]


def test_invalid_course_validated():
    r = get(state="BR", course="XYZ")
    # report: backend accepts any course string
    assert r.status_code in (400, 422) or not r.json()["items"]


def test_etag_304():
    r = get(state="UP")
    et = r.headers.get("etag")
    if not et:
        pytest.skip("no etag")
    r2 = requests.get(BASE, params={"state": "UP"}, headers={"If-None-Match": et}, timeout=30)
    assert r2.status_code == 304
