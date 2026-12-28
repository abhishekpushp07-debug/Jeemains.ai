"""Phase 126 REQ-12617: the owner's aggregator-built hint lines vs our official closing ranks -> an INTERNAL flag when a hint's
number is > 15 % away from every official closing rank of that college (any category / round). Never served, never shown."""
import gzip, json, os, re
from pymongo import MongoClient
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
out = {}
for st in ("BR", "KL"):
    d = json.loads(gzip.open(f"/app/backend/data/rank/neet_state/{st}.json.gz", "rt").read())
    closes = {}
    for r in d["rows"]:
        closes.setdefault(r[0], []).append(r[5])
    flags, checked = [], 0
    for h in db["sq2025_hints"].find({"state": st}, {"_id": 0, "line": 1}):
        low = h["line"].lower()
        for code, v in d["colleges"].items():
            words = [w for w in re.findall(r"[a-z]{5,}", v["official"].lower()) if w not in ("medical", "college", "hospital", "government", "institute", "sciences", "dental")]
            if words and all(w in low for w in words[:1]):
                nums = [int(x.replace(",", "")) for x in re.findall(r"\b\d{1,3}(?:,\d{3})+\b|\b\d{4,7}\b", h["line"]) if not 2020 <= int(x.replace(",", "")) <= 2030]
                for n in nums:
                    checked += 1
                    if all(abs(n - c) / max(c, 1) > 0.15 for c in closes.get(code, [])):
                        flags.append({"college": v["official"], "hint": n, "hint_line": h["line"][:160]})
                break
    out[st] = {"hint_numbers_checked": checked, "flags_over_15pct": len(flags), "examples": flags[:5]}
json.dump(out, open("/app/memory/product/phase126/hint_flags.json", "w"), indent=1, ensure_ascii=False)
print({k: (v["hint_numbers_checked"], v["flags_over_15pct"]) for k, v in out.items()})
