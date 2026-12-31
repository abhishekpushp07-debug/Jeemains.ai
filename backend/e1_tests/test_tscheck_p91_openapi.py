import json, httpx

def test_openapi_and_pilot():
    spec = httpx.get("http://localhost:8001/api/openapi.json").json()
    # the 7 P91 content/session routes; later phases added more /match/v1 routes (duels, boards, cups, learning), checked by their own tests
    core = ["/api/match/v1/catalog", "/api/match/v1/sets", "/api/match/v1/packs/{chapter}", "/api/match/v1/schema", "/api/match/v1/rules",
            "/api/match/v1/sessions", "/api/match/v1/sessions/{session_id}/finish"]
    v1 = {p: spec["paths"][p] for p in core if p in spec["paths"]}
    assert len(v1) == 7, sorted(set(core) - set(v1))
    for p, ops in v1.items():
        for op in ops.values():
            assert op["tags"] == ["match-v1"] and "example" in json.dumps(op), p
    assert httpx.get("http://localhost:8001/api/match/v1/pilot/sets", params={"chapter": "jee-phy-11-laws-of-motion"}).status_code == 200
