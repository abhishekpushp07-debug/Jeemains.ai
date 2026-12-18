"""Owner-issued, expiring grants for the fixed owner files (ARTIFACTS: ZIPs, PDFs and the book's .md); no public mint endpoint."""
from datetime import datetime, timezone
from hashlib import sha256
import hmac
import logging
from pathlib import Path
import re

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from starlette.concurrency import run_in_threadpool

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / "neetlive" / "exports" / "neetlive-content.zip"
ARTIFACT_TYPE = "neetlive-content-zip"
# What the Witcircle app gives neetlive.ai (17 Dec 2026): chapters, checked cards, picture list, guide
# (neetlive/tools/export_handover.py, made fresh from the live data; each rebuild needs a new link).
NEETLIVE_HANDOVER_TYPE = "neetlive-data-handover-zip"
# The owner's list of pictures whose author's licence needs a credit (neetlive/tools/picture_credits.py).
PICTURE_CREDITS_TYPE = "picture-credits-xlsx"
HANDOFF_TYPE = "rank-mission-handoff-zip"
THEME_GUIDE_TYPE = "glossy-theme-guide-pdf"
SHINE_CODE_TYPE = "shine-web-code-zip"
CEO_KIT_TYPE = "ceo-dashboard-handoff-zip"
BOOK_PDF_TYPE = "choice-matched-book-pdf"
BOOK_ZIP_TYPE = "choice-matched-book-zip"
BOOK_MD_TYPE = "choice-matched-book-md"
WORK_LIST_TYPE = "website-work-list-md"
PIPELINE_TYPE = "tags-pipeline-handoff-md"
SHUFFLE_TYPE = "random-sawaal-handoff-md"
SHIFT_NOTE_TYPE = "jan-attempt-note-md"
HIGH_CHANCE_TYPE = "high-chance-handoff-md"
RAPID_LOOK_TYPE = "rapid-fire-look-zip"
PARTNER_PACKAGE_TYPE = "partner-data-package-zip"
PARTNER_BOOK_PDF_TYPE = "partner-book-pdf"
PARTNER_BOOK_MD_TYPE = "partner-book-md"
PARTNER_BOOK_ZIP_TYPE = "partner-book-zip"
PARTNER_BOOK = "JEELIVE_Rank_RapidFire_Stories_Build_Guide"
PARTNER_MISSION_TYPE = "partner-mission-pdf"
PARTNER_CODE_TYPE = "partner-code-zip"
PARTNER_MISSION = "JEELIVE_Partner_App_Mission"
PARTNER_CODE = "JEELIVE_Partner_Code"
BOOK = "JEELIVE_Student_Choice_and_Matched_Book"
# .md goes out as plain bytes so a browser saves the file instead of opening it as a page.
MEDIA_TYPES = {".pdf": "application/pdf", ".zip": "application/zip", ".md": "application/octet-stream",
               ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}
# type -> (file, download name, longest grant in hours)
ARTIFACTS = {
    ARTIFACT_TYPE: (ARTIFACT, "neetlive-content.zip", 24),
    NEETLIVE_HANDOVER_TYPE: (ROOT / "neetlive" / "exports" / "NEETLIVE_Data_Handover.zip", "NEETLIVE_Data_Handover.zip", 168),
    PICTURE_CREDITS_TYPE: (ROOT / "neetlive" / "exports" / "Picture_Credits.xlsx", "Picture_Credits.xlsx", 168),
    HANDOFF_TYPE: (ROOT / "handoff" / "JEELIVE_Rank_Mission_Website_Handoff.zip", "JEELIVE_Rank_Mission_Website_Handoff.zip", 168),
    THEME_GUIDE_TYPE: (ROOT / "handoff" / "theme_guide" / "JEELIVE_App_Glossy_Theme_Guide.pdf", "JEELIVE_App_Glossy_Theme_Guide.pdf", 168),
    SHINE_CODE_TYPE: (ROOT / "handoff" / "theme_guide" / "JEELIVE_Shine_Web_Code.zip", "JEELIVE_Shine_Web_Code.zip", 168),
    CEO_KIT_TYPE: (ROOT / "handoff" / "JEELIVE_CEO_Dashboard_Handoff.zip", "JEELIVE_CEO_Dashboard_Handoff.zip", 168),
    BOOK_PDF_TYPE: (ROOT / "handoff" / "feature_book" / f"{BOOK}.pdf", f"{BOOK}.pdf", 168),
    BOOK_ZIP_TYPE: (ROOT / "handoff" / f"{BOOK}.zip", f"{BOOK}.zip", 168),
    BOOK_MD_TYPE: (ROOT / "handoff" / "feature_book" / "BOOK.md", f"{BOOK}.md", 168),
    WORK_LIST_TYPE: (ROOT / "handoff" / "website_work" / "JEELIVE_Website_Work_List.md", "JEELIVE_Website_Work_List.md", 168),
    PIPELINE_TYPE: (ROOT / "handoff" / "website_work" / "JEELIVE_Tags_Pipeline_Handoff.md", "JEELIVE_Tags_Pipeline_Handoff.md", 168),
    SHUFFLE_TYPE: (ROOT / "handoff" / "website_work" / "JEELIVE_Random_Sawaal_Handoff.md", "JEELIVE_Random_Sawaal_Handoff.md", 168),
    SHIFT_NOTE_TYPE: (ROOT / "handoff" / "website_work" / "JEELIVE_2027_Jan_Attempt_Note.md", "JEELIVE_2027_Jan_Attempt_Note.md", 168),
    HIGH_CHANCE_TYPE: (ROOT / "handoff" / "website_work" / "JEELIVE_High_Chance_Handoff.md", "JEELIVE_High_Chance_Handoff.md", 168),
    # Rapid Fire's look for the website (guide + screenshots + the app's own pictures), from handoff/website_work/rapid_fire_look/.
    RAPID_LOOK_TYPE: (ROOT / "handoff" / "website_work" / "JEELIVE_RapidFire_Look.zip", "JEELIVE_RapidFire_Look.zip", 168),
    # The partner app (plan.md): the data package is built on the server from the live data (partner_package.py; each
    # rebuild needs a new link), the build guide is made in the workspace (handoff/partner_book/).
    PARTNER_PACKAGE_TYPE: (ROOT / "backend" / "partner_out" / "JEELIVE_Partner_Package.zip", "JEELIVE_Partner_Package.zip", 168),
    PARTNER_BOOK_PDF_TYPE: (ROOT / "handoff" / "partner_book" / f"{PARTNER_BOOK}.pdf", f"{PARTNER_BOOK}.pdf", 168),
    PARTNER_BOOK_MD_TYPE: (ROOT / "handoff" / "partner_book" / "BOOK.md", f"{PARTNER_BOOK}.md", 168),
    PARTNER_BOOK_ZIP_TYPE: (ROOT / "handoff" / f"{PARTNER_BOOK}.zip", f"{PARTNER_BOOK}.zip", 168),
    PARTNER_MISSION_TYPE: (ROOT / "handoff" / "partner_book" / f"{PARTNER_MISSION}.pdf", f"{PARTNER_MISSION}.pdf", 168),
    PARTNER_CODE_TYPE: (ROOT / "handoff" / f"{PARTNER_CODE}.zip", f"{PARTNER_CODE}.zip", 168),
}
DOWNLOAD_HEADERS = {"Cache-Control": "private, no-store", "Pragma": "no-cache",
                    "Referrer-Policy": "no-referrer", "X-Content-Type-Options": "nosniff"}


class RedactOwnerDownload(logging.Filter):
    """Keep capability tokens out of application access logs."""
    def filter(self, record):
        if isinstance(record.args, tuple):
            record.args = tuple(re.sub(r"(/api/owner-downloads/)[^\s?]+", r"\1[REDACTED]", arg)
                                if isinstance(arg, str) else arg for arg in record.args)
        return True


def make_router(db):
    router = APIRouter(prefix="/owner-downloads")
    access_log = logging.getLogger("uvicorn.access")
    if not any(isinstance(f, RedactOwnerDownload) for f in access_log.filters):
        access_log.addFilter(RedactOwnerDownload())

    @router.get("/{token}", include_in_schema=False)
    async def download(token: str):
        missing = HTTPException(404, "Download link is invalid, expired or replaced.", headers=DOWNLOAD_HEADERS)
        if not re.fullmatch(r"[a-f0-9]{64}", token):
            raise missing
        digest = sha256(bytes.fromhex(token)).hexdigest()
        grant = await db.owner_download_grants.find_one({
            "token_sha256": digest, "artifact_type": {"$in": list(ARTIFACTS)},
            "revoked_at": None, "expires_at": {"$gt": datetime.now(timezone.utc)},
        }, {"_id": 0, "artifact_sha256": 1, "artifact_type": 1})
        if not grant:
            raise missing
        path, name, _ = ARTIFACTS[grant["artifact_type"]]
        try:
            # Read once, verify once, return those EXACT bytes (no replacement race).
            payload = await run_in_threadpool(path.read_bytes)
        except OSError:
            raise missing
        if not hmac.compare_digest(sha256(payload).hexdigest(), grant["artifact_sha256"]):
            raise missing
        return Response(payload, media_type=MEDIA_TYPES[Path(name).suffix], headers={
            **DOWNLOAD_HEADERS, "Content-Disposition": f'attachment; filename="{name}"',
        })

    return router