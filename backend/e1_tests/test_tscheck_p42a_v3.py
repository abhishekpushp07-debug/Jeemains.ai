import gzip, json, subprocess, httpx

API = "http://localhost:8001/api"
CLI = ["python", "-m", "features.colleges.importer"]


def cli(*a):
    return subprocess.run(CLI + list(a), cwd="/app/backend", capture_output=True, text=True, timeout=120).stdout


def test_plain_cover_section():
    plain = httpx.get(f"{API}/colleges/iit-bombay", timeout=30)
    assert plain.status_code == 200
    d = plain.json()
    assert "sections" in d or "stories" in d
    cov = httpx.get(f"{API}/colleges/iit-bombay?cover=1", timeout=30)
    assert cov.status_code == 200
    assert len(gzip.compress(cov.content)) <= 8192
    for cid, key in [("iit-bombay", "fees"), ("test-v3", "courses")]:
        r = httpx.get(f"{API}/colleges/{cid}/section/{key}", timeout=30)
        assert r.status_code == 200, (cid, key, r.text[:200])
        assert key in r.text


def contact_live():
    st = httpx.get(f"{API}/colleges/test-v3/section/contact", timeout=30).json()
    return st


def test_versions_rollback_roundtrip():
    out = cli("--versions", "test-v3")
    assert "contact: v1" in out and "v2 (live)" in out
    before = json.dumps(contact_live(), sort_keys=True)
    try:
        cli("--rollback", "test-v3", "--to", "1")
        out1 = cli("--versions", "test-v3")
        assert "contact: v1 (live)" in out1 and "v2" in out1  # every version kept
        assert json.dumps(contact_live(), sort_keys=True) != before
    finally:
        cli("--rollback", "test-v3", "--to", "2")
    out2 = cli("--versions", "test-v3")
    assert "v2 (live)" in out2.split("contact:")[1].splitlines()[0]
