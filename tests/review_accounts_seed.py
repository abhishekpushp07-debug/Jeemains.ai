"""Store review logins: make the three accounts and fill them, through the app's own server, like a student would.
Writes ONLY to these three TEST review accounts (owner's rule: website writes only through TEST / review accounts).

  RV_A=phone:pin RV_B=phone:pin RV_C=phone:pin python3 /app/tests/review_accounts_seed.py <step> [A|B|C ...]
    make    sign up through /api/jl/auth/phone/signup (or sign in when it already exists) and set the TEST name
    tests   A: 3 short chapter tests (one per subject), B/C: 1; each started, a few answered (some wrong), handed in
    rapid   A: 3 Rapid Fire solo rounds + a dream college (Rapid Fire lives on the app's server: run once against the
            published server too, SERVER=https://jeelive-mobile.emergent.host, after the owner publishes)
    look    read only: who it is, finished tests, Misfire count, Rapid Fire history and dream college
Phones and PINs come from the environment (they are in /app/memory/test_credentials.md), never from this file.
State (session handles, account ids, what was made) is kept in /tmp/review_accounts_<server>.json (0600): a step
already done is not done again."""
import json
import os
import random
import re
import sys
import time
import uuid

import httpx

SERVER = os.environ.get("SERVER", "http://localhost:8001").rstrip("/")
B = SERVER + "/api"
NAMES = {"A": "TEST Review Demo", "B": "TEST Apple Delete", "C": "TEST Google Delete"}
TESTS = {"A": 3, "B": 1, "C": 1}
STATE = f"/tmp/review_accounts_{re.sub(r'[^a-z0-9]+', '_', SERVER.lower())}.json"
DREAM = {"id": "jee-373", "exam": "jee", "college": "IIIT Allahabad", "branch": "Information Technology", "need": 208, "range": [197, 220],
         "note": "R5 closing 6,101 CRL"}
c = httpx.Client(timeout=60)


def load():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def save(s):
    with open(STATE, "w") as f:
        json.dump(s, f)
    os.chmod(STATE, 0o600)


S = load()


def login(who):
    phone, pin = os.environ["RV_" + who].split(":")
    return phone, pin


def me(who):
    acc = S.setdefault(who, {})
    acc.setdefault("sid", "rv-" + who.lower() + "-" + uuid.uuid4().hex)
    save(S)
    return acc


def jl(who, method, path, body=None, again=True):
    acc = me(who)
    r = c.request(method, f"{B}/jl/{path.lstrip('/')}", headers={"X-JL-Sid": acc["sid"], "Content-Type": "application/json"}, json=body)
    if r.status_code == 401 and again and not path.startswith("auth/"):  # the short access cookie ran out: sign in again once
        phone, pin = login(who)
        jl(who, "POST", "auth/phone", {"phone": phone, "pin": pin}, False)
        return jl(who, method, path, body, False)
    try:
        j = r.json()
    except ValueError:
        j = {"raw": r.text[:200]}
    return r.status_code, (j.get("data") if isinstance(j, dict) and isinstance(j.get("meta"), dict) else j), j


def say(who, what, st, j, n=220):
    print(f"[{who}] {what}: {st} {json.dumps(j, ensure_ascii=False)[:n]}")


def make(who):
    phone, pin = login(who)
    st, user, raw = jl(who, "POST", "auth/phone", {"phone": phone, "pin": pin})
    if st >= 400:
        st, user, raw = jl(who, "POST", "auth/phone/signup", {"phone": phone, "pin": pin, "confirm_pin": pin})
        say(who, "sign up", st, (raw.get("error") or {}).get("message") if st >= 400 else "made")
        if st >= 400:
            return
    else:
        print(f"[{who}] signed in (already there)")
    acc = me(who)
    acc["uid"] = user["id"]
    save(S)
    if user.get("display_name") != NAMES[who]:
        st, _, raw = jl(who, "PUT", "profile/display-name", {"name": NAMES[who]})
        say(who, "name", st, (raw.get("error") or {}).get("message") if st >= 400 else NAMES[who])
    st, user, _ = jl(who, "GET", "auth/me")
    print(f"[{who}] account {user.get('id')} name {user.get('display_name')!r} exam {user.get('exam')!r}")


def short_tests(who):
    """The shortest live chapter-wise tests, one per subject."""
    picked = []
    for subject in ("Physics", "Chemistry", "Mathematics"):
        st, page, _ = jl(who, "GET", f"exam-navigation/jee-main/catalogue?kind=chapters&subject={subject}&q=&page=1&per_page=100")
        rows = [s for s in (page or {}).get("items", []) if s.get("status") == "published" and s.get("live_enabled") is not False and (s.get("count") or 0) >= 5]
        rows.sort(key=lambda s: (s.get("count") or 999, s.get("title")))
        if rows:
            picked.append(rows[0])
    return picked


def tests(who):
    acc = me(who)
    done = acc.setdefault("tests", [])
    want = TESTS[who] - len(done)
    if want <= 0:
        print(f"[{who}] tests already made: {done}")
        return
    sets = [s for s in short_tests(who) if s["id"] not in [d["set"] for d in done]]
    for s in sets[:want]:
        print(f"[{who}] test {s['title']} ({s['count']} Q)")
        jl(who, "POST", f"sets/{s['id']}/preflight", {"preview": False, "test_response": "25"})
        st, a, raw = jl(who, "POST", f"sets/{s['id']}/start", {"start_key": str(uuid.uuid4()), "device_checked": True, "preview": False, "get_ready": True})
        aid = (a or {}).get("id")
        if not aid:
            say(who, "start", st, raw)
            continue
        jl(who, "POST", f"attempts/{aid}/begin", {})
        st, att, _ = jl(who, "GET", f"attempts/{aid}")
        qs = (att or {}).get("questions") or []
        for i, q in enumerate(qs[: max(3, len(qs) // 2)]):  # about half answered with a guess (some wrong: Misfire), the rest left
            value = "ABCD"[i % 4] if q.get("type") != "integer" else str(3 + i)
            jl(who, "PUT", f"attempts/{aid}/answers/{q['id']}", {"value": value, "marked": False, "revision": 1, "request_id": str(uuid.uuid4())})
            time.sleep(0.3)
        st, _, raw = jl(who, "POST", f"attempts/{aid}/submit", {})
        say(who, "hand in", st, (raw.get("error") or {}).get("message") if st >= 400 else "done")
        done.append({"set": s["id"], "attempt": aid, "title": s["title"]})
        save(S)


def rapid_token(who):
    acc = me(who)
    r = c.post(f"{B}/rf/access", headers={"X-JL-Sid": acc["sid"], "Content-Type": "application/json"}, json={})
    if r.status_code == 401:
        phone, pin = login(who)
        jl(who, "POST", "auth/phone", {"phone": phone, "pin": pin}, False)
        r = c.post(f"{B}/rf/access", headers={"X-JL-Sid": acc["sid"], "Content-Type": "application/json"}, json={})
    r.raise_for_status()
    return {"Authorization": "Bearer " + r.json()["token"], "Content-Type": "application/json"}


def rapid(who):
    acc = me(who)
    key = "rapid@" + SERVER
    rounds = acc.setdefault(key, [])
    h = rapid_token(who)
    for subject in ("Physics", "Chemistry", "Mathematics")[len(rounds):]:
        r = c.post(f"{B}/rf/sessions", headers=h, json={"subject": subject, "count": 30, "request_id": "rv-" + uuid.uuid4().hex, "exam": "JEE"})
        if r.status_code != 200:
            print(f"[{who}] rapid {subject}: {r.status_code} {r.text[:200]}")
            continue
        s = r.json()
        pick = random.Random(subject)
        results = [{"card_id": card["id"], "outcome": "correct", "choice": pick.randrange(4), "ms": pick.randrange(2500, 9000)} for card in s["cards"]]
        done = c.post(f"{B}/rf/sessions/{s['id']}/complete", headers=h, json={"results": results})
        summary = (done.json() or {}).get("summary") if done.status_code == 200 else done.text[:200]
        print(f"[{who}] rapid {subject}: {done.status_code} {summary}")
        if done.status_code == 200:
            rounds.append(s["id"])
            save(S)
    dream = c.get(f"{B}/rf/dream", headers=h).json()
    if not any(d.get("id") == DREAM["id"] for d in dream.get("dreams", [])):
        r = c.put(f"{B}/rf/dream/dreams", headers=h, json={"dreams": [*dream.get("dreams", []), {**DREAM, "at": int(time.time() * 1000)}], "base": [d["id"] for d in dream.get("dreams", [])]})
        print(f"[{who}] dream college: {r.status_code} {[d['college'] for d in r.json().get('dreams', [])] if r.status_code == 200 else r.text[:200]}")
    else:
        print(f"[{who}] dream college already set")


def look(who):
    st, user, _ = jl(who, "GET", "auth/me")
    print(f"[{who}] {st} account {(user or {}).get('id')} name {(user or {}).get('display_name')!r} exam {(user or {}).get('exam')!r}")
    st, page, _ = jl(who, "GET", "my/tests?tab=completed&page=1")
    print(f"[{who}] finished tests: {st} {[(t.get('title'), (t.get('summary') or {}).get('score')) for t in (page or {}).get('items', [])][:5]}")
    st, mf, _ = jl(who, "GET", "my/misfire/summary")
    print(f"[{who}] misfire: {st} {json.dumps(mf)[:160]}")
    h = rapid_token(who)
    hist = c.get(f"{B}/rf/history", headers=h).json()
    items = hist.get("items", hist) if isinstance(hist, dict) else hist
    print(f"[{who}] rapid fire rounds: {len(items) if isinstance(items, list) else items}")
    print(f"[{who}] dream: {[d['college'] for d in c.get(f'{B}/rf/dream', headers=h).json().get('dreams', [])]}")


if __name__ == "__main__":
    step, who = sys.argv[1], sys.argv[2:] or ["A", "B", "C"]
    for w in who:
        {"make": make, "tests": tests, "rapid": rapid, "look": look}[step](w)
