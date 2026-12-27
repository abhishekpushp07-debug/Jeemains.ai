# Phase 34a: story.v1 checker, importer, SVG pre-render and read API.
import copy
import json
import os
from pathlib import Path

import pytest
import requests
from dotenv import load_dotenv

from features.stories import svg
from features.stories.check import CheckError, check

load_dotenv("/app/frontend/.env")
API = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
LOCAL = "http://localhost:8001/api"
SAMPLES = Path("/app/content_kit/stories/samples")
GOOD = json.loads((SAMPLES / "jee-physics-11.json").read_text())


def problems(mut):
    """File-level problems refuse the file; a slide's problems flag only that slide and the other slides go on."""
    d = copy.deepcopy(GOOD)
    mut(d)
    try:
        out = check(d, render=svg.errors)
    except CheckError as e:
        return " | ".join(e.problems)
    assert out["flagged"] and len(out["slides"]) == len(d["slides"]) - len(out["flagged"])
    return " | ".join(x for f in out["flagged"] for x in f["problems"])


def test_samples_pass_the_checker_and_render():
    files = sorted(SAMPLES.glob("*.json"))
    assert len(files) == 14
    for f in files:
        d = check(json.loads(f.read_text()), render=svg.errors)
        assert len(d["slides"]) == 10 and not d["flagged"] and all(s["chapter_id"] for s in d["slides"]), f.name


@pytest.mark.parametrize("mut, words", [
    (lambda d: d.update(format="story.v2"), "format"),
    (lambda d: d.update(subject="Biology"), "subject"),
    (lambda d: d.update({"class": 13}), "class"),
    (lambda d: d["slides"][0].update(title="x" * 61), "max 60"),
    (lambda d: d["slides"][0].update(text="y" * 221), "max 220"),
    (lambda d: d["slides"][1].update(id=d["slides"][0]["id"]), "duplicate id"),
    (lambda d: d["slides"][1].update(text=d["slides"][0]["text"]), "same text"),
    (lambda d: d["slides"][0].update(chapter="Quantum Gravity"), "not a class 11 Physics chapter"),
    (lambda d: d["slides"][0].update(latex=r"\frac{1}{2"), "does not render"),
    (lambda d: d["slides"][0].update(latex=r"\notamacro x"), "does not render"),
    (lambda d: d["slides"][0].pop("latex"), "needs latex"),
    (lambda d: d["slides"][2].update(text="TODO: add the fact here"), "placeholder"),
    (lambda d: d["slides"][2].update(text="As an AI language model I think F = ma."), "placeholder"),
    (lambda d: d["slides"][3].update(kind="poem"), "kind"),
    (lambda d: d["slides"][3].update(source="http://x.org"), "https"),
])
def test_checker_refuses(mut, words):
    assert words in problems(mut)


def test_chatgpt_file_with_one_bad_latex_publishes_the_rest(tmp_path):
    """JRN-434: the good slides publish; the bad one is flagged with a plain reason. Scratch database, no storage."""
    from pymongo import MongoClient
    from features.stories.importer import import_file
    load_dotenv("/app/backend/.env")
    client = MongoClient(os.environ["MONGO_URL"])
    db = client["witcards_scratch_p34"]
    try:
        d = copy.deepcopy(GOOD)
        d["slides"][4]["latex"] = r"\frac{F}{m"
        f = tmp_path / "chatgpt.json"
        f.write_text(json.dumps(d))
        put = {}
        out = import_file(db, f, put=lambda name, data: put.__setitem__(name, data))
        assert out["status"] == "imported" and out["slides"] == 9
        assert [x["slide"] for x in out["flagged"]] == [5] and "does not render" in out["flagged"][0]["problems"][0]
        stored = db.story_rings.find_one({"id": "jee-physics-11"})
        assert len(stored["slides"]) == 9 and d["slides"][4]["id"] not in {s["id"] for s in stored["slides"]}
        assert all(s.get("svg") for s in stored["slides"] if s.get("latex"))
    finally:
        client.drop_database("witcards_scratch_p34")


def test_read_api_serves_every_ring_with_both_svg_looks():
    rings = requests.get(f"{API}/stories/rings", timeout=30).json()["rings"]
    assert len(rings) == 14 and {r["exam"] for r in rings} == {"JEE", "NEET"} and all(r["count"] >= 10 for r in rings)  # P116 triage (stale): rings grew to 36-40 stories
    d = requests.get(f"{API}/stories/ring/jee-physics-11", timeout=30).json()
    f = [s for s in d["slides"] if s["kind"] == "formula"]
    assert f and all(set(s["svg"]) == {"light", "navy"} for s in f)
    assert all(isinstance(v["width"], float) and 0 < v["height"] < 20 for s in f for v in s["svg"].values())  # sizes in ex, as numbers
    r = requests.get(LOCAL + f[0]["svg"]["navy"]["url"][4:], timeout=30)
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/svg+xml") and "immutable" in r.headers["cache-control"]
    assert b'fill="#FFFFFF"' in r.content or b"#FFFFFF" in r.content
    assert requests.get(f"{API}/stories/ring/jee-biology-11", timeout=30).status_code == 404
    assert requests.get(f"{API}/stories/svg/" + "0" * 24 + ".svg", timeout=30).status_code == 404


def test_reimport_of_the_same_file_is_unchanged():
    from pymongo import MongoClient
    from features.stories.importer import import_file
    load_dotenv("/app/backend/.env")
    # P119: a scratch database. This test used to import its 10-slide sample into the live DB, so the served NEET
    # botany-11 ring flipped to the sample on every suite run.
    client = MongoClient(os.environ["MONGO_URL"])
    db = client["witcards_scratch_p34_reimport"]
    try:
        put = lambda name, data: None  # noqa: E731  (no object-storage upload from a test)
        first = import_file(db, SAMPLES / "neet-botany-11.json", put=put)
        out = import_file(db, SAMPLES / "neet-botany-11.json", put=put)
        assert first["status"] == "imported" and out["status"] == "unchanged" and out["version"] == first["version"] >= 1
    finally:
        client.drop_database("witcards_scratch_p34_reimport")


# ---------- 34b: seen state on the account (a guest's merged once) ----------
def _guest():
    import uuid
    g = "t34s" + uuid.uuid4().hex[:12]
    assert requests.get(f"{API}/rf/shop", headers={"X-Guest-Id": g}, timeout=30).status_code == 200
    return {"X-Guest-Id": g}, g


def test_seen_is_kept_per_ring_and_guest_merges_once():
    import random
    from pymongo import MongoClient
    load_dotenv("/app/backend/.env")
    DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    URL = f"{API}/stories/seen/me"
    H, g = _guest()
    assert requests.get(URL, headers=H, timeout=30).json() == {"read": {}}
    r = requests.post(URL, headers=H, json={"ring": "jee-physics-11", "ids": ["newton-second", "work-energy"]}, timeout=30)
    assert r.status_code == 200 and sorted(r.json()["read"]["jee-physics-11"]) == ["newton-second", "work-energy"]
    r = requests.post(URL, headers=H, json={"ring": "jee-physics-11", "ids": ["work-energy", "ohm"]}, timeout=30)
    assert sorted(r.json()["read"]["jee-physics-11"]) == ["newton-second", "ohm", "work-energy"]  # a set, no repeats
    assert requests.post(URL, headers=H, json={"ring": "jee-biology-11", "ids": ["x1"]}, timeout=30).status_code == 422
    assert requests.post(URL, headers=H, json={"ring": "jee-physics-11", "ids": []}, timeout=30).status_code == 422
    assert requests.get(URL, timeout=30).status_code in (400, 401)
    phone = next(p for p in (f"600000{random.randint(2000, 9999):04d}" for _ in range(200)) if not DB.accounts.find_one({"phone": p, "deleted_at": None}))
    r = requests.post(f"{API}/account/create", headers={"X-Forwarded-For": f"10.{random.randint(1, 250)}.{random.randint(1, 250)}.{random.randint(1, 250)}"},
                      json={"name": "Tscheck Storyseen", "phone": phone, "pin": "1234", "pin2": "1234", "guest_id": g}, timeout=30)
    assert r.status_code == 201, r.text
    DB.accounts.update_one({"phone": phone, "deleted_at": None}, {"$set": {"is_test": True}})
    A = {"Authorization": f"Bearer {r.json()['token']}"}
    assert sorted(requests.get(URL, headers=A, timeout=30).json()["read"]["jee-physics-11"]) == ["newton-second", "ohm", "work-energy"]
    requests.post(URL, headers=H, json={"ring": "jee-maths-11", "ids": ["ap-sum"]}, timeout=30)  # the guest reads more later
    requests.post(f"{API}/account/merge", headers=A, json={"guest_id": g, "exam": "JEE"}, timeout=30)
    assert "jee-maths-11" not in requests.get(URL, headers=A, timeout=30).json()["read"]  # merged once only
