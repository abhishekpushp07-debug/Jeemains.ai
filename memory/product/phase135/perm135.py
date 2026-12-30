"""Phase 135 (Q-13505, JRN-13512): personal routes stay private, no-store and never serve one student's data to another.
    python3 perm135.py <port>   -> runs/perm_<port>.json"""
import json
import sys
import urllib.error
import urllib.request

PORT = sys.argv[1]


def call(path, tok=None, method="GET", body=None, etag=None):
    h = {"content-type": "application/json", **({"Authorization": f"Bearer {tok}"} if tok else {}), **({"If-None-Match": etag} if etag else {})}
    r = urllib.request.Request(f"http://127.0.0.1:{PORT}/api{path}", data=json.dumps(body).encode() if body else None, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=30) as res:
            return res.status, res.read(), dict(res.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), dict(e.headers)


tok = {k: json.loads(call("/account/signin", method="POST", body={"phone": p, "pin": n})[1])["token"] for k, p, n in [("A", "6000000391", "3519"), ("B", "6000000352", "4628")]}
EPS = ["/me", "/me/witcards", "/witcards/streak/me", "/colleges/dream/me", "/stories/seen/me", "/rf/history?exam=JEE", "/rf/duels?exam=JEE", "/rf/profile", "/rf/players/me", "/match/v1/history"]
rows, bad = [], 0
for ep in EPS:
    sa, ba, ha = call(ep, tok["A"])
    sb, bb, hb = call(ep, tok["B"])
    cc = [ha.get("Cache-Control", ha.get("cache-control", "")), hb.get("Cache-Control", hb.get("cache-control", ""))]
    private = all("private" in c and "no-store" in c for c in cc)
    et = ha.get("ETag") or ha.get("etag")
    cross = call(ep, tok["B"], etag=et) if et else (sb, bb, hb)  # B sending A's validator must get B's own body, never a 304
    leak = cross[0] == 304 or (ba != bb and cross[1] == ba)
    bad += (not private) + leak
    rows.append({"endpoint": ep, "status": [sa, sb], "cache_control": cc, "private_no_store": private, "same_body_A_B": ba == bb, "etag": bool(et), "cross_leak": leak})
    print(f"{ep:26} {sa}/{sb} private,no-store={private} sameAB={ba == bb} etag={bool(et)} leak={leak} cc={cc[0]}")
json.dump({"problems": bad, "rows": rows}, open(f"/app/memory/product/phase135/runs/perm_{PORT}.json", "w"), indent=1)
print("problems:", bad)
