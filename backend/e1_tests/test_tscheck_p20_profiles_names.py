"""JRN-225..227: profile privacy, blocked viewer, name rules."""
import json

from p20_helpers import B, C, account, guest, me


def test_profile_privacy_and_block():
    a, phone_a = account()
    b, phone_b = account()
    pa = me(a)
    assert pa["you"] is True
    for k in ("stats",):
        assert k in pa
    code_a = C.get(f"{B}/rf/friends/code", headers=a).json()
    code_str = json.dumps(code_a)
    pid_a = pa["pid"]
    seen = C.get(f"{B}/rf/players/{pid_a}", headers=b)
    assert seen.status_code == 200
    body = seen.text
    assert phone_a not in body and phone_a[-6:] not in body
    code = code_a.get("code") if isinstance(code_a, dict) else None
    if code:
        assert code not in body, "other's friend code leaked"
    assert seen.json()["friend"] is False
    pid_b = me(b)["pid"]
    assert C.post(f"{B}/rf/blocks", headers=a, json={"pid": pid_b}).status_code == 200
    r = C.get(f"{B}/rf/players/{pid_a}", headers=b)
    assert r.status_code == 404 and r.json()["detail"] == "Player not found."


def test_names():
    h, _ = guest()
    post = lambda n: C.post(f"{B}/rf/profile/name", headers=h, json={"name": n})
    assert post("  Riya   Sharma  ").status_code == 200
    assert me(h)["name"] == "Riya Sharma"
    r = post("   ")
    assert r.status_code in (400, 422) and r.json()["detail"] == "Name required."
    assert post("A" * 30).status_code == 200 and me(h)["name"] == "A" * 24
    r = post("fuck you")
    assert r.status_code in (400, 409, 422) and r.json()["detail"] == "Please pick a different name."
    assert post("Shiitake").status_code == 200 and me(h)["name"] == "Shiitake"
