import json, httpx

def test_openapi_and_pilot():
    spec = httpx.get("http://localhost:8001/api/openapi.json").json()
    v1 = {p: o for p, o in spec["paths"].items() if p.startswith("/api/match/v1/") and "/pilot/" not in p}
    assert len(v1) == 7, list(v1)
    for p, ops in v1.items():
        for op in ops.values():
            assert op["tags"] == ["match-v1"] and "example" in json.dumps(op), p
    assert httpx.get("http://localhost:8001/api/match/v1/pilot/sets", params={"chapter": "jee-phy-11-laws-of-motion"}).status_code == 200
