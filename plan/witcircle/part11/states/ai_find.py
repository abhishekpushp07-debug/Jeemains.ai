"""Ask Claude (web search) for a state's counselling files; results kept in data/<st>/ai_find_<key>.json.

Run: python3 ai_find.py <st> <key> "<what to find>"
"""
import json
import sys
from pathlib import Path

from claude import find

st, key, what = sys.argv[1], sys.argv[2], " ".join(sys.argv[3:])
out = Path(__file__).parent / "data" / st
out.mkdir(parents=True, exist_ok=True)
links = find(what)
(out / f"ai_find_{key}.json").write_text(json.dumps({"what": what, "links": links}, indent=1, ensure_ascii=False))
for x in links:
    print(x.get("year"), x.get("round"), x.get("source"), x.get("url"), "|", x.get("title"))
print(len(links), "links")
