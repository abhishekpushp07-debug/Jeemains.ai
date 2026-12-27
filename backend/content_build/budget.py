"""Phase 110 (REQ-11009): exact cost estimate per launch bucket = items x tokens x price, from today's database counts.

    cd /app/backend && python3 -m content_build.budget          # prints the table and rewrites the estimate block of budget_ledger.md

Prices come from features.witcards.engine.core.PRICE (USD per token, in / out). Token sizes per item are measured from the stored
content (mean characters / 4) plus each job's fixed prompt share; batching is stated per bucket.
"""
import re
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, "/app/backend")
load_dotenv("/app/backend/.env")
from features.witcards.engine import core  # noqa: E402

LEDGER = Path("/app/memory/product/budget_ledger.md")
MODEL, ALT = "gemini-3-flash-preview", "claude-sonnet-5-5"


def mean_tokens(col, q: dict, fields: tuple, sample: int = 400) -> float:
    docs = list(core.db()[col].aggregate([{"$match": q}, {"$sample": {"size": sample}}, {"$project": {f: 1 for f in fields}}]))
    if not docs:
        return 0.0
    chars = [sum(len(str(d.get(f) or "")) for f in fields) for d in docs]
    return sum(chars) / len(chars) / 4


def plans() -> list:
    db = core.db()
    cc = db["content_cards"]
    rf_fields = ("prompt", "options", "explain", "formula")
    jee_q = {"wc.served": True, "wc.exam": "JEE", "verified": {"$ne": 1}}
    neet_q = {"wc.served": True, "wc.exam": "NEET", "verified": {"$ne": 1}}
    bit_q = {"wc.served": True, "wc.exam": "BITSAT", "verified": {"$ne": 1}}
    sets_q = {"status": "published"}
    out = []
    # (bucket, what, items, tokens in per item, tokens out per item, batch note)
    for bucket, what, q, col, fields, sys_tok, per_call, tout in (
        ("launch-rf-jee", "RF JEE pending review", jee_q, "content_cards", rf_fields, 900, 10, 70),
        ("launch-rf-neet", "RF NEET unverified review", neet_q, "content_cards", rf_fields, 900, 10, 70),
        ("launch-bitsat", "BITSAT pending review", bit_q, "content_cards", rf_fields, 900, 10, 70),
        ("launch-match-w12", "Match W12 audit (published sets)", sets_q, "match_v1_sets", ("anchor", "fact_pool", "learned_line"), 1200, 5, 90),
    ):
        n = db[col].count_documents(q)
        item = mean_tokens(col, q, fields)
        out.append({"bucket": bucket, "what": what, "items": n, "tin": round(item + sys_tok / per_call), "tout": tout, "batch": per_call})
    # 43 Match rewrites (W12 plan): one call each, the set in, a rewritten set out
    out.append({"bucket": "launch-match-w12", "what": "Match W12 rewrites", "items": 43, "tin": 2500, "tout": 900, "batch": 1})
    slides = sum(len(r.get("slides") or []) for r in db["story_rings"].find({}, {"slides": 1}))
    out.append({"bucket": "launch-copy", "what": "Stories/Formula slide copy check", "items": slides, "tin": 260, "tout": 40, "batch": 10})
    stories = db["college_stories"].count_documents({"live": True})
    out.append({"bucket": "launch-copy", "what": "College story copy check", "items": stories, "tin": 420, "tout": 40, "batch": 10})
    for p in out:
        for m, key in ((MODEL, "usd"), (ALT, "usd_alt")):
            pin, pout = core.PRICE[m]
            p[key] = round(p["items"] * (p["tin"] * pin + p["tout"] * pout), 2)
    return out


def table(ps: list) -> str:
    caps = core.LAUNCH_BUCKETS
    L = [f"| Bucket | Job | Items | Tokens in / out per item | Est. {MODEL} | Est. {ALT} | Bucket cap |", "|---|---|---|---|---|---|---|"]
    for p in ps:
        L.append(f"| {p['bucket']} | {p['what']} (batch {p['batch']}) | {p['items']:,} | {p['tin']} / {p['tout']} | ${p['usd']:.2f} | ${p['usd_alt']:.2f} | ${caps[p['bucket']]:.0f} |")
    by = {}
    for p in ps:
        by.setdefault(p["bucket"], [0, 0])
        by[p["bucket"]][0] += p["usd"]; by[p["bucket"]][1] += p["usd_alt"]
    L += ["", "| Bucket | Total est. (flash) | Total est. (sonnet) | Cap | Fits? |", "|---|---|---|---|---|"]
    for b, cap in caps.items():
        f, s = by.get(b, [0, 0])
        L.append(f"| {b} | ${f:.2f} | ${s:.2f} | ${cap:.0f} | {'yes' if f <= cap else 'NO'} (flash) / {'yes' if s <= cap else 'NO'} (sonnet) |")
    return "\n".join(L)


if __name__ == "__main__":
    t = table(plans())
    print(t)
    if LEDGER.exists():
        s = LEDGER.read_text()
        s = re.sub(r"<!-- estimate -->.*<!-- /estimate -->", "<!-- estimate -->\n" + t + "\n<!-- /estimate -->", s, flags=re.S)
        LEDGER.write_text(s)
