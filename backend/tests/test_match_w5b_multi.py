"""W5b backend contract (root 21 Dec): multi-chapter Match sessions on /api/match/v1/sessions. Live API on localhost (guest ids only)."""
import gzip
import json

import requests

from features.match import lint, multi
from features.match.engine import merge_content

B = "http://localhost:8001/api/match/v1"
H = {"X-Guest-Id": "pytest-guest-w5b-multi"}
TWO = ["jee-phy-11-motion-in-a-plane", "jee-phy-11-laws-of-motion"]


def test_single_chapter_config_unchanged():
    r = requests.post(f"{B}/sessions", headers=H, json={"chapter_id": TWO[1], "level": 40}, timeout=30)
    assert r.status_code == 201
    assert sorted(r.json()["config"]) == ["chapter_id", "cols", "content_hash", "level", "lives", "rows", "rules_version", "seed", "tuning"]


def test_validation():
    assert requests.post(f"{B}/sessions", headers=H, json={"chapter_ids": TWO, "chapter_id": TWO[0], "level": 40}, timeout=30).json()["error"]["code"] == "chapter_required"
    assert requests.post(f"{B}/sessions", headers=H, json={"level": 40}, timeout=30).json()["error"]["code"] == "chapter_required"
    assert requests.post(f"{B}/sessions", headers=H, json={"chapter_ids": TWO * 3, "level": 40}, timeout=30).status_code == 422  # 6 > 5
    assert requests.post(f"{B}/sessions", headers=H, json={"chapter_ids": [TWO[0], "jee-phy-99-nope"], "level": 40}, timeout=30).status_code == 404


def test_two_chapter_session_merged_and_replayed():
    j = requests.post(f"{B}/sessions", headers=H, json={"chapter_ids": TWO, "level": 100}, timeout=30).json()
    cfg = j["config"]
    assert cfg["chapter_ids"] == sorted(TWO) and cfg["chapter_id"] == sorted(TWO)[0] and cfg["content_hash"].startswith("sha256:")
    assert j["requested_level"] == 100 and cfg["level"] <= 100
    packs = []
    for ch in sorted(TWO):
        r = requests.get(f"{B}/packs/{ch}", timeout=30)
        assert r.status_code == 200
        body = json.loads(gzip.decompress(r.content)) if r.content[:2] == b"\x1f\x8b" else r.json()
        packs.append({"chapter": ch, "content_hash": body["version"], "sets": body["sets"], "ceiling": body["content_ceiling"]})
    assert cfg["level"] == min(100, *[p["ceiling"] for p in packs])  # content_ceiling = the lowest chosen chapter's
    assert cfg["excluded_set_ids"] == multi.exclusions(packs) and cfg["content_hash"] == multi.combined_hash(packs, cfg["excluded_set_ids"])
    content = merge_content(packs, cfg["excluded_set_ids"])
    ids = {x["set_id"] for x in content}
    assert set(j["dealt_set_ids"]) <= ids and not set(j["dealt_set_ids"]) & set(cfg["excluded_set_ids"])
    # never two sets of different chapters sharing an anchor or fact meaning in the merged pool
    owner = {}
    for x in content:
        for k in {("a", lint.akey(x["anchor"]["text"]))} | {("f", lint.fkey(f["text"])) for f in x["fact_pool"]}:
            assert owner.setdefault(k, x["chapter_id"]) == x["chapter_id"], (k, x["set_id"])
    f = requests.post(f"{B}/sessions/{j['session_id']}/finish", headers=H, json={"log": {"rules_version": cfg["rules_version"], "config": cfg, "moves": "ULDR" * 15, "n": 60}}, timeout=30)
    assert f.status_code == 200 and 0 < f.json()["verified"]["moves"] <= 60  # a game can end before the log does


def test_openapi_documents_chapter_ids():
    spec = requests.get("http://localhost:8001/api/openapi.json", timeout=30).json()
    props = spec["components"]["schemas"]["StartIn"]["properties"]
    assert "chapter_ids" in props and "chapter_id" in props
