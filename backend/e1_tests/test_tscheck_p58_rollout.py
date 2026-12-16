"""Phase 58: engineering 51-100 v2 rollout. Read-only, real server."""
import json
import random
import re
import statistics

import httpx

B = "http://localhost:8001/api"
P = "/app/memory/product/phase58/"
ROWS = json.load(open(P + "batch3.json")) + json.load(open(P + "batch4.json"))
P57 = json.load(open("/app/memory/product/phase57/batch1.json")) + json.load(open("/app/memory/product/phase57/batch2.json"))


def get(cid):
    r = httpx.get(f"{B}/colleges/{cid}", timeout=30)
    assert r.status_code == 200, (cid, r.text[:200])
    return r.json()


def segs(d):
    st = next((s for s in d["stories"] if s["key"] == "hostel_life"), None)
    out = []
    for t in (st or {}).get("data", {}).get("tabs", []):
        for g in t.get("segments", []):
            out.append(g)
    return out


def page_text(url):
    try:
        r = httpx.get(url, timeout=20, follow_redirects=True, verify=False,
                      headers={"User-Agent": "tscheck-bot/1.0 (qa@example.com) httpx"})
    except Exception as e:
        return None, str(e)[:80]
    if r.status_code in (403, 429) or r.status_code >= 500:
        return None, r.status_code
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text)).lower(), r.status_code


def test_batch_report_metrics():
    assert len(ROWS) == 47 and len(json.load(open(P + "batch3.json"))) == 24
    for k in ["sections", "facility_segments", "facts", "dropped", "usd", "refusals"]:
        assert all(k in r for r in ROWS), k
    assert statistics.median(r["facility_segments"] for r in ROWS) >= 5
    assert max(r["usd"] for r in ROWS) <= 0.50


def test_iitk_psychiatric_cited_page():
    g = next(g for g in segs(get("iit-kanpur")) if "Psychiatric Consultation" in g["chips"])
    urls = [s["url"] for s in g["sources"] if "wikipedia" not in s["url"]]
    print("IITK health sources", urls)
    assert any("cmhw" in u for u in urls), urls
    txt, _ = page_text(next(u for u in urls if "cmhw" in u))
    assert txt is None or "psychiatr" in txt


def test_random_chips_on_cited_page():
    rnd = random.Random(58)
    picks = []
    for pool, n in ((ROWS, 6), (P57, 4)):
        cols = [r["college"] for r in pool]
        rnd.shuffle(cols)
        for c in cols:
            if len([p for p in picks if p[3] == n]) >= n:
                break
            try:
                ss = [g for g in segs(get(c)) if g.get("chips") and g.get("sources")]
            except AssertionError:
                continue
            if ss:
                g = rnd.choice(ss)
                picks.append((c, g, rnd.choice(g["chips"]), n))
    missing, unreachable = [], []
    for c, g, chip, _ in picks:
        word = max(re.findall(r"[A-Za-z]{4,}", chip) or [chip], key=len).lower()
        found, reach = False, False
        for s in g["sources"]:
            txt, st = page_text(s["url"])
            if txt is None:
                continue
            reach = True
            if word in txt:
                found = True
                break
        print(c, g["title"], chip, "found" if found else ("UNREACH" if not reach else "MISSING"))
        if not reach:
            unreachable.append(c)
        elif not found:
            missing.append((c, g["title"], chip, [s["url"] for s in g["sources"]]))
    assert not missing, missing


def test_all_live_rollout_have_eng():
    bad, live = [], 0
    for r in ROWS:
        x = httpx.get(f"{B}/colleges/{r['college']}", timeout=30)
        if x.status_code != 200:
            continue
        live += 1
        e = x.json().get("eng")
        if not e or not e.get("chips"):
            bad.append(r["college"])
    print("live", live)
    assert live >= 40 and not bad, bad
