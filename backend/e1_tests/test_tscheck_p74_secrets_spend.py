"""JRN-7420/7424: key values absent everywhere (counts only) and $0 storage/migration spend."""
import json
import re
import subprocess
import httpx
from p74_common import KEY, live

# iteration_151: the old hard-coded preview host is gone and the packager proxy URL answers with an edge page, so read the
# very same web bundle from the app's own Metro server (port 3000, what the ingress serves at "/")
EXPO = "http://localhost:3000"


def test_secret_counts_zero():
    r = subprocess.run(["python", "e1_tests/p74_secrets_grep.py"], cwd="/app/backend", capture_output=True, text=True, timeout=280)
    d = json.loads([ln for ln in r.stdout.splitlines() if ln.startswith("{")][-1])
    print("SECRET_TOTAL", d["total"])
    assert d["total"] == 0


def test_served_expo_bundle_has_no_key():
    html = httpx.get(EXPO, timeout=60, follow_redirects=True).text
    srcs = re.findall(r'src="([^"]+\.(?:js|bundle)[^"]*)"', html)
    hits = 0
    for s in srcs:
        url = s if s.startswith("http") else EXPO + s
        body = httpx.get(url, timeout=240, follow_redirects=True).text
        hits += body.count(KEY) + body.count(KEY[-32:])
    print("BUNDLES", len(srcs), "hits", hits)
    assert srcs and hits == 0


def test_storage_spend_zero():
    s = live().wc_spend
    pat = re.compile("storage|migrat|supabase|backup|phase74|p74", re.I)
    rows = list(s.find({"$or": [{"tag": pat}, {"bucket": pat}, {"kind": pat}, {"chapter": pat}]}, {"usd": 1}))
    usd = sum(r.get("usd") or 0 for r in rows)
    print("STORAGE_SPEND rows", len(rows), "usd", usd)
    assert usd == 0
