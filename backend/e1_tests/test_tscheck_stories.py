import json, subprocess, uuid, httpx

B = "http://localhost:8001/api"


def test_rings_and_svg():
    for ex, n in (("JEE", 6), ("NEET", 8)):
        r = httpx.get(f"{B}/stories/rings", params={"exam": ex}, timeout=20)
        assert r.status_code == 200
        assert len(r.json()["rings"]) == n
    r = httpx.get(f"{B}/stories/ring/jee-physics-11", timeout=20).json()
    f = [s for s in r["slides"] if s.get("svg")][0]
    url = f["svg"]["light"]["url"]
    s = httpx.get(url if url.startswith("http") else "http://localhost:8001" + url, timeout=20)
    assert s.status_code == 200 and "svg" in s.headers["content-type"]
    assert httpx.get(f"{B}/stories/ring/nope-ring-99", timeout=20).status_code == 404


def test_seen_guest_roundtrip_and_validation():
    h = {"X-Guest-Id": f"tscheck-stories-{uuid.uuid4().hex[:10]}"}
    r = httpx.post(f"{B}/stories/seen/me", json={"ring": "jee-physics-11", "ids": ["kinematics-third"]}, headers=h, timeout=20)
    assert r.status_code == 200, r.text
    g = httpx.get(f"{B}/stories/seen/me", headers=h, timeout=20).json()
    assert g["read"]["jee-physics-11"] == ["kinematics-third"]
    bad = httpx.post(f"{B}/stories/seen/me", json={"ring": "jee-physics-11", "ids": []}, headers=h, timeout=20)
    assert bad.status_code == 422


def test_importer_flags_bad_slide_dry_run(tmp_path):
    d = json.load(open("/app/content_kit/stories/samples/jee-physics-11.json"))
    i = next(k for k, s in enumerate(d["slides"]) if s.get("latex"))
    d["slides"][i]["latex"] = "\\frac{F}{m"
    p = tmp_path / "tscheck-bad.json"
    p.write_text(json.dumps(d))
    out = subprocess.run(["python", "-m", "features.stories.importer", str(p), "--dry-run"], cwd="/app/backend",
                         capture_output=True, text=True, timeout=240)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "would import" in out.stdout and '"slides": 9' in out.stdout
    assert f"FLAGGED slide {i + 1}" in out.stdout
