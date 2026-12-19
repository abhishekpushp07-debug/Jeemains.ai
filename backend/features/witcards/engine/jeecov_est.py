"""$0 JEE coverage estimate (root, iteration 104, decision 3). No model calls: NCERT text length from local files, live card counts,
calibration points = chapters with measured fact coverage (Biology depth starts + the four Maths chapters + jeefill98 sections)."""
import json
import os
import re

from features.witcards.engine import depth_lane as L
from features.witcards.engine.core import Run
from features.witcards.engine.text2 import ncert_sections

FACTS = "/app/backend/.runlogs/facts"


def chars(ch):
    try:
        secs = ncert_sections(Run(ch + "-v3", cap=0, bucket="repass"), ch)
    except Exception as e:
        return None, str(e)[:80]
    return sum(len(v) for v in secs.values()), len(secs)


def measured(ch):
    fs = [f for f in os.listdir(FACTS) if f.startswith(ch) and f.endswith(".v2.json")]
    cv = f"{FACTS}/{ch}.covered.json"
    if not fs or not os.path.exists(cv):
        return None
    n, c = len(json.load(open(f"{FACTS}/{fs[0]}"))), len(json.load(open(cv)))
    return {"facts": n, "coverage": round(min(1, c / max(1, n)), 3)}


syl = json.load(open("/app/backend/data/syllabus/jee.json"))
txt = json.dumps(syl)
jee = sorted(set(re.findall(r'"id": "(jee-(?:phy|chem|math)-1[12]-[a-z0-9-]+?)"', txt)) - {x for x in re.findall(r'"id": "(jee-[a-z0-9-]+-s\d+)"', txt)})
jee = [c for c in jee if not re.search(r"-s\d+$", c)]
out = {"jee": {}, "calib": {}}
for ch in jee:
    n = L.live_n(ch)
    if n == 0:
        continue
    k, ns = chars(ch)
    out["jee"][ch] = {"cards": n, "chars": k, "sections": ns, "measured": measured(ch)}
for st in json.load(open("/app/memory/product/phase62/depth_progress.json")):
    ch = st.get("chapter")
    if not ch or st.get("coverage_before") is None:
        continue
    k, _ = chars(ch)
    out["calib"][ch] = {"cards": st.get("before"), "coverage": st.get("coverage_before"), "facts": st.get("facts"), "chars": k,
                        "after": st.get("after"), "coverage_after": st.get("coverage_after"), "spent": st.get("spent")}
for ch in [c for c in out["jee"] if out["jee"][c]["measured"]]:
    out["calib"][ch] = {"cards": out["jee"][ch]["cards"], "chars": out["jee"][ch]["chars"], **out["jee"][ch]["measured"]}
json.dump(out, open("/app/memory/product/phase62/jeecov_estimate_raw.json", "w"), indent=1)
print("JEECOV-RAW", len(out["jee"]), len(out["calib"]))
