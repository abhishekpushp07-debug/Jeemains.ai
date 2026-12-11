# Witcircle (plan v4) backend gates: public switches shape, NEET 410 gates, owner routes refused, control room headers.
import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
WC = {"X-WC-Build": "1", "X-WC-Type": "neet.12"}


@pytest.fixture(scope="module")
def s():
    return requests.Session()


# Switches: public shape
class TestSwitches:
    def test_shape(self, s):
        r = s.get(f"{BASE_URL}/api/app/switches")
        assert r.status_code == 200
        wc = r.json()["witcircle"]
        assert set(wc) == {"safe", "neet", "choose", "confirm", "brand"}
        assert all(isinstance(v, bool) for v in wc.values())

    def test_preview_defaults_off(self, s):
        wc = s.get(f"{BASE_URL}/api/app/switches").json()["witcircle"]
        assert wc == {"safe": False, "neet": True, "choose": True, "confirm": True, "brand": True}  # the owner's default: everything on


# NEET gates (server neet off): unmarked and marked NEET requests get 410; JEE works
class TestNeetGates:
    def test_catalog_jee_unmarked_ok(self, s):
        r = s.get(f"{BASE_URL}/api/rf/catalog", params={"exam": "JEE"})
        assert r.status_code == 200
        assert "Physics" in r.text

    def test_catalog_default_ok(self, s):
        assert s.get(f"{BASE_URL}/api/rf/catalog").status_code == 200

    def test_catalog_neet_unmarked_410(self, s):
        r = s.get(f"{BASE_URL}/api/rf/catalog", params={"exam": "NEET"})
        assert r.status_code == 410
        assert "archived" in r.json()["detail"]

    def test_catalog_neet_marked_switch_on_200(self, s):  # NEET is on by default (owner, 11 Dec 2026)
        r = s.get(f"{BASE_URL}/api/rf/catalog", params={"exam": "NEET"}, headers=WC)
        assert r.status_code == 200 and r.json()["exam"] == "NEET" and r.json()["subjects"]

    def test_cards_biology_unmarked_410(self, s):
        assert s.get(f"{BASE_URL}/api/rf/cards", params={"subject": "Biology"}).status_code == 410

    def test_cards_jee_ok(self, s):
        r = s.get(f"{BASE_URL}/api/rf/cards", params={"subject": "Physics", "limit": 2})
        assert r.status_code == 200

    def test_rank_neet_unmarked_410(self, s):
        assert s.get(f"{BASE_URL}/api/rank/neet").status_code == 410

    def test_rank_neet_marked_switch_on_200(self, s):  # NEET is on by default
        assert s.get(f"{BASE_URL}/api/rank/neet", headers=WC).status_code == 200

    def test_bad_build_mark_treated_old(self, s):
        assert s.get(f"{BASE_URL}/api/rf/catalog", params={"exam": "NEET"}, headers={"X-WC-Build": "abc", "X-WC-Type": "neet.12"}).status_code == 410


# Owner routes refuse without owner session
class TestOwnerRefused:
    @pytest.mark.parametrize("method,path,body", [
        ("GET", "/api/owner/witcircle/switches", None),
        ("POST", "/api/owner/witcircle/switches", {"neet": True}),
        ("GET", "/api/owner/witcircle/neet/chapters", None),
        ("POST", "/api/owner/witcircle/neet/chapters", {"items": [{"subject": "Biology", "chapter": "Plant Kingdom", "on": True}]}),
        ("GET", "/api/owner/witcircle/rank", None),
        ("POST", "/api/owner/witcircle/rank/check", {"id": "nta_result_2026"}),
        ("POST", "/api/owner/witcircle/rank/switch", {"id": "nta_result_2026", "on": True}),
    ])
    def test_refused(self, s, method, path, body):
        for extra in ({}, {"X-Owner-Panel": "1"}):
            r = s.request(method, f"{BASE_URL}{path}", json=body, headers=extra)
            assert r.status_code in (401, 403), f"{method} {path} {extra} -> {r.status_code} {r.text[:100]}"

    def test_switches_unchanged_after_refused_writes(self, s):
        wc = s.get(f"{BASE_URL}/api/app/switches").json()["witcircle"]
        assert wc["neet"] is True and wc["safe"] is False  # the owner's default, untouched by refused writes


# Control room page headers
class TestControlRoom:
    def test_headers(self, s):
        r = s.get(f"{BASE_URL}/api/owner/witcircle")
        assert r.status_code == 200
        h = r.headers
        csp = h.get("Content-Security-Policy", "")
        assert "script-src 'nonce-" in csp and "default-src 'none'" in csp and "frame-ancestors 'none'" in csp
        assert h.get("X-Frame-Options") == "DENY"
        assert "no-store" in h.get("Cache-Control", "")
        assert "noindex" in h.get("X-Robots-Tag", "")
        nonce = csp.split("'nonce-")[1].split("'")[0]
        assert f'nonce="{nonce}"' in r.text
        assert '<meta name="robots" content="noindex">' in r.text

    def test_nonce_changes(self, s):
        a = s.get(f"{BASE_URL}/api/owner/witcircle").headers["Content-Security-Policy"]
        b = s.get(f"{BASE_URL}/api/owner/witcircle").headers["Content-Security-Policy"]
        assert a != b

    def test_type_put_requires_pass(self, s):
        r = s.put(f"{BASE_URL}/api/rf/wc/type", json={"exam": "NEET", "cls": "12", "at": 1765400000000})
        assert r.status_code in (401, 403)
