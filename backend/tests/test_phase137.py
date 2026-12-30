# Phase 137: the app's crash reports - masked, no user id, rate-limited, owner-only list.
import asyncio

import httpx

from features import telemetry as T


def _client():
    from server import app
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t")


def test_mask_removes_phone_pin_token_email():
    t = T.mask('signin failed for 9876543210 pin=1234 Bearer abcdefghijklmnop12345 token: "zzzzyyyyxxxx1111" me@x.com +91 9123456789')
    for bad in ("9876543210", "1234", "abcdefghijklmnop12345", "zzzzyyyyxxxx1111", "me@x.com", "9123456789"):
        assert bad not in t, (bad, t)
    assert "[phone]" in t and "[pin]" in t and "[token]" in t


def test_report_is_masked_and_keeps_no_user_id(monkeypatch):
    got = []

    async def fake(name, doc):
        got.append(doc)
    monkeypatch.setattr(T, "_write", fake)
    T._hits.clear()
    T._per_session.clear()

    async def go():
        async with _client() as c:
            return await c.post("/api/telemetry/client-error", headers={"X-Guest-Id": "g:someone", "X-Forwarded-For": "10.1.2.3"},
                                json={"message": "TypeError at /account 9876543210 pin=4321", "stack": "at x (Bearer abcdefghijklmnopqrstu)",
                                      "kind": "error", "fatal": True, "session": "s1", "route": "/match/play"})
    r = asyncio.run(go())
    asyncio.run(asyncio.sleep(0))
    assert r.json()["ok"] is True
    for _ in range(20):
        if got:
            break
        asyncio.run(asyncio.sleep(0.01))
    d = got[0]
    assert "uid" not in d and "9876543210" not in d["message"] and "4321" not in d["message"] and "abcdefghijklmnopqrstu" not in d["stack"]
    assert d["fatal"] is True and d["route"] == "/match/play"


def test_rate_limits_per_device_session_and_ip(monkeypatch):
    async def fake(name, doc):
        return None
    monkeypatch.setattr(T, "_write", fake)
    T._hits.clear()
    T._per_session.clear()

    async def go():
        out = []
        async with _client() as c:
            for i in range(12):
                out.append((await c.post("/api/telemetry/client-error", headers={"X-Forwarded-For": "10.9.9.9"}, json={"message": f"e{i}", "session": "same"})).json()["ok"])
            ip = [(await c.post("/api/telemetry/client-error", headers={"X-Forwarded-For": "10.8.8.8"}, json={"message": "x", "session": f"s{i}"})).json()["ok"] for i in range(62)]
        return out, ip
    per_session, per_ip = asyncio.run(go())
    assert per_session.count(True) == 10 and per_ip.count(True) == 60


def test_owner_crash_list_is_owner_only(monkeypatch):
    monkeypatch.setenv("OWNER_ADMIN_TOKEN", "owner-secret-for-test")

    async def go():
        async with _client() as c:
            a = await c.get("/api/perf/v1/owner/client-errors")
            b = await c.get("/api/perf/v1/owner/client-errors", headers={"X-Owner-Token": "wrong"})
            ok = await c.get("/api/perf/v1/owner/client-errors", headers={"X-Owner-Token": "owner-secret-for-test"})
            return a.status_code, b.status_code, ok.status_code, ok.json()
    a, b, ok, body = asyncio.run(go())
    assert (a, b, ok) == (404, 404, 200) and "crashes" in body and "total" in body


def test_no_worklet_calls_a_plain_function_and_level_changes_never_throw():
    """REQ-13711/JRN-13710: the Fold7 crash was a worklet (LevelSlider onFinalize) calling a plain JS function on the UI runtime.
    The static worklet check fails on any such call; the headless level test changes the level 20x on empty/short/real chapters."""
    import subprocess
    fe = "/app/frontend"
    w = subprocess.run(["node", "scripts/check-worklets.js"], cwd=fe, capture_output=True, text=True, timeout=120)
    assert w.returncode == 0, w.stderr
    lv = subprocess.run(["node", "scripts/level-test.mjs"], cwd=fe, capture_output=True, text=True, timeout=240)
    assert lv.returncode == 0 and "checks passed" in lv.stdout, lv.stdout[-2000:] + lv.stderr[-2000:]
