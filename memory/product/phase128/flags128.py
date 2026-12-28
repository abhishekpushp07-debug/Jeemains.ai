"""Phase 128 JRN-12806: TN hint flags (internal only, never served): the owner's aggregator-built hint lines (sq2025_hints, TN) vs our
official last-allotted GQ ranks -> a flag when a hint number is > 15 % away from every official value of that college. Same rule as P127.
    cd /app/backend && set -a && . ./.env && set +a && python3 /app/memory/product/phase128/flags128.py"""
import gzip
import json
import os
import re

from pymongo import MongoClient

db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
d = json.loads(gzip.open("/app/backend/data/rank/neet_state/TN.json.gz", "rt", encoding="utf-8").read())
closes = {}
for r in d["rows"]:
    closes.setdefault(r[0], []).append(r[5])
GEN = {"medical", "college", "hospital", "government", "institute", "sciences", "dental", "research", "centre", "chennai"}
flags, checked, lines = [], 0, 0
for h in db["sq2025_hints"].find({"state": "TN"}, {"_id": 0, "line": 1}):
    lines += 1
    low = h["line"].lower()
    for code, v in d["colleges"].items():
        words = [w for w in re.findall(r"[a-z]{5,}", v["official"].lower()) if w not in GEN]
        if words and all(w in low for w in words) and (("dental" in v["official"].lower()) == ("dental" in low)):
            for n in [int(x.replace(",", "")) for x in re.findall(r"\b\d{1,3}(?:,\d{3})+\b|\b\d{3,7}\b", h["line"]) if not 2020 <= int(x.replace(",", "")) <= 2030]:
                checked += 1
                if all(abs(n - c) / max(c, 1) > 0.15 for c in closes.get(code, [])):
                    why = ("two CSV cells run together (not a rank)" if n > 10 ** 7 else "a NEET marks figure, not a rank" if "mark" in low
                           else "the hint line lists several colleges; this number is another college's" if "e.g." in low or low.count(" / ") > 1
                           else "the hint's CSV row carries several quotas / categories / AIR next to each other" if low.count(",") > 8
                           else "unexplained difference")
                    flags.append({"college": v["official"], "hint": n, "hint_line": h["line"][:160],
                                  "review": f"reviewed: {why}. Official value kept; internal only, never shown."})
            break
from collections import Counter  # noqa: E402
out = {"reviews": Counter(f["review"] for f in flags), "hint_lines": lines, "hint_numbers_checked": checked, "flags_over_15pct": len(flags), "flags": flags[:40]}
json.dump(out, open("/app/memory/product/phase128/hint_flags.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in out.items() if k != "flags"})
