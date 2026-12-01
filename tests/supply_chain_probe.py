"""Supply chain check, website → app server → phone (owner's plan /app/plan/plan.md, 1 Dec 2026). Reads only, through the
app's own server exactly as the phone does (/api/jl proxy, /api/score200, /api/matched), on a TEST account only
(…4282 by default). Prints what each part receives so it can be compared with what the website promises.
  look            — every part's list (AITS, Aage ke AITS, Matched, Misfire, Bloodline, Wing Fire)
  set <set_id>    — one paper's page as the phone gets it
  sets <track>    — every Score 200 mock paper of a track: count, duration, marking (paper page only)
State (sid) is kept in /tmp/sc_probe_<phone>.json (0600)."""
import json, os, sys, uuid
import httpx

B = os.environ.get("BACKEND", "http://localhost:8001") + "/api"
PHONE, PIN = os.environ.get("SC_PHONE", "9000004282"), os.environ.get("SC_PIN", "4282")
assert PHONE in ("9000004281", "9000004282"), "TEST accounts only"
STATE = f"/tmp/sc_probe_{PHONE}.json"


def state():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    s = {"sid": "sc-probe-" + uuid.uuid4().hex}
    with open(STATE, "w") as f:
        json.dump(s, f)
    os.chmod(STATE, 0o600)
    return s


S = state()
H = {"X-JL-Sid": S["sid"], "Content-Type": "application/json"}
c = httpx.Client(timeout=60)


def call(method, url, body=None, again=True):
    r = c.request(method, url, headers=H, json=body)
    if r.status_code == 401 and again:
        c.request("POST", f"{B}/jl/auth/phone", headers=H, json={"phone": PHONE, "pin": PIN})
        return call(method, url, body, False)
    try:
        j = r.json()
    except ValueError:
        j = {"raw": r.text[:300]}
    return r.status_code, j


jl = lambda p, m="GET", b=None: call(m, f"{B}/jl/{p.lstrip('/')}", b)
app = lambda p: call("GET", f"{B}/{p.lstrip('/')}")
data = lambda j: j.get("data", j) if isinstance(j, dict) else j


def show(tag, st, j, n=700):
    print(f"--- {tag}: {st}", json.dumps(j, ensure_ascii=False)[:n])


def login():
    st, me = jl("auth/me")
    if st != 200:
        st, j = jl("auth/phone", "POST", {"phone": PHONE, "pin": PIN})
        st, me = jl("auth/me")
    d = data(me) or {}
    print("signed in:", st, d.get("display_name"), "test account" if "TEST" in str(d.get("display_name")) else "?")


def look():
    login()
    st, s = jl("series/all-india-jee")
    d = data(s) or {}
    days = d.get("days") or []
    print(f"AITS: {st} days={len(days)} first={days[0].get('date') if days else None} last={days[-1].get('date') if days else None} keys={sorted(d.keys())[:25]}")
    if days:
        print("  day keys:", sorted(days[0].keys()))
        print("  ready/paper per day:", sum(1 for x in days if x.get("set_id") or x.get("paper_id")), "with a paper id")
    show("AITS history", *jl("series/all-india-jee/history?page=1"), 300)
    show("AITS streak", *jl("series/all-india-jee/streak"), 300)
    show("Aage ke AITS", *jl("test-pass/aits"), 200)
    st, m = app("matched")
    print(f"Matched: {st} total={m.get('total')} shifts={len(m.get('shifts') or [])} mocks={len(m.get('mocks') or [])}")
    for sh in (m.get("shifts") or [])[:3]:
        print("  shift", {k: sh.get(k) for k in ("id", "title", "paper_id", "questions", "minutes")})
    show("Misfire summary", *jl("my/misfire/summary"), 400)
    st, mf = jl("my/misfire?status=open&page=1")
    print("Misfire open:", st, "total", (data(mf) or {}).get("total"), "items", len((data(mf) or {}).get("items") or []))
    show("Misfire mocks", *jl("my/misfire/mocks?page=1"), 300)
    for t in ("bloodline", "wingfire"):
        st, raw = jl(f"score200/{t}")
        r = data(raw) or {}
        st2, a = app(f"score200/{t}")
        mocks = [x for p in (a.get("phases") or []) for x in (p.get("mocks") or [])] if isinstance(a, dict) else []
        print(f"{t}: website {st} keys={sorted(r.keys())[:20] if isinstance(r, dict) else r} · app {st2} phases={len(a.get('phases') or []) if isinstance(a, dict) else '-'} mocks={len(mocks)} with paper={sum(1 for x in mocks if x.get('paper_id'))} weightage_on={a.get('weightage_on') if isinstance(a, dict) else '-'}")
        if mocks:
            print("  first mock:", json.dumps(mocks[0], ensure_ascii=False)[:300])


def one_set(sid):
    login()
    st, j = jl(f"my/sets/{sid}")
    d = data(j) or {}
    print(f"set {sid}: {st} title={d.get('title')!r} count={d.get('count') or d.get('question_count')} minutes={d.get('duration_minutes') or d.get('minutes')} test_kind={d.get('test_kind')}")
    print("  keys:", sorted(d.keys()))
    return d


def sets(track):
    login()
    st, a = app(f"score200/{track}")
    for p in a.get("phases") or []:
        for m in p.get("mocks") or []:
            if not m.get("paper_id"):
                print(f"  {track} mock {m.get('n') or m.get('mock')}: no paper", m.get("state"))
                continue
            st, j = jl(f"my/sets/{m['paper_id']}")
            d = data(j) or {}
            print(f"  {track} mock {m.get('n') or m.get('mock')}: {st} count={d.get('count')} min={d.get('duration_minutes')} kind={d.get('test_kind')} subj={d.get('subjects') or d.get('subject_counts')}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "look"
    {"look": look, "set": lambda: one_set(sys.argv[2]), "sets": lambda: sets(sys.argv[2])}[cmd]()
