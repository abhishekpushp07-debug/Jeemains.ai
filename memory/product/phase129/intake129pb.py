"""Phase 129: Punjab (BFUHS, official) 2025 MBBS/BDS allotment results discovered in the Wayback CDX of bfuhs.ac.in/MBBS2025/ -> the
P125 3-way intake (pod, then Wayback of the exact official URL), appended to register.json.
    cd /app/backend && set -a && . ./.env && set +a && nice -n 10 python3 /app/memory/product/phase129/intake129pb.py"""
import json
import sys

sys.path.insert(0, "/app/memory/product/phase125")
import intake  # noqa: E402

B = "https://bfuhs.ac.in/MBBS2025/"
URLS = [B + f for f in ("1stRoundFinalAllotmentNEETUG-2025_Final14.08.2025.pdf", "RevisedProvisionalAllotmentList2nd.pdf",
                        "Provisional%20allotment%20under%20NEET%20UG%202025%20date%2025.09.2025.pdf", "FinalAllotmentR3AfterWeedingOut03.11.2025.pdf",
                        "AllotmentR3.pdf", "ProvisionalResultStrayVacancyRound18.11.2025.pdf")]
intake.OFFICIAL.update({"bfuhs.ac.in": "PB"})
intake.urls = lambda: URLS
if __name__ == "__main__":
    intake.main()
    reg = json.load(open(intake.REG))
    for f in reg["files"]:
        if f["url"] in URLS:
            f.setdefault("phase", "p129")
    json.dump(reg, open(intake.REG, "w"), indent=1)
