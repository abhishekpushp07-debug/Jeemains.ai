"""Phase 127 (REQ-12701/12702): the P125 3-way intake (pod -> crawl tool -> Wayback of the exact official URL) for the Maharashtra
later rounds and Gujarat R1-R6, appended to phase125/register.json (one row per URL, with its outcome), plus the OCR outcome of the
image-only MH s3waas PDF (local tesseract, $0).
Maharashtra's State CET Cell portal (medicalug2025.mahacet.org/NEET-UG-2025, linked from cetcell.mahacet.org) links its NEET-UG 2025
files on the Cell's own S3 bucket statecetcell.s3.ap-south-1.amazonaws.com: those files count as official because the official
portal page links them (the page itself is stored next to them as the provenance).
    cd /app/backend && nice -n 10 prlimit --as=3000000000 python3 /app/memory/product/phase127/intake127.py
"""
import json
import sys

sys.path.insert(0, "/app/memory/product/phase125")
import intake  # noqa: E402

PORTAL = "https://medicalug2025.mahacet.org/NEET-UG-2025/login"
S3 = "https://statecetcell.s3.ap-south-1.amazonaws.com/Notifications_UG25/"
GJ = "https://medadmgujarat.ncode.in/web/UG2025/"
URLS = [PORTAL] + [S3 + f for f in (
    "SellList+R2-MBBS-BDS.pdf", "SellList+3-MBBS-BDS.pdf.pdf", "SellList+R4-MBBS-BDS.pdf", "SellList+R5-MBBS-BDS.pdf",
    "SeatMatrix-MBBSBDS-R2.pdf", "SeatMatrix-MBBSBDS-R3.pdf", "SeatMatrix-MBBSBDS-R4.pdf.pdf",
    "SelectionList+R7.pdf", "SellList+R8-BDS_ISS2.pdf", "SellList+R9-BDS_ISS3.pdf")] + [
    "https://medicalug2025.mahacet.org/NEET-UG-2025/instructions-downloadFile/SelectionList%20R6-Web.pdf"] + [GJ + f for f in (
    "R1/r1_last_merit_mopwise.pdf", "R2/r2_last_merit_mopwise.pdf", "R3/r3_last_merit_mopwise.pdf", "R4/ROUND4_last_merit_mopwise.pdf",
    "R5/r5_last_merit_mopwise.pdf?v=1", "R6/R6_last_merit_mopwise.pdf?v=1")]
intake.OFFICIAL.update({"medicalug2025.mahacet.org": "MH", "statecetcell.s3.ap-south-1.amazonaws.com": "MH"})
intake.urls = lambda: URLS


def ocr_note():
    """REQ-12702: the s3waas MH file is image-only; tesseract read all 16 pages (/tmp/p127/ocr/p-*.txt)."""
    reg = json.load(open(intake.REG))
    for f in reg["files"]:
        if f["url"].endswith("/2025/06/2025061472.pdf") and f.get("stored"):
            f["ocr"] = {"tool": "tesseract 5 (local, $0), 200 dpi greyscale, 16/16 pages", "cycle": "2025",
                        "what": "NTA press release 14 June 2025: NEET (UG) 2025 result / NTA scores declared (national)",
                        "use": "rejected as a state-quota source: no Maharashtra college, seat type or closing rank in it (confirmed 2025 cycle)"}
            f["doc_type"], f["cycle"] = "notice", "2025"
    json.dump(reg, open(intake.REG, "w"), indent=1)


if __name__ == "__main__":
    ocr_note()
    intake.main()
    reg = json.load(open(intake.REG))
    for f in reg["files"]:
        if f["url"] in URLS:
            f.setdefault("phase", "p127")
            if f["url"].startswith(S3) or "instructions-downloadFile" in f["url"]:
                f["linked_from"] = PORTAL
    json.dump(reg, open(intake.REG, "w"), indent=1)
