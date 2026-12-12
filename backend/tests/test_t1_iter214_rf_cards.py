# T1 iteration 214: public GET /api/rf/cards for NEET (with Witcircle headers) and JEE; no factory bookkeeping fields.
import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
FORBIDDEN = ("added_at", "factory_out", "factory_out_at", "twin_of", "answer", "explain", "_id")
NEET_H = {"X-WC-Build": "1", "X-WC-Type": "neet"}


def _get(params, headers=None):
    return requests.get(f"{BASE_URL}/api/rf/cards", params=params, headers=headers or {}, timeout=60)


def _bad_fields(items):
    return sorted({k for c in items for k in FORBIDDEN if k in c})


# NEET pages
class TestNeetCards:
    @pytest.mark.parametrize("page", [1, 2, 5])
    def test_neet_pages(self, page):
        r = _get({"exam": "NEET", "page": page, "limit": 200}, NEET_H)
        assert r.status_code == 200, r.text[:300]
        d = r.json()
        assert d["page"] == page and d["total"] > 0 and isinstance(d["items"], list)
        if page <= d["pages"]:
            assert len(d["items"]) > 0
        assert all(c.get("exam") == "NEET" for c in d["items"])
        assert _bad_fields(d["items"]) == [], _bad_fields(d["items"])

    def test_neet_all_pages_no_bookkeeping(self):
        first = _get({"exam": "NEET", "page": 1, "limit": 200}, NEET_H).json()
        bad, n = set(), 0
        for p in range(1, first["pages"] + 1):
            r = _get({"exam": "NEET", "page": p, "limit": 200}, NEET_H)
            assert r.status_code == 200, (p, r.text[:200])
            items = r.json()["items"]
            n += len(items)
            bad |= set(_bad_fields(items))
        print("NEET total", first["total"], "walked", n, "bad", bad)
        assert n == first["total"]
        assert not bad, bad

    def test_neet_biology_subject(self):
        r = _get({"exam": "NEET", "subject": "Biology", "limit": 200}, NEET_H)
        assert r.status_code == 200, r.text[:300]
        assert r.json()["total"] > 0


# JEE pages (no headers)
class TestJeeCards:
    @pytest.mark.parametrize("page", [1, 3])
    def test_jee_pages(self, page):
        r = _get({"exam": "JEE", "page": page, "limit": 200})
        assert r.status_code == 200, r.text[:300]
        d = r.json()
        assert d["total"] > 0 and len(d["items"]) > 0
        assert all(c.get("exam") == "JEE" for c in d["items"])
        assert _bad_fields(d["items"]) == []

    def test_default_no_exam(self):
        r = _get({})
        assert r.status_code == 200
        assert r.json()["items"][0]["exam"] == "JEE"
