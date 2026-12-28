"""Phase 129 (REQ-12901/12902/12903): the P125 3-way intake for MP / UP / RJ / PB URLs discovered from Wayback CDX (28 Dec 2026),
appended to phase125/register.json. rajugneet2025.in is not a government domain: its files are fetched but stay unaccepted until an
official Rajasthan government page naming it as the 2025 counselling site is stored (REQ-12902) - none was found.
    cd /app/backend && set -a && . ./.env && set +a && nice -n 10 prlimit --as=3000000000 python3 /app/memory/product/phase129/intake129.py"""
import json
import sys

sys.path.insert(0, "/app/memory/product/phase125")
import intake  # noqa: E402

MP = "https://dme.mponline.gov.in/ql_dme/DMECounselling_Public/DMEUG/2025/"
UP = "https://upneet.gov.in/PDFFile/"
RJ = "https://rajugneet2025.in/docs_upd/"
URLS = [MP + f for f in (
    "2025_DME_UG_%20Revised%20First%20Round%20Allotment%20Opening%20Closing%20_FR_V002_34.pdf",
    "2025_DME_UG__DISPLAY%20OPENING_CLOSING_FR_V001_30.pdf",
    "Display%20Second%20Round%20Allotment%20Opening%20Closing%202025_DME_UG_SR_REPORT_65.pdf",
    "DISPLAY_OPENING_CLOSING%20MOPUP%20ROUND%20V2_93.pdf",
    "Display%20allotment%20_GURUGOBIND_COLLEGE_110.pdf")] + [UP + f for f in (
    "2580.PDF", "REGISTRATIONDATA_NEETUG2025_ROUND3.PDF", "REGISTRATIONDATA_NEETUG2025_ROUNDTWO.PDF", "NEWMERTIT_UG_2025_R1_250811_163635.PDF")] + [
    "https://upneet.gov.in/Newsandevent1.aspx"] + [RJ + f for f in (
    "allottment%20list_r4_17112025%20for%20web.pdf", "allotted_list_web_r5_16122025.pdf", "allotted_list_web_r6_26122025.pdf")]
intake.OFFICIAL.update({"dme.mponline.gov.in": "MP", "upneet.gov.in": "UP"})
intake.urls = lambda: URLS

if __name__ == "__main__":
    intake.main()
    reg = json.load(open(intake.REG))
    for f in reg["files"]:
        if f["url"] in URLS:
            f.setdefault("phase", "p129")
            if f["url"].startswith(RJ):
                f.update(state="RJ", official=False, outcome="rejected",
                         reason="rajugneet2025.in is not a government domain and no official Rajasthan government page naming it as the 2025 counselling site "
                                "could be stored (medicaleducation.rajasthan.gov.in / rajmedical.org captures unreachable or silent) - REQ-12902")
    json.dump(reg, open(intake.REG, "w"), indent=1)
