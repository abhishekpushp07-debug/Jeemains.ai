"""Phase 50 (pocket a): build the versioned NEET dataset data/colleges/neet/mcc_2025.json from MCC's official CDN PDFs
(Round 1 via mcc.parse, Round 2 + Round 3 via mcc_rounds.parse), MBBS, every quota, PwD rows apart. Then report, for
the imported medical colleges, which rounds match (an institute's name on the row line, letters only, prefix match).
    cd /app/backend && nice python3 /app/memory/product/phase50/proof/neet_dataset_50.py"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, "/app/backend")
from features.colleges import lists as L  # noqa: E402
from features.colleges import pocket as P  # noqa: E402
from features.colleges.research import mcc, mcc_rounds  # noqa: E402

CDN = "https://cdnbbsr.s3waas.gov.in/s3e0f7a4d0ef9b84b83b693bbf3feb8e6e/uploads/"
ROUNDS = [("Round 2", CDN + "2025/09/202509182057444522.pdf"), ("Round 3", CDN + "2025/10/202510231856675154.pdf")]  # R3: the "Revised" (final) list
OUT = Path("/app/backend/data/colleges/neet/mcc_2025.json")


def norm(s):
    return re.sub(r"[^a-z]", "", s.lower())


r1 = mcc.read(L.MCC_R1, course="MBBS", quota="any")
data = {"format": 1, "dataset": "MCC NEET-UG 2025 AIQ + central quotas, MBBS closing ranks", "version": "2025.1",
        "rule": "closing rank = highest rank allotted in that round per institute + quota + category; PwD apart (<cat>-PwD)",
        "rounds": {"Round 1": {"source": L.MCC_R1, "rows_verified": r1.get("rows_verified"), "closing_ranks": r1.get("closing_ranks", [])}}}
for name, url in ROUNDS:
    r = mcc_rounds.read(url, name)
    data["rounds"][name] = {"source": url, "rows_allotted_this_round": r.get("rows_allotted_this_round"), "problems_count": r.get("problems_count"), "closing_ranks": r.get("closing_ranks", [])}
data["not_found"] = {"Stray": "no official MCC CDN link for the 2025 stray-vacancy result was found (mcc.nic.in archive refuses the reader)"}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(data, indent=0, ensure_ascii=False))

meds = json.load(open("/app/backend/data/colleges/lists/medical_top200.json"))["colleges"][:25]
held = set(json.load(open("/app/backend/data/colleges/held_official.json"))["colleges"])
cov = {}
for i, e in enumerate(meds, 1):
    if e.get("id") in held:
        continue
    m = P._mcc_rows({**e, "list": "medical_top200"}, "medical")
    if m.get("status") != "ok" or not m.get("rows"):
        cov[e["id"]] = {"pos": i, "rounds": [], "why": m.get("status")}
        continue
    key = norm(m["rows"][0]["institute"])
    got = ["Round 1"]
    for name, _ in ROUNDS:
        hits = {norm(x["institute"]) for x in data["rounds"][name]["closing_ranks"]}
        if any(len(h) >= 10 and (key.startswith(h) or h.startswith(key[:len(h)])) for h in hits):
            got.append(name)
    cov[e["id"]] = {"pos": i, "rounds": got}
Path("/app/memory/product/phase50/proof/neet_coverage_50.json").write_text(json.dumps(cov, indent=1))
print({k: len(v["closing_ranks"]) for k, v in data["rounds"].items()})
print({"colleges": len(cov), "with_R1": sum("Round 1" in v["rounds"] for v in cov.values()),
       "with_R2": sum("Round 2" in v["rounds"] for v in cov.values()), "with_R3": sum("Round 3" in v["rounds"] for v in cov.values()),
       "no_mcc": [k for k, v in cov.items() if not v["rounds"]]})
