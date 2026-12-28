"""Phase 130b REQ-13062: rajugneet2025.in is accepted as Rajasthan's official 2025 counselling-board site (owner + root, 28 Dec;
supersedes REQ-12902 for this domain only). Its own home page (Wayback 2025-08-14) names "Office of the Chairman, NEET UG Medical &
Dental Admission/Counseling Board-2025 SMS Medical College, JLN Marg Jaipur" and is stored as provenance. The 3 allotment lists the
P129 intake recorded as rejected are re-taken through the P125 3-way intake (pod, then Wayback of the exact URL), SHA-256 + stored.
    cd /app/backend && set -a && . ./.env && set +a && nice -n 10 python3 /app/memory/product/phase130b/intake130b.py"""
import json
import sys

sys.path.insert(0, "/app/memory/product/phase125")
import intake  # noqa: E402

B = "https://rajugneet2025.in/"
URLS = [B, B + "docs_upd/allottment%20list_r4_17112025%20for%20web.pdf", B + "docs_upd/allotted_list_web_r5_16122025.pdf",
        B + "docs_upd/allotted_list_web_r6_26122025.pdf"]
intake.OFFICIAL.update({"rajugneet2025.in": "RJ", "www.rajugneet2025.in": "RJ"})
intake.urls = lambda: URLS
TS = {URLS[0]: "20250814033749", URLS[1]: "20251202073133", URLS[2]: "20260105051800", URLS[3]: "20260105045750"}  # 2025-cycle captures (CDX)
intake.fetch = lambda url: (None, "domain parked since Jan 2026 (live bytes are a parking page) - Wayback only")


def _wayback(url):
    import urllib.request
    req = urllib.request.Request(f"https://web.archive.org/web/{TS[url]}id_/{url}", headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=180).read()
    return data, "ok", TS[url]


intake.wayback = _wayback
if __name__ == "__main__":
    reg = json.load(open(intake.REG))
    old = [f for f in reg["files"] if f["url"] in URLS]
    reg["files"] = [f for f in reg["files"] if f["url"] not in URLS]
    reg.setdefault("superseded", []).extend({**f, "superseded_by": "p130b REQ-13062"} for f in old if f.get("phase") != "p130b")
    json.dump(reg, open(intake.REG, "w"), indent=1)
    intake.main()
    reg = json.load(open(intake.REG))
    for f in reg["files"]:
        if f["url"] in URLS:
            f.update(phase="p130b", provenance="rajugneet2025.in home page names the Chairman, NEET UG Medical & Dental Admission/Counseling Board-2025, SMS Medical College, Jaipur (REQ-13062)")
    json.dump(reg, open(intake.REG, "w"), indent=1)
