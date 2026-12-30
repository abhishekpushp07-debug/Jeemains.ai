"""Phase 135 (Q-13504, REQ-13518, JRN-13516): before/after response diff on the fields screens use, same inputs, A vs B backend.
    python3 diff135.py <port A> <port B>   -> runs/diff.json; prints the differing endpoints (none = 0 differences)
Personal calls as perf135 student A (JEE) / B (NEET); a sprint replay (same cards, same order by design) checks the RF start path;
unknown ids check the error status + message (JRN-13516). Volatile fields (clocks, fresh ids, request ids) are dropped."""
import json
import sys
import urllib.error
import urllib.request

PA, PB = sys.argv[1], sys.argv[2]
VOLATILE = {"id", "created_at", "now", "ts", "server_ts", "seen_ts", "at", "request_id", "updated_at", "expires_at", "started_at", "ends_at", "clock", "generated_at"}


def call(port, method, path, tok=None, body=None):
    h = {"content-type": "application/json", **({"Authorization": f"Bearer {tok}"} if tok else {"X-Guest-Id": "perf135diffguest01"})}
    r = urllib.request.Request(f"http://127.0.0.1:{port}/api{path}", data=json.dumps(body).encode() if body else None, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=30) as res:
            return res.status, json.loads(res.read() or b"null"), res.headers.get("cache-control")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"null"), e.headers.get("cache-control")


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if k not in VOLATILE}
    if isinstance(x, list):
        return [strip(v) for v in x]
    return x


tok = {e: call(PA, "POST", "/account/signin", body={"phone": p, "pin": n})[1]["token"] for e, p, n in [("JEE", "6000000391", "3519"), ("NEET", "6000000352", "4628")]}
hist = call(PA, "GET", "/rf/history?exam=JEE", tok["JEE"])[1]["items"]
CASES = [("GET", "/app/bootstrap", None, None), ("GET", "/me", "JEE", None), ("GET", "/rf/history?exam=JEE", "JEE", None),
         ("GET", "/rf/duels?exam=JEE", "JEE", None), ("GET", "/witcards/chapter/jee-phy-11-laws-of-motion", None, None),
         ("GET", "/rank/neet/chances?state=MH&course=MBBS&category=Open", "NEET", None), ("GET", "/colleges/iit-bombay", None, None),
         ("GET", "/rf/catalog?exam=JEE", None, None), ("GET", f"/rf/sessions/{hist[0]['id']}", "JEE", None),
         ("POST", "/rf/sessions", "JEE", {"exam": "JEE", "replay_of": hist[1]["id"], "count": 30}),
         ("GET", "/witcards/chapter/no-such-chapter", None, None), ("GET", "/colleges/no-such-college", None, None),
         ("POST", "/rf/sessions", "JEE", {"exam": "JEE", "picks": [{"subject": "Physics", "chapter": "jee-phy-99-nothing"}], "count": 30})]
out, bad = [], 0
for i, (m, path, who, body) in enumerate(CASES):
    t = tok.get(who) if who else None
    res = []
    for port in (PA, PB):
        b = dict(body, request_id=f"perf135-diff-{i}-{port}") if body else None
        res.append(call(port, m, path, t, b))
    same = res[0][0] == res[1][0] and strip(res[0][1]) == strip(res[1][1])
    bad += not same
    out.append({"call": f"{m} {path}", "status": [res[0][0], res[1][0]], "cache_control": [res[0][2], res[1][2]], "same": same})
    print(("same " if same else "DIFF ") + f"{res[0][0]}/{res[1][0]} {m} {path} cache={res[0][2]}")
json.dump({"differences": bad, "calls": out}, open("/app/memory/product/phase135/runs/diff.json", "w"), indent=1)
print("differences:", bad)
