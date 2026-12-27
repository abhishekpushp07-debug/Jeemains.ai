"""P117 REQ-11702 / JRN-11702: the IDOR sweep. Every route with a path id is read from the live /api/openapi.json, so a new route
fails this test until it is classified. Player A (a fresh guest) makes one of each private thing it can make cheaply; player B (another
fresh guest) then calls every route on A's ids with a schema-valid body. B must be refused (403/404/409) and never see A's id.
Routes whose id names a public catalog item (chapters, cards, colleges, art, legal ...) are listed in PUBLIC with the reason."""
import re
import uuid

import pytest
import requests

B = "http://localhost:8001"
CH = "jee-phy-11-laws-of-motion"
# id names -> what A makes. Anything else with a path id must be in PUBLIC or OTHER_GUARDED.
PRIVATE = {"session_id": "m_sid", "sid": "rf_sid", "did": "rf_did", "gid": "rf_gid", "room_id": "m_room", "cup_id": "m_cup"}
PUBLIC = {  # path prefix -> why anyone may read it
    "/api/content/": "syllabus catalog", "/api/witcards/": "card catalog and figures", "/api/match/v1/packs/": "Match content packs",
    "/api/match/v1/cards/": "Match card catalog", "/api/rf/pictures/": "question figures", "/api/rf/art/": "app art",
    "/api/rank/": "rank tools on public data", "/api/colleges/": "college pages", "/api/art/": "app art", "/api/stories/": "stories catalog",
    "/api/legal/": "public legal pages", "/api/rf/players/": "public player card (name, level, scores) and head-to-head",
    "/api/rf/friends/code/": "friend-code lookup shows only the public player card", "/api/match/v1/gangwars/record/": "public gang record",
}
# Routes whose id is the caller's own relation or a capability code; each checks the session user itself (covered by their phase tests).
OTHER_GUARDED = {
    "/api/rf/friends/{pid}", "/api/rf/friends/{pid}/remove", "/api/rf/blocks/{pid}",  # acts on the caller's own friend/block list
    "/api/rf/cups/reminder/{nid}/done",  # the caller's own notice
    "/api/match/v1/gangwars/{war_id}/join", "/api/match/v1/gangwars/{war_id}/start",  # gang membership checked
    "/api/rf/challenges/{cid}", "/api/rf/challenges/{cid}/accept", "/api/rf/challenges/{cid}/decline", "/api/rf/challenges/{cid}/start",
    "/api/rf/challenges/{cid}/cancel",  # invitees only (phase 37 tests)
    "/api/rf/cups/{cid}", "/api/rf/cups/{cid}/join", "/api/rf/cups/{cid}/leave", "/api/rf/cups/{cid}/start",  # cup membership / code
    "/api/match/v1/duels/{duel_id}", "/api/match/v1/duels/{duel_id}/h2h", "/api/match/v1/duels/{duel_id}/watch",
    "/api/match/v1/duels/{duel_id}/progress", "/api/match/v1/duels/{duel_id}/checkpoint", "/api/match/v1/duels/{duel_id}/finish",
    "/api/match/v1/duels/{duel_id}/forfeit", "/api/match/v1/duels/{duel_id}/rematch",  # seat checked (test_phase117_ws + phase 98)
}
VIEW_OK = {("get", "/api/match/v1/cups/{cup_id}")}  # spectator bracket: names only, the join code is hidden from non-members


def guest():
    return {"X-Guest-Id": "t117" + uuid.uuid4().hex[:12]}


@pytest.fixture(scope="module")
def world():
    spec = requests.get(f"{B}/api/openapi.json").json()
    a, s = guest(), requests.Session()
    picks = [{"subject": "Physics"}]
    made = {
        "rf_sid": s.post(f"{B}/api/rf/sessions", headers=a, json={"exam": "JEE", "picks": picks, "count": 30, "request_id": uuid.uuid4().hex}).json().get("id"),
        "rf_did": s.post(f"{B}/api/rf/duels", headers=a, json={"exam": "JEE", "picks": picks, "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json().get("id"),
        "rf_gid": s.post(f"{B}/api/rf/gangs", headers=a, json={"name": "T117 " + uuid.uuid4().hex[:5], "emblem": "lion", "kind": "gang", "pids": []}).json().get("id"),
        "m_sid": s.post(f"{B}/api/match/v1/sessions", headers=a, json={"chapter_id": CH, "level": 1, "rules_version": "2.0.0"}).json().get("session_id"),
        "m_room": s.post(f"{B}/api/match/v1/rooms", headers=a, json={"chapter_ids": [CH], "level": 1}).json().get("room_id"),
        "m_cup": s.post(f"{B}/api/match/v1/cups", headers=a, json={"chapter_ids": [CH], "level": 1, "kind": "private", "size": 4}).json().get("cup_id"),
    }
    assert all(made.values()), made
    return spec, a, made


def _example(sc, schemas):
    if "$ref" in sc:
        sc = schemas[sc["$ref"].split("/")[-1]]
    if "anyOf" in sc:
        sc = [x for x in sc["anyOf"] if x.get("type") != "null"][0]
    if "enum" in sc:
        return sc["enum"][0]
    if "const" in sc:
        return sc["const"]
    t = sc.get("type")
    if t == "object" or "properties" in sc:
        return {k: _example(v, schemas) for k, v in sc.get("properties", {}).items() if k in sc.get("required", [])}
    if t == "array":
        return [_example(sc["items"], schemas)] if sc.get("minItems") else []
    if t in ("integer", "number"):
        return max(sc.get("minimum", 1), 1)
    if t == "boolean":
        return False
    return "x" * max(1, sc.get("minLength", 1))


def test_every_path_id_route_is_classified(world):
    spec, _, _ = world
    loose = [p for p in spec["paths"] if "{" in p and not p.endswith("/ws") and not any(n in PRIVATE for n in re.findall(r"\{(\w+)\}", p))
             and not any(p.startswith(x) for x in PUBLIC) and p not in OTHER_GUARDED]
    assert loose == [], f"classify these routes in test_phase117_idor.py: {loose}"


def test_player_b_cannot_touch_player_a(world):
    spec, a, made = world
    b, s, bad, n = guest(), requests.Session(), [], 0
    for path, ops in spec["paths"].items():
        names = re.findall(r"\{(\w+)\}", path)
        if path.endswith("/ws") or not any(x in PRIVATE for x in names):
            continue
        url = path
        for x in names:
            url = url.replace("{" + x + "}", made[PRIVATE[x]] if x in PRIVATE else "p" + uuid.uuid4().hex[:8])
        for m, op in ops.items():
            c = op.get("requestBody", {}).get("content", {}).get("application/json")
            r = s.request(m.upper(), B + url, headers=b, json=_example(c["schema"], spec["components"]["schemas"]) if c and m != "get" else None)
            n += 1
            if a["X-Guest-Id"] in r.text or (r.status_code < 300 and (m, path) not in VIEW_OK) or r.status_code == 422 or r.status_code >= 500:
                bad.append((m.upper(), path, r.status_code, r.text[:120]))
    assert n >= 30 and bad == [], bad
