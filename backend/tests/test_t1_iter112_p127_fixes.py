# P127 retest (iteration 112): the 4 fixes from iteration 111 + BR/KL/MH regression. Needs /tmp/wit_p127_preview_on.
import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api/rank/neet/state"


def get(**p):
    r = requests.get(BASE, params=p, timeout=30)
    assert r.status_code == 200
    return r.json()


# Fix 1: categories are the course's own seat types
@pytest.mark.parametrize("st,course", [("WB", "BDS"), ("WB", "MBBS"), ("MH", "BDS"), ("MH", "MBBS"), ("BR", "MBBS"), ("KL", "MBBS")])
def test_categories_have_rows_for_course(st, course):
    d = get(state=st, course=course)
    assert d["status"] == "ok"
    for c in d["categories"]:
        rows = get(state=st, course=course, category=c)["rows"]
        assert rows, f"{st} {course} category {c} has no rows"


def test_wb_bds_no_pwd():
    d = get(state="WB", course="BDS")
    assert not [c for c in d["categories"] if "PwD" in c], d["categories"]
    assert "UR" in d["categories"]


def test_wb_bds_empty_category_ok_rows_empty():
    d = get(state="WB", course="BDS", category="SC PwD")
    assert d["status"] == "ok" and d["rows"] == []
    assert d["rounds"] and d["categories"]


# Fix 2 (API side): the default seat type answers rows
@pytest.mark.parametrize("st,cat", [("MH", "OPEN"), ("BR", "UR · GENERAL"), ("KL", "SM"), ("WB", "UR")])
def test_default_category_rows(st, cat):
    d = get(state=st, course="MBBS", category=cat)
    assert d["status"] == "ok" and d["rows"]
    assert cat in d["categories"]
    assert all(r[3] == cat for r in d["rows"])


# Fix 3: MH every round has a line, and close_label says Last rank allotted
def test_mh_round_lines():
    for course in ("MBBS", "BDS"):
        d = get(state="MH", course=course, category="OPEN")
        r1 = next(r for r in d["rounds"] if r["key"] == "R1")
        assert r1.get("line") == "Last rank allotted · CAP Round 1 · official selection list", r1
        for r in d["rounds"]:
            assert r.get("line", "").startswith("Last rank allotted · "), r
        assert d.get("close_label") == "Last rank allotted"


# Fix 4: WB domicile note has no own "Domicile rules:" prefix
def test_wb_domicile_note():
    d = get(state="WB", course="MBBS", category="UR")
    note = d["domicile"].get("note", "")
    assert not note.lower().startswith("domicile rules"), note
    assert ("Domicile rules: " + note).rstrip(".") == "Domicile rules: WBMCC's official 2025 information bulletin"


# Regression: Bihar 4 rounds, Kerala P3 default
def test_bihar_rounds():
    d = get(state="BR", course="MBBS", category="UR · GENERAL")
    assert len(d["rounds"]) == 4, [r["key"] for r in d["rounds"]]
    assert {r[4] for r in d["rows"]} == {r["key"] for r in d["rounds"]}


def test_kerala_default():
    d = get(state="KL", course="MBBS", category="SM")
    assert d["final_round"] == "P3" and d["rows"]
