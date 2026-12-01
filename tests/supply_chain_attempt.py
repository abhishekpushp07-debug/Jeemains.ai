"""Supply chain check, one real paper through every link, on a TEST account only (owner's plan /app/plan/plan.md, 1 Dec
2026). The same doors the phone uses, through the app's own server (/api/jl proxy): paper page → preflight → start →
begin → questions → answers (MCQ, a minus and a 0 numerical) → leave and come back (same attempt) → submit → result,
and the score worked out again from the website's own answer key with +4 / −1 / 0.
  start <set_id>   — start (or come back to) the paper; prints what arrived (counts per subject and type, pictures, time)
  answer           — answers a few questions on the kept attempt and reads them back
  back <set_id>    — leaves and comes back: start again must give the same attempt, with the answers
  submit           — hands in and checks the result
State in /tmp/sc_attempt_<phone>.json (0600)."""
import json, os, sys, time, uuid
from collections import Counter
import httpx

B = os.environ.get("BACKEND", "http://localhost:8001") + "/api"
PHONE, PIN = os.environ.get("SC_PHONE", "9000004281"), os.environ.get("SC_PIN", "4281")
assert PHONE in ("9000004281", "9000004282"), "TEST accounts only"
STATE = f"/tmp/sc_attempt_{PHONE}.json"
S = json.load(open(STATE)) if os.path.exists(STATE) else {"sid": "sc-att-" + uuid.uuid4().hex}


def save():
    with open(STATE, "w") as f:
        json.dump(S, f)
    os.chmod(STATE, 0o600)


H = {"X-JL-Sid": S["sid"], "Content-Type": "application/json"}
c = httpx.Client(timeout=60)


def jl(method, path, body=None, again=True):
    r = c.request(method, f"{B}/jl/{path.lstrip('/')}", headers=H, json=body)
    if r.status_code == 401 and again:
        c.request("POST", f"{B}/jl/auth/phone", headers=H, json={"phone": PHONE, "pin": PIN})
        return jl(method, path, body, False)
    try:
        j = r.json()
    except ValueError:
        j = {"raw": r.text[:300]}
    return r.status_code, (j.get("data") if isinstance(j, dict) and "data" in j else j), (j.get("error") if isinstance(j, dict) else None)


def login():
    st, me, _ = jl("GET", "auth/me")
    if st != 200:
        jl("POST", "auth/phone", {"phone": PHONE, "pin": PIN})
        st, me, _ = jl("GET", "auth/me")
    assert "TEST" in str((me or {}).get("display_name")), "not a TEST account"
    print("signed in:", (me or {}).get("display_name"), PHONE[-4:])
    save()


def describe(a):
    qs = a.get("questions") or []
    by = Counter((q.get("subject"), q.get("type")) for q in qs)
    pics = sum(1 for q in qs if any(p.get("type") == "image" or p.get("asset_id") or p.get("url") for p in (q.get("pieces") or q.get("prompt_pieces") or []) if isinstance(p, dict)))
    print(f"attempt {a.get('id')} status={a.get('status')} questions={len(qs)} by subject/type={dict(by)}")
    print(f"  order of subjects: {[k for k, _ in __import__('itertools').groupby(q.get('subject') for q in qs)]}")
    if a.get("deadline") and a.get("started_at"):
        print(f"  time: {round((a['deadline'] - a['started_at']) / 60, 1)} min (deadline − started_at)")
    print(f"  questions with a picture piece: {pics}; question keys: {sorted(qs[0].keys()) if qs else []}")
    return qs


def start(set_id):
    login()
    st, s, e = jl("GET", f"my/sets/{set_id}")
    print("paper page:", st, s.get("title") if s else e, s.get("count") if s else "", s.get("types") if s else "")
    st, p, e = jl("POST", f"sets/{set_id}/preflight", {"preview": False, "test_response": "25"})
    print("preflight:", st, e or "ok")
    st, a, e = jl("POST", f"sets/{set_id}/start", {"start_key": str(uuid.uuid4()), "device_checked": True, "preview": False, "get_ready": True})
    print("start:", st, e or (a or {}).get("id"))
    if not a or not a.get("id"):
        return
    S.update(set=set_id, attempt=a["id"])
    save()
    st, b, e = jl("POST", f"attempts/{a['id']}/begin", {})
    print("begin:", st, e or "ok")
    st, a, e = jl("GET", f"attempts/{a['id']}")
    describe(a)


def pick(qs):
    """Two MCQs and three numericals of the paper (first ones of each kind), for the answers below."""
    mcq = [q for q in qs if q.get("type") != "integer"]
    num = [q for q in qs if q.get("type") == "integer"]
    return mcq[:2], num[:3]


ANSWERS_NUM = ["-3", "0", "−2"]  # a minus, a zero, and the Unicode minus the website says it accepts


def answer():
    login()
    aid = S["attempt"]
    st, a, e = jl("GET", f"attempts/{aid}")
    mcq, num = pick(a.get("questions") or [])
    sent = {}
    for q, v in [(mcq[0], "A"), (mcq[1], "B")] + list(zip(num, ANSWERS_NUM)):
        rev = ((a.get("answers") or {}).get(q["id"]) or {}).get("revision", 0) + 1
        st, r, e = jl("PUT", f"attempts/{aid}/answers/{q['id']}", {"value": v, "marked": q is mcq[1], "revision": rev, "request_id": str(uuid.uuid4())})
        sent[q["id"]] = v
        print(f"  saved {q.get('subject')} {q.get('type')} {v!r}: {st} {e or (r or {}).get('accepted', {}).get('value')!r}")
    S["sent"] = sent
    save()
    st, a, e = jl("GET", f"attempts/{aid}")
    got = {k: (a.get("answers") or {}).get(k, {}).get("value") for k in sent}
    print("read back from the website:", got, "SAME" if got == sent else "DIFFERENT")


def back(set_id):
    login()
    st, a, e = jl("POST", f"sets/{set_id}/start", {"start_key": str(uuid.uuid4()), "device_checked": True, "preview": False, "get_ready": True})
    same = (a or {}).get("id") == S.get("attempt")
    print("start again:", st, e or (a or {}).get("id"), "SAME attempt" if same else "A DIFFERENT attempt")
    st, a, e = jl("GET", f"attempts/{S['attempt']}")
    got = {k: (a.get("answers") or {}).get(k, {}).get("value") for k in S.get("sent", {})}
    print("answers after coming back:", "SAME" if got == S.get("sent") else f"DIFFERENT {got}")
    st, s, e = jl("GET", f"my/sets/{set_id}")
    print("paper page now says:", {k: (s or {}).get(k) for k in ("attempt", "active_attempt", "my_attempt", "resume")})


def norm(v):
    v = str(v or "").strip().replace("−", "-").lstrip("+")
    neg = v.startswith("-")
    v = v.lstrip("-").lstrip("0") or "0"
    return ("-" if neg and v != "0" else "") + v


def submit():
    login()
    aid = S["attempt"]
    st, r, e = jl("POST", f"attempts/{aid}/submit", {})
    print("submit:", st, e or (r or {}).get("status"))
    time.sleep(4)
    result()


def result():
    login()
    aid = S["attempt"]
    st, res, e = jl("GET", f"attempts/{aid}/results?score_version=original")
    if st != 200:
        print("result:", st, e)
        return
    summ = res.get("summary") or {}
    print("result summary:", {k: summ.get(k) for k in ("score", "maximum", "correct", "wrong", "skipped", "attempted")})
    qs = res.get("questions") or []
    print("  result question keys:", sorted(qs[0].keys()) if qs else [])
    mine = 0
    for q in qs:
        given = q.get("response", q.get("answer", q.get("value")))
        if isinstance(given, dict):
            given = given.get("value")
        # The website's results name the key `accepted_answers` (list) / `answer` (iter183: the old lookup gave None, and norm(None) == "0").
        keys = q.get("accepted_answers") or [q.get("answer")]
        keys = [k for k in keys if k not in (None, "")]
        if given in (None, "") or not keys:
            continue
        ok = any(norm(given) == norm(k) for k in keys) if q.get("type") == "integer" else any(str(given).strip().upper() == str(k).strip().upper() for k in keys)
        mine += 4 if ok else -1
    print(f"  score worked out again from the website's key (+4/−1/0): {mine} · website says {summ.get('score')} → {'SAME' if mine == summ.get('score') else 'DIFFERENT'}")
    S["result"] = {"score": summ.get("score"), "max": summ.get("maximum")}
    save()


if __name__ == "__main__":
    cmd = sys.argv[1]
    {"start": lambda: start(sys.argv[2]), "answer": answer, "back": lambda: back(sys.argv[2]), "submit": submit, "result": result}[cmd]()
