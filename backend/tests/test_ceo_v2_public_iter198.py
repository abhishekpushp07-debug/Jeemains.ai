# CEO data pipeline (iteration 198): Rapid Fire v2 summary/compare + contacts list, via the PUBLIC URL. Read-only GETs.
import json
import os
from datetime import datetime, timedelta

import pytest
import requests
from dotenv import dotenv_values, load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api"
TOKEN = dotenv_values('/app/backend/.env').get('CEO_API_TOKEN') or os.environ.get('CEO_API_TOKEN')
H = {"Authorization": f"Bearer {TOKEN}"}
ENV_KEYS = {"contract_version", "source", "generated_at_utc", "data_as_of_utc", "coverage_start", "evidence_state", "data"}
TODAY = datetime.utcnow() + timedelta(hours=5, minutes=30)
TO = TODAY.strftime("%Y-%m-%d")
FROM = (TODAY - timedelta(days=29)).strftime("%Y-%m-%d")


def g(path, headers=H, **params):
    return requests.get(BASE + path, headers=headers, params=params, timeout=60)


# --- auth
@pytest.mark.parametrize("path", ["/ceo/v2/rapid-fire/summary", "/ceo/v2/rapid-fire/compare", "/ceo/contacts/list"])
def test_auth_required(path):
    assert g(path, headers={}).status_code in (401, 403)
    assert g(path, headers={"Authorization": "Bearer wrong"}).status_code in (401, 403)


# --- rapid fire summary
def test_summary_contract():
    r = g("/ceo/v2/rapid-fire/summary", **{"from": FROM, "to": TO})
    assert r.status_code == 200, r.text
    assert "no-store" in r.headers.get("cache-control", "")
    b = r.json()
    assert ENV_KEYS <= set(b)
    assert b["contract_version"] == "jeelive.ceo.execution.v1" and b["source"] == "jlive_app"
    assert b["evidence_state"] in ("live", "stale", "partial", "unavailable")
    d = b["data"]
    assert d["from"] == FROM and d["to"] == TO and len(d["by_day"]) == 30
    for k in ("unique_signed_in_players", "completed_games", "unique_guest_identities", "by_day"):
        assert k in d
    modes = d.get("modes") or d.get("by_mode")
    print("mode key:", "modes" if "modes" in d else "by_mode", "data keys:", sorted(d))
    assert set(modes) == {"solo", "duel", "daily"}
    assert sum(modes.values()) == d["completed_games"]
    assert sum(x["games"] or 0 for x in d["by_day"]) == d["completed_games"]
    assert all(set(x) >= {"date", "players", "games"} for x in d["by_day"])


def test_summary_modes_key_is_by_mode():
    # The owner's contract (plan/plan.md) names it by_mode {solo, duel, daily}.
    d = g("/ceo/v2/rapid-fire/summary", **{"from": FROM, "to": TO}).json()["data"]
    assert set(d["by_mode"]) == {"solo", "duel", "daily"}, sorted(d)


def test_summary_before_coverage_null():
    start = (TODAY - timedelta(days=365)).strftime("%Y-%m-%d")  # the longest range allowed, ending today (was a fixed date)
    r = g("/ceo/v2/rapid-fire/summary", **{"from": start, "to": TO})
    assert r.status_code == 200, r.text
    b = r.json()
    cov = b["coverage_start"]
    assert cov and cov > start
    assert b["evidence_state"] == "partial"
    before = [x for x in b["data"]["by_day"] if x["date"] < cov]
    after = [x for x in b["data"]["by_day"] if x["date"] >= cov]
    assert before and all(x["players"] is None and x["games"] is None for x in before)
    assert all(isinstance(x["games"], int) for x in after)


def test_summary_fully_before_coverage_unavailable():
    r = g("/ceo/v2/rapid-fire/summary", **{"from": "2020-01-01", "to": "2020-01-31"})
    assert r.status_code == 200
    b = r.json()
    assert b["evidence_state"] == "unavailable"
    assert b["data"]["completed_games"] is None and b["data"]["unique_signed_in_players"] is None


@pytest.mark.parametrize("params", [
    {"from": "2026-13-01", "to": "2026-12-10"}, {"from": "abc", "to": "2026-12-10"},
    {"from": "2026-12-10", "to": "2026-12-01"}, {"from": "2025-01-01", "to": "2026-12-10"},
    {"from": "2026-02-30", "to": "2026-03-01"}])
def test_summary_bad_dates(params):
    r = g("/ceo/v2/rapid-fire/summary", **params)
    assert r.status_code in (400, 422), (params, r.status_code)
    r2 = g("/ceo/v2/rapid-fire/compare", **params)
    assert r2.status_code in (400, 422)


def test_summary_366_ok_367_rejected():
    to = datetime(2026, 12, 10)
    assert g("/ceo/v2/rapid-fire/summary", **{"from": (to - timedelta(days=365)).strftime("%Y-%m-%d"), "to": "2026-12-10"}).status_code == 200
    assert g("/ceo/v2/rapid-fire/summary", **{"from": (to - timedelta(days=366)).strftime("%Y-%m-%d"), "to": "2026-12-10"}).status_code in (400, 422)


def test_summary_players_distinct_not_sum():
    d = g("/ceo/v2/rapid-fire/summary", **{"from": FROM, "to": TO}).json()["data"]
    s = sum(x["players"] or 0 for x in d["by_day"])
    assert d["unique_signed_in_players"] <= s


def test_compare():
    r = g("/ceo/v2/rapid-fire/compare", **{"from": FROM, "to": TO})
    assert r.status_code == 200 and "no-store" in r.headers.get("cache-control", "")
    rows = r.json()["data"]["rows"]
    assert len(rows) == 30
    for x in rows:
        assert set(x) >= {"date", "old", "new", "why"}
        if x["old"] != x["new"] and x["new"]["games"] is not None:
            assert x["why"], x


@pytest.mark.parametrize("path", ["/ceo/overview", "/ceo/rapid/daily"])
def test_old_endpoints(path):
    r = g(path)
    assert r.status_code == 200, (path, r.status_code, r.text[:200])


# --- contacts list
def test_contacts_list_contract_privacy():
    r = g("/ceo/contacts/list", page=1, limit=100)
    assert r.status_code == 200, r.text
    assert "no-store" in r.headers.get("cache-control", "")
    b = r.json()
    assert ENV_KEYS <= set(b)
    d = b["data"]
    assert set(d) >= {"total", "page", "pages", "limit", "items"} and d["page"] == 1 and d["limit"] == 100
    assert len(d["items"]) <= 100
    txt = json.dumps(b).lower()
    for bad in ("saved_name", "contact_name", "display_name_saved", "\"kid\"", "phone_name"):
        assert bad not in txt
    for it in d["items"]:
        assert set(it) == {"phone", "shared_at", "shared_by", "already_student", "name"}, set(it)
        assert set(it["shared_by"]) == {"uid", "name"}
        if not it["already_student"]:
            assert it["name"] is None
    print("contacts total", d["total"], "items", len(d["items"]))


@pytest.mark.parametrize("params", [{"limit": 501}, {"page": 0}, {"limit": 0}, {"page": "x"}])
def test_contacts_list_bad(params):
    assert g("/ceo/contacts/list", **params).status_code == 422


def test_contacts_list_page_past_end():
    d = g("/ceo/contacts/list", page=9999, limit=500).json()["data"]
    assert d["items"] == []


def test_contacts_old():
    r = g("/ceo/contacts")
    assert r.status_code == 200 and "totals" in r.json()
