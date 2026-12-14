"""Phase 1.2 pockets 12-14: J&K (JKBOPEE), Tripura (TRMCC), Arunachal Pradesh (DHS / TRIHMS state quota) 2026 MBBS/BDS lists.

Their own sites do not answer from this server (J&K, Arunachal) or give no text for every round (Tripura); the official
files are taken from the exampath.in mirror, which keeps them unchanged (each opens with the authority's own letterhead
and notification). Source marked "official" with the mirror named (owner's rule of 14 Dec 2026).
Ruled tables, columns by heading (CFG[state]["role"]). Read A: PyMuPDF find_tables; read B: pdfplumber; they must agree.
Names and roll numbers are never stored.
The seat after a list's round: its upgraded / allotted columns when printed ("u_*"), else its allotted columns, unless the
status says the seat was given up. Opening / closing = lowest / highest rank holding the seat on that list.
Checks (all must pass for ok): both reads agree; serials 1..n; no rank twice in a list.
Manipur 2025 and 2026's special stray round: the official files from DHS Manipur's own two sites (CFG["mn"]["official"]: year,
pages, columns and quota per list; the 2025 lists print the seat category, a special category kept apart: "UR (PWD)").
Run: python3 tabstate.py <jk|tr|ar> read [doc=<id>] | python3 tabstate.py <jk|tr|ar> build [dry]
"""
import datetime as dt
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

import pdfplumber
import pymupdf

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from states_register import keep  # noqa: E402
from readhelp import mu_find, plumb  # noqa: E402
from rules import put  # noqa: E402

EP = "https://exampath.in/assets/downloads/neet-ug/2026/state/"
CFG = {
    "jk": {"state": "Jammu and Kashmir", "slug": "jammu-and-kashmir", "auth": "JKBOPEE", "rank_kind": "J&K UT rank (JKBOPEE merit)",
           "lists": [("jk_2026_R1", "R1", "allotment-2026-r1.pdf", "Provisional selection list, 1st round"),
                     ("jk_2026_R3", "R3", "allotment-2026-r3-mopup.pdf", "Provisional selection list, 3rd round (mop-up)"),
                     ("jk_2026_STRAY", "STRAY", "allotment-2026-stray.pdf", "Provisional selection list, stray round"),
                     ("jk_2026_SSTRAY", "SPECIAL_STRAY", "allotment-2026-stray-special.pdf", "Provisional selection list, special stray round")],
           "scanned": {},
           "scan_lists": [("jk_2026_R2", "R2", "allotment-2026-r2.pdf", "Provisional selection list, 2nd round (scan)",
                           "JKBOPEE provisional selection list of candidates of UT of J&K / Ladakh for MBBS/BDS, 2nd round."),
                          ("jk_2026_SMOPUP", "SPECIAL_MOPUP", "allotment-2026-special-mopup.pdf", "Provisional selection list, special mop-up round (scan)",
                           "JKBOPEE provisional selection list for MBBS/BDS, special mop-up round.")],
           "rank_desc": "UT RANK (the Board's J&K merit rank), a number",
           "role": [(r"^sno$", "sno"), (r"^(rollno|name|gender|r17)$", None), (r"^cat$", "ccat"), (r"^scat$", "sub"), (r"^utrank$", "rank"),
                    (r"^discipline$", "course"), (r"^institut(e|ion)$", "inst"), (r"^catsli$", "acat"), (r"^u/?adiscipline$", "u_course"),
                    (r"^u/?ainstitution$", "u_inst"), (r"^catsli2$", "u_acat"), (r"^neetrank$", "air"), (r"^neetscore$", "score")]},
    "tr": {"state": "Tripura", "slug": "tripura", "auth": "TRMCC", "rank_kind": "AIR",
           "lists": [("tr_2026_R2", "R2", "allotment-2026-r2.pdf", "Provisional allotment result, Round 2"),
                     ("tr_2026_R3", "R3", "allotment-2026-r3.pdf", "Provisional allotment result, Rounds 1-3 (all candidates)"),
                     ("tr_2026_STRAY", "STRAY", "allotment-2026-stray.pdf", "Provisional allotment result, stray vacancy round")],
           "scanned": {},
           "scan_lists": [("tr_2026_R1", "R1", "allotment-2026-r1.pdf", "Provisional allotment result, Round 1 (scan)",
                           "TRMCC Tripura Undergraduate Medical Counselling 2026, Round 1 provisional allotment result.")],
           "rank_desc": "NEET rank (All India Rank), a number",
           "role": [(r"^srno$", "sno"), (r"^(neetrollno|name|domicile)$", None), (r"^neetrank$", "rank"), (r"^neetmarks$", "score"),
                    (r"^(candidatescategory|category)$", "ccat"), (r"^(candidatessubcate|subcategory)", "sub"), (r"^allottedcategory", "acat"),
                    (r"^allottedinstitute$", "inst"), (r"^allottedprogram$", "course"), (r"^allotmentstatus$", "status")]},
    "ar": {"state": "Arunachal Pradesh", "slug": "arunachal-pradesh", "auth": "DHTE Arunachal Pradesh", "rank_kind": "AIR",
           "lists": [("ar_2026_R1", "R1", "allotment-2026-r1.pdf", "Round 1 allotment, state quota (APST and others)"),
                     ("ar_2026_R2", "R2", "allotment-2026-r2.pdf", "Round 2 allotment (Round 1 seats, willingness, upgradation)")],
           # the mirror's "stray-2" file is DHTE's Stray Round-2 list of 12-10-2026 (same bytes): read as ar_2026_STRAY_2_OCT
           "scanned": {},
           "rank_desc": "All India Rank (NEET), a number",
           "role": [(r"^s(l)?(#)?no$", "sno"), (r"^(neet2026rollno|rollno|nameofcandidate|name|choiceno|willingness)$", None),
                    (r"^pwd\*?status$", "sub"),
                    (r"^cat$", "ccat"), (r"^(courseallotted|nameofcourse)$", "course"), (r"^nameofinstitute$", "inst"), (r"^institutestate$", "istate"),
                    (r"^type$", "acat"), (r"^marks(obtained)?$", "score"), (r"^allindiarank$", "rank"), (r"^admissionstatus$", "status"),
                    (r"^college/?state$", "u_istate"), (r"^upgradationstatus$", "u_status")]},
}
CFG["ml"] = {"state": "Meghalaya", "slug": "meghalaya", "auth": "DHS (ME&R) Meghalaya", "rank_kind": "AIR", "lists": [], "scanned": {}, "role": [],
             "rank_desc": "NEET ALL INDIA RANK, a number",
             "scan_lists": [(f"ml_2026_{r}", r, f"allotment-2026-{f}.pdf", f"Result of {t} counselling, MBBS/BDS state quota (scan)",
                             f"Meghalaya {t} counselling result (Director of Health Services, ME&R). The college and the seat group (e.g. "
                             "'State Quota - Unreserved Seats', 'ST', 'Management') are named in the title above each list: give that college "
                             "as inst and that seat group as acat on every row under it; course MBBS unless the title says BDS.")
                            for r, f, t in (("R1", "r1", "first round"), ("R2", "r2", "second round"), ("R3", "r3", "third round"),
                                            ("STRAY", "stray", "stray vacancy round"))]}
CFG["mn"] = {"state": "Manipur", "slug": "manipur", "auth": "DHS Manipur (Manipur Medical e-Counselling)", "rank_kind": "AIR", "lists": [],
             # the lists print short names; the Round 1 seat matrix (ep_seat-matrix-2026-r1.pdf) uses the same ones ("RDC, Guwahati")
             "inst_names": {"RIMS": "Regional Institute of Medical Sciences, Imphal",
                            "JNIMS": "Jawaharlal Nehru Institute of Medical Sciences, Imphal",
                            "SAHS": "Shija Academy of Health Sciences, Langol",
                            "SHIJA ACADEMY OF HEALTH SCIENCES, LANGOL": "Shija Academy of Health Sciences, Langol",
                            "CMC": "Churachandpur Medical College, Churachandpur",
                            "RDC": "Regional Dental College, Guwahati"},
             "version_note": "; category = the candidate's own category (the lists print no seat category)",
             "scanned": {}, "role": [], "rank_desc": "NEET UG 2026 All India Rank (the 'NEET UG All India Rank' column), a number",
             "scan_lists": [(f"mn_2026_{r}_{q.upper()}", r, f"allotment-2026-{f}-{q}.pdf", f"{t} allotment, {w} (scan)",
                             (f"Manipur medical e-counselling 2026, {t}, state government quota seats. The column 'Alloted Institution and "
                              "Course' holds the college and the course: put the college in inst and the course (MBBS / BDS / BASLP) in "
                              "course. acat = the Category column as printed.") if q == "govt" else
                             (f"Manipur medical e-counselling 2026, {t}, {w}. These seats are all at Shija Academy of Health Sciences "
                              "(SAHS), Langol, Imphal, the state's only private medical college (named in the Round 1 list's title): give "
                              f"inst 'Shija Academy of Health Sciences, Langol', course 'MBBS', acat '{w.split()[0].title()}' on every row."))
                            for r, f, t in (("R1", "r1", "first round"), ("R2", "r2", "second round"), ("R3", "r3", "third round"),
                                            ("STRAY", "stray", "stray vacancy round"))
                            for q, w in (("govt", "state government quota"), ("mgmt", "management quota"), ("nri", "NRI quota"))
                            if (Path(__file__).parent / "data" / "mn" / "mirror" / f"ep_allotment-2026-{f}-{q}.pdf").exists()]}
MMC, DHS = "https://manipurmc.mn.gov.in/media/", "https://manipurhealthdirectorate.mn.gov.in/uploads/news/"
_GOV = ("Manipur medical e-counselling {s}, {r}: candidates allotted in State Government quota seats. The candidate's category "
        "and the seat category are printed in separate columns: keep them apart.")
_SAHS = ("Manipur medical e-counselling 2025-26, {r}: candidates allotted in the {q} quota MBBS seats at Shija Academy of Health "
         "Sciences (SAHS), Langol.")
_AIR = {"rank": "All India Rank (NEET UG), a number"}
_SEAT = {"inst": "the college in the 'Seat allotted' cell ('MBBS-RIMS', 'RIMS MBBS' -> 'RIMS')",
         "course": "the course in the 'Seat allotted' cell (MBBS, BDS, BASLP or BPT)",
         "ccat": "Category (the candidate's own), as printed", "acat": "Seat Category, as printed (e.g. UR, ST, SC, OBC-M)"}
_SUB = {"sub": "Special Category ('Special Cat.') as printed (e.g. PWD, Defence, Sports); null if empty or '-'"}
_V25 = ("; category = the seat category as printed (a holder of a special category - PWD, Defence, Sports - kept apart: 'UR (PWD)');"
        " the list holds the seats given in its own round")
_R3 = "2025/10/24/Notification_of_the_results_of_allotment_for_3rd_round_Manipur_Medical_eCounselling_001.pdf"
_SS = "2025/12/27/Notification_of_the_allotment_results_of_the_Special_Stray_round_of_Manipur_Medical_eCounselling_2025.pdf"
_MG = {"inst": "SAHS", "course": "MBBS", "acat": "Management"}
CFG["mn"].update({
    "site": "https://manipurmc.mn.gov.in/",
    "inst_state": {"Regional Dental College, Guwahati": "Assam"},
    "year_why": {2024: ("DHS Manipur held the 2024 MBBS/BDS counselling in person (JNIMS auditorium and DHS Lamphelpat: notifications of "
                        "22-08, 13-09 and 15-10-2024) and published only notices, merit lists and vacant-seat tables, no allotment "
                        "list; no 2024 stray round was held (no vacant seats: notification of 29-10-2024).",
                        "http://manipurhealthdirectorate.mn.gov.in/page/92")},
    "missing": {"2025 R2-MGMT": ("No Round 2 list for SAHS's Management quota seats on either DHS site (the Round 2 allotment notice "
                                 "of 25-09-2025 covers State Government quota seats only).", "https://manipurmc.mn.gov.in/")},
    "official": [
        {"id": "mn_2025_R1_GOVT", "year": 2025, "round": "R1", "file": "pdf25/1755248850.pdf", "order": "merit", "version_note": _V25,
         "url": MMC + quote("1755248850_Notification of the list of candidates allotted in State Government quota seats for Manipur "
                            "Medical Counselling 2025-26.pdf"),
         "title": "1st round, candidates allotted in State Government quota seats (notification of 15-08-2025, Annexure A)",
         # the candidate's own category is not kept (the seat category is used): pdfplumber reads 2 of its 374 cells with a stray letter
         "role": [(r"^staterank$", "sno"), (r"^allindiarank$", "rank"), (r"^(neetug2025rollno|fullname|category)$", None),
                  (r"^specialcategory$", "sub"), (r"^seatcategory$", "acat"), (r"^seatname$", "seat")]},
        {"id": "mn_2025_R1_MGMT", "year": 2025, "round": "R1", "file": "pdf25/1756002168.pdf", "pages": [2, 3], "order": "merit",
         "url": MMC + quote("1756002168_Notification of the list of allotted candidates for SAHS_001.pdf"), "fixed": _MG,
         "title": "1st round, Management quota MBBS seats at SAHS, Langol (notification of 22-08-2025, Annexure A; scan)",
         "hint": _SAHS.format(r="1st round", q="Management"),
         "cols": {"sno": "the 'Management quota State Rank' (first column), a number", **_AIR}},
        {"id": "mn_2025_R1_NRI", "year": 2025, "round": "R1", "file": "pdf25/1756002168.pdf", "pages": [4], "order": "merit",
         "url": MMC + quote("1756002168_Notification of the list of allotted candidates for SAHS_001.pdf"), "fixed": {**_MG, "acat": "NRI"},
         "title": "1st round, NRI quota MBBS seats at SAHS, Langol (notification of 22-08-2025, Annexure B; scan)",
         "hint": _SAHS.format(r="1st round", q="NRI"), "cols": {"sno": "the 'NRI quota State Rank' (first column), a number", **_AIR}},
        {"id": "mn_2025_R2_GOVT", "year": 2025, "round": "R2", "file": "pdf25/1758809590.pdf", "pages": [2, 3, 4], "order": "merit",
         "url": MMC + quote("1758809590_Notification of the list of candidates allotted in State Government quota seats for  the 2nd "
                            "Round of Manipur Medical e-Counselling 2025.pdf"), "version_note": _V25,
         "title": "2nd round, candidates allotted in State Government quota seats (notification of 25-09-2025, Annexure A; scan)",
         "hint": _GOV.format(s="2025-26", r="2nd round"), "cols": {"sno": "State Rank (first column), a number", **_AIR, **_SEAT, **_SUB}},
        {"id": "mn_2025_R3_GOVT", "year": 2025, "round": "R3", "file": "dhs/" + _R3.replace("/", "_"), "pages": [2, 3],
         "url": DHS + _R3, "version_note": _V25,
         "title": "3rd round, candidates allotted in State Government quota seats (notification of 24-10-2025, Annexure A; scan)",
         "hint": _GOV.format(s="2025-26", r="3rd round"), "cols": {"sno": "Sl. No. (first column), a number", **_AIR, **_SEAT, **_SUB}},
        {"id": "mn_2025_R3_MGMT", "year": 2025, "round": "R3", "file": "dhs/" + _R3.replace("/", "_"), "pages": [4], "order": "merit",
         "url": DHS + _R3, "fixed": _MG, "hint": _SAHS.format(r="3rd round", q="Management"),
         "title": "3rd round, Management quota MBBS seats at SAHS, Langol (notification of 24-10-2025, Annexure B; scan)",
         "cols": {"sno": "Management Rank (first column), a number", **_AIR}},
        {"id": "mn_2025_STRAY_GOVT", "year": 2025, "round": "STRAY", "file": "pdf25/1763534996.pdf", "pages": [2], "version_note": _V25,
         "url": MMC + quote("1763534996_Notification of the allotment results for the Stray vacancy round of eCounselling 2025.pdf"),
         "title": "stray vacancy round, State Government quota seats (notification of 19-11-2025, Annexure A; scan)",
         "hint": _GOV.format(s="2025-26", r="stray vacancy round"), "cols": {"sno": "Sl. No. (first column), a number", **_AIR, **_SEAT}},
        {"id": "mn_2025_STRAY_MGMT", "year": 2025, "round": "STRAY", "file": "pdf25/1763534996.pdf", "pages": [3], "fixed": _MG,
         "url": MMC + quote("1763534996_Notification of the allotment results for the Stray vacancy round of eCounselling 2025.pdf"),
         "title": "stray vacancy round, Management quota MBBS seats at SAHS, Langol (notification of 19-11-2025, Annexure B; scan)",
         "hint": _SAHS.format(r="stray vacancy round", q="Management"), "cols": {"sno": "Sl. No. (first column), a number", **_AIR}},
        {"id": "mn_2025_SSTRAY_GOVT", "year": 2025, "round": "SPECIAL_STRAY", "file": "dhs/" + _SS.replace("/", "_"), "pages": [2],
         "url": DHS + _SS, "version_note": _V25,
         "title": "special stray round, State Government quota seats (notification of 27-12-2025, Annexure A; scan)",
         "hint": _GOV.format(s="2025-26", r="special stray round"), "cols": {"sno": "Sl. No. (first column), a number", **_AIR, **_SEAT}},
        {"id": "mn_2025_SSTRAY_MGMT", "year": 2025, "round": "SPECIAL_STRAY", "file": "dhs/" + _SS.replace("/", "_"), "pages": [3],
         "url": DHS + _SS, "fixed": _MG, "hint": _SAHS.format(r="special stray round", q="Management"),
         "title": "special stray round, Management quota MBBS seats at SAHS, Langol (notification of 27-12-2025, Annexure B; scan)",
         "cols": {"sno": "Sl. No. (first column), a number", **_AIR}},
        {"id": "mn_2025_SSTRAY2_GOVT", "year": 2025, "round": "SPECIAL_STRAY_2", "file": "pdf25/1767886904.pdf", "pages": [2],
         "order": "merit", "version_note": _V25,
         "url": MMC + quote("1767886904_Notification for allotment results of the 2nd Special Stray round of eCounselling 2025-26.pdf"),
         "title": "2nd special stray round, BDS State Government quota seat (notification of 08-01-2026, Annexure; scan)",
         "hint": _GOV.format(s="2025-26", r="2nd special stray round"),
         "cols": {"sno": "State rank for 2nd Special Stray Round (first column), a number", **_AIR, **_SEAT}},
        {"id": "mn_2026_SSTRAY_GOVT", "year": 2026, "round": "SPECIAL_STRAY", "pages": [2], "turn": -90, "acat_from": "ccat",
         "file": "dhs/2026_11_13_NEETUG_2026_Special_Stray_Vacancy_Round_Allotment_List.pdf",
         "url": DHS + "2026/11/13/NEETUG_2026_Special_Stray_Vacancy_Round_Allotment_List.pdf",
         "title": "special stray vacancy round (Round-5), BDS State Government quota seats (DME notification of 13-11-2026, Annexure A; scan)",
         "hint": "Manipur medical e-counselling 2026-27, special stray vacancy round (Round-5): candidates allotted in BDS seats "
                 "under the State Government quota.",
         "cols": {"sno": "S. No. (first column), a number", "rank": "NEET UG 2026 All India Rank, a number",
                  "ccat": "Category, as printed", "inst": "the college in the 'Allotted Institute' cell ('RIMS_BDS' -> 'RIMS')",
                  "course": "the course in the 'Allotted Institute' cell ('RIMS_BDS' -> 'BDS')"}}]})
_SQ = {"sno": "Sl. No., a number (it restarts at 1 in each section and in each waiting list)", "rank": "NEET Rank, a number",
       "score": "NEET Score, a number",
       "inst": "Name of Institution without the state it ends with (e.g. 'NEIGRIHMS, Shillong'); null when the cell is '-', "
               "empty or says 'College Allotted under ... Category'",
       "istate": "the state the Name of Institution ends with (e.g. 'Meghalaya', 'Uttar Pradesh'); null if none",
       "course": "the course in the heading of the row's section ('MBBS: ... Category' -> 'MBBS'); null if no heading on this page",
       "acat": "the category in the heading of the row's section ('MBBS: Khasi & Jaintia Category' -> 'Khasi & Jaintia'); null if no "
               "heading on this page",
       "status": "'waiting list' for a row under a WAITING LIST heading, else null"}
_SQH = ("Meghalaya DME, academic session 2026-27: candidates selected for the MBBS / BDS seats allotted to the State of Meghalaya "
        "(Central Pool seats in colleges across India, NEIGRIHMS and Shillong Medical College), {w}. The list is in sections headed "
        "'MBBS: <category> Category' or 'BDS: <category> Category', each followed by a WAITING LIST whose rows hold no seat of that "
        "section; a page may begin inside the section (or waiting list) of the page before, without its heading.")
_MLN = "https://meghealth.gov.in/news/"
CFG["ml"].update({
    "site": "https://meghealth.gov.in/news.html",
    "inst_keep": True,  # institution names as printed (NEIGRIHMS, GSVM)
    # re-counselling list: names cut at a page foot (the rest, "Imphal, Manipur" / "Lehariasarai, Bihar", tops the next page);
    # the BDS sections print dental colleges without their state
    "inst_alias": {"REGIONAL INSTITUTE OF MEDICAL SCIENCES": ("Regional Institute of Medical Sciences, Imphal", "Manipur"),
                   "DARBHANGA MEDICAL COLLEGE,": ("Darbhanga Medical College, Lehariasarai", "Bihar"),
                   "DR. V.M. MEDICAL COLLEGE, SOLAPUR": ("Dr. V.M. Medical College, Solapur", "Maharashtra"),
                   "REGIONAL DENTAL COLLEGE, GUWAHATI": ("Regional Dental College, Guwahati", "Assam"),
                   "DENTAL COLLEGE, REGIONAL INSTITUTE OF MEDICAL SCIENCES, IMPHAL":
                       ("Dental College, Regional Institute of Medical Sciences, Imphal", "Manipur")},
    "year_why": {y: ("DME Meghalaya's {s} MBBS / BDS lists (PA Sangma International Medical College's rounds, Shillong Medical College, "
                     "the Central Pool seats allotted to the state) print each candidate's NEET marks only, no NEET rank: kept "
                     "(data/ml/dhs), not used, as Witcircle's cut-offs are ranks.".format(s=f"{y}-{(y + 1) % 100}"),
                     "https://meghealth.gov.in/news.html") for y in (2024, 2025)},
    "official": [
        {"id": "ml_2026_SQ_R1", "year": 2026, "round": "SQ-R1", "file": "dhs/2026-09-11-DHSMER-150-MBBS-Admission2026-27-5607.pdf",
         "url": _MLN + "2026-09-11-DHSMER-150-MBBS-Admission2026-27-5607.pdf", "case": "title", "carry_keys": ("acat", "course"),
         "round_name": "State quota seats (Central Pool, NEIGRIHMS, Shillong Medical College): selection list",
         "title": "selected candidates for the MBBS / BDS seats allotted to the State (notification No. 5607 of 11-09-2026; scan)",
         "hint": _SQH.format(w="selection list of 11-09-2026"), "cols": _SQ,
         "version_note": "; seats allotted to the State of Meghalaya (Central Pool seats in other states' colleges, NEIGRIHMS, "
                         "Shillong Medical College); category = the list's section"},
        {"id": "ml_2026_SQ_RECOUNSEL", "year": 2026, "round": "SQ-RECOUNSELLING", "case": "title", "carry_keys": ("acat", "course"),
         # BDS Garo: serial 4 (313, rank 545001) is printed below serial 3 (312, rank 548305), both Dental College, RIMS Imphal
         "allow": [(10, 4)],
         "file": "dhs/DHSMER-150-MBBS-Admission-2026-27-6101-EligibleCandidates-Recounselling-MBBS-BDS-courses.pdf",
         "url": _MLN + quote("DHSMER-150-MBBS-Admission-2026-27-6101-EligibleCandidates-Recounselling-MBBS-BDS-courses.pdf"),
         "round_name": "State quota seats (Central Pool, NEIGRIHMS, Shillong Medical College): after re-counselling (16-09-2026)",
         "title": "candidates and their institutions after re-counselling of 16-09-2026, MBBS (Central Pool and Shillong Medical "
                  "College seats) and BDS under State Quota (notification No. 6101 of 17-09-2026; scan)",
         "hint": _SQH.format(w="list after re-counselling of 16-09-2026"), "cols": _SQ,
         "version_note": "; seats allotted to the State of Meghalaya (Central Pool seats in other states' colleges, NEIGRIHMS, "
                         "Shillong Medical College), the whole list again after re-counselling; category = the list's section"}]})
_TRS = "https://cdnbbsr.s3waas.gov.in/s337e3ca9768a106f686626a07db6facff/uploads/"
# the official files' own columns: the seat category (with its sub-category) is the allotted one; the candidate's own sub-category
# is not kept (as in 2026); the stray list prints the allotted sub-category apart ("Allotted Sub-category")
_TR_ROLE = [(r"^(candidates?subcate|subcategory)", None), (r"^allottedsubcategory$", "sub"), (r"^s[lr]no$", "sno"),
            (r"^neetobtainedmarks$", "score"), (r"^candidatecategory$", "ccat"), (r"^allot(ted|ment)status$", "status")] + CFG["tr"]["role"]
CFG["tr"].update({
    "site": "https://trmcc.admissions.nic.in/archive-ug/",
    "official": [{"id": f"tr_2025_{r}", "year": 2025, "round": r, "file": f"pdf/{f.replace('/', '_')}", "url": _TRS + f, "role": _TR_ROLE,
                  "case": "upper", "title": t} for r, f, t in (
        ("R1", "2025/08/202508181490918277.pdf", "Provisional allotment, Round 1 (18-08-2025)"),
        ("R2", "2025/09/202509231266766564.pdf", "Provisional allotment, Round 2 (23-09-2025): seats retained, upgraded, fresh"),
        ("R3", "2025/11/202511031860237668.pdf", "Provisional allotment, Round 3: every candidate holding a seat after the round"),
        ("SPECIAL_3", "2025/11/202511161123819543.pdf", "Provisional allotment result of Special Round-3 (16-11-2025): every "
                                                       "candidate from Round 1 to Special Round-3"),
        ("STRAY", "2025/11/202511251833508384.pdf", "Provisional allotment of the stray vacancy round (25-11-2025; its waiting "
                                                    "list holds no seat)"))]})
for _e in CFG["tr"]["official"]:
    if _e["round"] == "STRAY":
        _e["one_word"] = ("acat",)
# 2024: DME Tripura's own site (dme.tripura.gov.in, no answer from this server): the Internet Archive's copies of its files
_TRD = "https://dme.tripura.gov.in/sites/default/files/"
_TR_COLLEGES = [  # (pattern on the name without spaces / punctuation, college): every year's spelling, one code each
    (r"agartalagovernmentmedicalcollege|^agmc", "Agartala Government Medical College, Agartala, Tripura"),
    (r"tripuramedicalcollege", "Tripura Medical College & Dr. Bram Teaching Hospital, Hapania, Agartala"),
    (r"santiniketan", "Tripura Santiniketan Medical College"),
    (r"agartalagovernmentdentalcollege", "Agartala Government Dental College, Agartala"),
    (r"regionalinstituteofmedicalscience", "Regional Institute Of Medical Sciences, Imphal, Manipur"),
    (r"regionaldentalcollege", "Regional Dental College, Guwahati"),
    (r"kgdentalcollege", "Kg Dental College, Lucknow, Uttar Pradesh")]


def tr_college(name, course):
    """One name per college however a list prints it (2024's cells wrap inside words: "Governm ent")."""
    k = re.sub(r"[^a-z0-9]", "", (name or "").lower())
    return next(((n, "") for p, n in _TR_COLLEGES if re.search(p, k)), None)


def tr_kind(name):
    """2024's lists name two seat kinds in the institute cell: Santiniketan's seats at the Government Medical College fee,
    and seats for candidates of other states' domicile; kept as a category suffix (2025-26 lists do not split them)."""
    k = re.sub(r"[^a-z0-9]", "", (name or "").lower())
    return "NON-DOMICILE" if "allotherthantripurastatedomicile" in k else "GOVT-FEE" if "feerateofgovernmentmedical" in k else ""


def tr_category(s):
    s = re.sub(r"PERSONS\s*WITH\s*DISABILITIE\s*S", "PWD", re.sub(r"EX-\s*SERVICEMA\s*N", "EX-SERVICEMAN", s.upper()))
    return re.sub(r"[\s()-]+", "-", re.sub(r"\(\s*NONE\s*\)", "", s)).strip("-")  # "Ur Pwd" = "UR-PWD"


CFG["tr"].update({"college": tr_college, "inst_kind": tr_kind, "cat_norm": tr_category,
                  "inst_state": {"Regional Institute Of Medical Sciences, Imphal, Manipur": "Manipur",
                                 "Regional Dental College, Guwahati": "Assam", "Kg Dental College, Lucknow, Uttar Pradesh": "Uttar Pradesh"}})
_TR_ROLE24 = [(r"^meritrank$", "sno"), (r"^(username|choicenumber)$", None), (r"^allottedbranch$", "course"),
              (r"^status$", "status")] + _TR_ROLE
CFG["tr"]["official"] += [
    {"id": f"tr_2024_{r}", "year": 2024, "round": r, "file": f"wb/{f}", "role": _TR_ROLE24, "case": "upper", "order": "merit",
     "url": f"http://web.archive.org/web/{ts}/{_TRD}{quote(p)}", "via": "Internet Archive copy of DME Tripura's file", "title": t,
     "version_note": "; category = the allotted category (and sub-category); the 2024 lists name Tripura Santiniketan's seats at "
                     "the Government Medical College fee and the seats for other states' domicile apart (suffix GOVT-FEE / "
                     "NON-DOMICILE): the 2025-26 lists do not"}
    for r, f, ts, p, t in (
        ("R1", "tr24_r1.pdf", "20250630082633", "2024-08/Provisional Allotment of Round-1 of Tripura State NEET UG 2024 Counselling.pdf",
         "Provisional allotment, Round 1 (29-08-2024)"),
        ("R2", "tr24_r2.pdf", "20241005064913", "2024-09/Provisional Allotment of Round-2 of Tripura State NEET UG 2024 Counselling.pdf",
         "Provisional allotment, Round 2 (26-09-2024): the round's new seats and upgrades"),
        ("STRAY", "tr24_stray.pdf", "20241211124536",
         "2024-11/Provisional Allotment of Stray Vacancy Round of Tripura State NEET UG 2024 Counselling..pdf",
         "Provisional allotment, stray vacancy round (02-11-2024)"))]
for _e in CFG["tr"]["official"]:
    if _e["round"] == "SPECIAL_3":
        _e["round_name"] = "Special Round-3 (all candidates, Round 1 to Special Round-3)"
_JK_NAMES = {  # J&K's colleges as its 2026 lists name them; the 2024 lists print the code only ("GMC-SGR")
    "GMC-SGR": "GOVERNMENT MEDICAL COLLEGE, SRINAGAR (GMC-SGR)", "GMC-JMU": "GOVERNMENT MEDICAL COLLEGE, JAMMU (GMC-JMU)",
    "SKIMSMC-SGR": "SKIMS MEDICAL COLLEGE, SRINAGAR (SKIMSMC-SGR)",
    "GMC-ANANTNAG": "GOVERNMENT MEDICAL COLLEGE ANANTNAG, (GMC-ANANTNAG)", "GMC-BARAMULLA": "GOVERNMENT MEDICAL COLLEGE BARAMULLA, (GMC-BARAMULLA)",
    "GMC-DODA": "GOVERNMENT MEDICAL COLLEGE DODA, (GMC-DODA)", "GMC-HANDWARA": "GOVERNMENT MEDICAL COLLEGE, HANDWARA (GMC-HANDWARA)",
    "GMC-KATHUA": "GOVERNMENT MEDICAL COLLEGE KATHUA, (GMC-KATHUA)", "GMC-RAJOURI": "GOVERNMENT MEDICAL COLLEGE RAJOURI, (GMC-RAJOURI)",
    "GMC-UDHAMPUR": "GOVERNMENT MEDICAL COLLEGE, UDHAMPUR (GMC-UDHAMPUR)", "ASCOMS-JMU": "ASCOMS, SIDHRA, JAMMU (ASCOMS-JMU)",
    "GDC-SGR": "GOVERNMENT DENTAL COLLEGE, SRINAGAR (GDC-SGR)",
    "GDC-JMU": "GOVERNMENT INDIRA GANDHI DENTAL COLLEGE, JAMMU (GDC-JMU)",
    "SMVD-KATRA": "SHRI MATA VAISHNO DEVI INSTITUTE OF MEDICAL EXCELLENCE, KAKRYAL, KATRA (SMVDIME)"}
_JK_ALIAS = {"GMC-SRINAGAR": "GMC-SGR", "GMC-JAMMU": "GMC-JMU", "SKIMSMC-SRINAGAR": "SKIMSMC-SGR", "GDC-SRINAGAR": "GDC-SGR",
             "GDC-JAMMU": "GDC-JMU", "ASCOMS-JAMMU": "ASCOMS-JMU", "SMVDIME": "SMVD-KATRA"}  # the 2025 lists' codes


def jk_college(name, course):
    """One name per J&K college, by the code in its name ("... (GMC-SGR)") or printed alone ("GMC-SGR", "Ascoms-Jmu")."""
    m = re.search(r"\(([^()]+)\)\s*$", name or "")
    code = re.sub(r"\s+", "", (m.group(1) if m else name or "")).upper()
    code = _JK_ALIAS.get(code, code)
    return (_JK_NAMES[code], "") if code in _JK_NAMES else None  # no state: the college codes of the 2026 builds kept


def jk_category(s):
    """J&K's seat categories in its 2026 lists' form: upper case ("Om" read from a picture = "OM"); the 2024 lists'
    "ST-II", "ST-I", "ALC/IB", "OM/SP" = 2026's "ST2", "ST1", "ALC", "OM-SP"."""
    s = re.sub(r"\s*&\s*", "&", re.sub(r"\s+", " ", (s or "").upper()).strip()).replace("ALC/IB", "ALC")  # "P & B" = "P&B"
    s = re.sub(r"^ST-I\b", "ST1", re.sub(r"^ST-II\b", "ST2", s)).replace("/", "-")
    return re.sub(r"-PWD-([A-Z])$", r"-PWD (\1)", s)  # 2025's "OM-PWD-L" = 2026's "OM-PWD (L)"


_JKW = "http://web.archive.org/web/{t}id_/https://{w}jkbopee.gov.in/Pdf/Downloader.ashx?nid={n}&type=n"
_JK_ROLE = CFG["jk"]["role"] + [(r"^subcat$", None), (r"^nrank$", "air"), (r"^nscore$", "score")]
CFG["jk"].update({
    "site": "https://jkbopee.gov.in/", "college": jk_college, "cat_norm": jk_category,
    "year_why": {2025: ("JKBOPEE's own site does not answer from this server; the Internet Archive keeps its 2024 notifications "
                        "but no capture of its site after April 2025, so no 2025 MBBS/BDS selection list was found.",
                        "https://jkbopee.gov.in/")},
    "official": [dict(e, year=2024, file=f"wb/nid{e['nid']}.pdf", url=_JKW.format(t=e["t"], w=e["w"], n=e["nid"]),
                      via="Internet Archive copy of JKBOPEE's file", role=_JK_ROLE, case="upper") for e in [
        {"id": "jk_2024_R1", "round": "R1", "nid": 16318, "t": "20240903121714", "w": "www.",
         "title": "Provisional selection list of candidates of the UT of J&K / Ladakh for MBBS/BDS courses 2024 (UG-NN-93, 03-09-2024)"},
        {"id": "jk_2024_R2", "round": "R2", "nid": 16357, "t": "20241102135159", "w": "www.",
         "title": "Provisional selection list after the second round (upgraded / allotted), MBBS/BDS/DDM/DDH 2024",
         # the Board's corrigendum of 16-09-2024 (nid 16358): serial 87, UT rank 1502, upgraded to GMC-Doda, not GMC-Handwara
         "fix": [{"sno": 87, "rank": 1502, "set": {"u_inst": "GMC-Doda"}, "doc": "jk_2024_R2_CORR", "file": "wb/nid16358.pdf",
                  "url": _JKW.format(t="20241102135357", w="www.", n=16358),
                  "name": "JKBOPEE: corrigendum of 16-09-2024 to notification 109-BOPEE of 2024 (second round list)"}]},
        {"id": "jk_2024_R3", "round": "R3", "nid": 16467, "t": "20250425232241", "w": "www.",
         "title": "Provisional selection list, candidates upgraded / allotted in the 3rd / mop-up round, MBBS/BDS 2024"},
        {"id": "jk_2024_SSTRAY", "round": "SPECIAL_STRAY", "nid": 16490, "t": "20250413105518", "w": "",
         "title": "Provisional selection list, candidates allotted / upgraded in the special stray vacancy round, MBBS/BDS 2024"},
        {"id": "jk_2024_SSTRAY_BDS", "round": "SPECIAL_STRAY_2", "nid": 16543, "t": "20250412205301", "w": "",
         "round_name": "Special stray vacancy round, BDS / DDH / DDM (December 2024)",
         "title": "Provisional selection list, candidates allotted in the special stray vacancy round for BDS/DDM/DDH 2024"}]]})
# 2025: JKBOPEE's own site does not answer and the Internet Archive kept none of its 2025 files; copies of its files on other
# sites, used for this state only (owner's rule): the list's own letterhead, notification number and signature checked
_JK_ROLE25 = [(r"^scat$", None), (r"^u/?adis(c)?ipline$", "u_course")] + _JK_ROLE
CFG["jk"]["official"].append(
    {"id": "jk_2025_R3", "year": 2025, "round": "R3", "file": "copies/ef_2025_R3.pdf", "role": _JK_ROLE25, "case": "upper",
     "url": "https://www.edufever.com/wp-content/uploads/2022/09/Jammu-and-Kashmir-NEET-Seat-Allotment-2025-Round-3.pdf",
     "via": "copy of JKBOPEE's file on edufever.com (unofficial host)",
     "title": "Provisional selection list after the 3rd round of online counselling, MBBS/BDS 2025 (notification 157-BOPEE of "
              "2025, 25-10-2025)",
     "version_note": "; JKBOPEE's own file, copy kept by edufever.com (JKBOPEE's site does not answer); its corrigendum (notification "
                     "of late October 2025) was not found and is not applied"})
CFG["jk"]["missing"] = {
    "2025 R1": ("JKBOPEE withdrew its first Round 1 list (100-BOPEE, 18-08-2025: 'kept on hold', then withdrawn ab initio for an "
                "error in horizontal reservation) and issued a revised list (101-BOPEE, 20-08-2025); only the withdrawn list was "
                "found (a copy, kept unused): the revised one is not reachable.", "https://www.jkbopee.gov.in/Notifications.aspx"),
    "2025 R2": ("Round 2's final list (137-BOPEE, 22-09-2025) replaced the list of the day before (135-BOPEE, 21-09-2025); only "
                "the replaced list was found (a copy, kept unused).", "https://www.jkbopee.gov.in/Notifications.aspx"),
    "2025 MOPUP": ("The mop-up round list (170-BOPEE, 18-11-2025) is not reachable: JKBOPEE's site does not answer, no copy found.",
                   "https://www.jkbopee.gov.in/Notifications.aspx"),
    "2025 STRAY": ("The MBBS stray round / BDS special stray round list (216-BOPEE, 22-12-2025) and the BDS special stray rounds 2 "
                   "and 3 (02-01 and 09-01-2026) are not reachable: no copy found.", "https://www.jkbopee.gov.in/Notifications.aspx")}
_AR_COLLEGES = [  # (pattern on the name without spaces / punctuation, course or None, college, its state)
    (r"tomoriba|trihms", None, "Tomo Riba Institute of Health and Medical Sciences (TRIHMS), Naharlagun", "Arunachal Pradesh"),
    (r"^(rims|regionalinstituteofmedicalscience|imphal)", None, "Regional Institute of Medical Sciences (RIMS), Imphal", "Manipur"),
    (r"agartala", "MBBS", "Agartala Government Medical College", "Tripura"),
    (r"jnm|jawaharlalnehru|^raipur$", "MBBS", "Pt. J.N.M. Medical College, Raipur", "Chhattisgarh"),
    (r"lakhiram|^raigarh$", "MBBS", "Late Shri Lakhiram Agarwal Memorial Govt. Medical College, Raigarh", "Chhattisgarh"),
    (r"ahmed|^kolkata$", "BDS", "Dr. R. Ahmed Dental College, Kolkata", "West Bengal"),
    (r"g(ov(ernmen)?t|ovt)dentalcollege.*raipur|^chhatt?isgarh$", "BDS", "Government Dental College, Raipur", "Chhattisgarh"),
    (r"kgdental|^lucknow$", "BDS", "KG Dental College, Lucknow", "Uttar Pradesh"),
    (r"regionaldental|^rdc|^guwa?hati$|guwhati", "BDS", "Regional Dental College, Guwahati", "Assam")]


def ar_college(name, course):
    """Arunachal's lists print a college in full, short ("RIMS", "TRIHMS") or by its town only ("Raigarh", "Lucknow"): each
    town / short name stands for the only college of that course among the seats the state fills (checked: ar_dhte.py)."""
    k = re.sub(r"[^a-z0-9]", "", (name or "").lower())
    return next(((n, s) for p, cs, n, s in _AR_COLLEGES if (cs is None or cs == course) and re.search(p, k)), None)


def ar_category(r):
    """Category-I = APST, Category-II = Non-APST (information brochure 2025, 4: categories of candidates); a PWD seat apart."""
    c = re.sub(r"[^A-Z]", "", r["ccat"].upper())
    c = {"CATI": "APST", "CATEGORYI": "APST", "APST": "APST", "CATII": "NON-APST", "CATEGORYII": "NON-APST", "NONAPST": "NON-APST"}.get(c, r["ccat"])
    return c + (" (PWD)" if r["acat"].upper() == "PWD" or r["sub"].strip().upper() in ("PWD", "PWD*", "YES") else "")


_D24, _D25, _D26 = (f"https://apdhte.nic.in/JEE/JEE_{y}/" for y in (24, 25, 26))
_ARH = ("DHTE Arunachal Pradesh (Itanagar), allotment of PCB group seats (MBBS, BDS, nursing, agriculture ...) for "
        "Arunachal's state quota, {w}.")
CFG["ar"].update({
    "site": "https://apdhte.nic.in/JEE_dhe_26.htm", "inst_keep": True, "college": ar_college, "cat_rule": ar_category,
    "version_note": "; category = Category-I (APST) / Category-II (Non-APST), a PWD seat apart",
    "official": [dict(e, reader="ar_dhte", case="keep") for e in [
        {"id": "ar_2024_R1_C1", "year": 2024, "round": "R1", "file": "dhte/24/R-1_Cat-I Allotment.pdf", "cat": "APST",
         "title": "1st round allotment, Category-I (APST)", "layout": ["sno", None, None, "ccat", "score", "rank", "course", "inst"]},
        {"id": "ar_2024_R1_C2", "year": 2024, "round": "R1", "file": "dhte/24/R-1_Cat-II Allotment.pdf", "cat": "NON-APST",
         "title": "1st round allotment, Category-II (Non-APST)", "layout": ["sno", None, None, "ccat", "score", "rank", "course", "inst"]},
        {"id": "ar_2024_R2_C1", "year": 2024, "round": "R2", "file": "dhte/24/R2_Cat_I_Allotment.pdf", "cat": "APST",
         "title": "2nd round allotment (seats held after the round: retained, upgraded, new), Category-I (APST)",
         "layout": ["sno", None, None, "ccat", "score", "rank", None, "course", "inst", "status"]},
        {"id": "ar_2024_R2_C2", "year": 2024, "round": "R2", "file": "dhte/24/R2_Cat_II_Allotment.pdf", "cat": "NON-APST",
         "title": "2nd round allotment (seats held after the round), Category-II (Non-APST)",
         "layout": ["sno", None, None, "ccat", "score", "rank", None, "course", "inst", "status"]},
        {"id": "ar_2024_SPOT", "year": 2024, "round": "SPOT", "file": "dhte/24/Spot_Roun_Allotment_19-09-2024.pdf",
         "title": "spot round allotment of 19-09-2024 (scan)", "hint": _ARH.format(w="spot round counselling of 19-09-2024") +
         " The list is in sections headed 'Category -I' and 'Category -II'; a page may continue the section of the page before.",
         "cols": {"sno": "Sl# No# (first column) exactly as printed, e.g. '108' or '182(A)'", "rank": "All India Rank, a number",
                  "ccat": "the section heading the row stands under: 'Category-I' or 'Category-II'",
                  "course": "Course allotted, as printed", "inst": "Name of College, as printed"}},
        {"id": "ar_2024_SPECIAL", "year": 2024, "round": "SPECIAL", "file": "dhte/24/Special Round Counselling Allotment.pdf",
         "title": "special round allotment, counselling of 30-09-2024 (scan)",
         "hint": _ARH.format(w="special round counselling held on 30-09-2024") + " The list is in sections headed "
         "'Category - I' and 'Category - II'. 'W/L-1', 'W/L-2' ... in the college column is a waiting-list place, not a seat.",
         "cols": {"sno": "Sl# No# (first column) exactly as printed, e.g. '22' or '198(A)'", "rank": "All India Rank, a number",
                  "ccat": "the section heading the row stands under: 'Category-I' or 'Category-II'",
                  "course": "Special Round Course allotted, as printed",
                  "inst": "Special Round College, as printed (e.g. 'W/L-1' for a waiting-list place)"}},
        {"id": "ar_2024_STRAY", "year": 2024, "round": "STRAY", "file": "dhte/24/Allotment_dtd_25-10-2024.pdf",
         "round_name": "Allotment of vacant seats (25-10-2024, circular of 22-10-2024)",
         "title": "allotment of seats against the circular of 22-10-2024, dated 25-10-2024 (scan)",
         "hint": _ARH.format(w="allotment of vacant seats of 25-10-2024 against the circular of 22-10-2024"),
         "cols": {"sno": "Merit Sl. No. (the second column, not the first), a number", "rank": "AIR (NEET UG2024), a number",
                  "course": "the course in the 'Seat Allotted' cell (e.g. 'BDS'); null if no seat is named",
                  "inst": "the college in the 'Seat Allotted' cell (e.g. 'RIMS, Imphal'); null if no seat is named",
                  "status": "Remarks as printed (e.g. 'Already allotted B.Sc. (Agri)'); 'Waiting' if the Seat Allotted cell says Waiting"}},
        {"id": "ar_2025_R1_C1", "year": 2025, "round": "R1", "file": "dhte/25/R1-Allotment_C-I.pdf", "cat": "APST",
         "title": "1st round allotment of 13-08-2025, Category-I (APST)",
         "layout": ["sno", None, None, "sub", "ccat", None, "course", "inst", "istate", "rank"]},
        {"id": "ar_2025_R1_C2", "year": 2025, "round": "R1", "file": "dhte/25/R1-Allotment_C-II.pdf", "cat": "NON-APST",
         "title": "1st round allotment of 13-08-2025, Category-II (Non-APST)",
         "layout": ["sno", None, None, "sub", "ccat", None, "course", "inst", "istate", "rank"]},
        # Round 2 prints the state rank and marks, no AIR: the AIR is the merit list's at that state rank (its marks must agree)
        {"id": "ar_2025_R2_C1", "year": 2025, "round": "R2", "file": "dhte/25/Round-2-Allomtment-C-I.pdf", "cat": "APST",
         "title": "2nd round allotment, Category-I (APST): each candidate's Round 1 seat, willingness, Round 2 seat",
         "layout": ["sno", None, None, "score", "ccat", None, "course", "inst", None, None, "status", None, "u_course", "u_inst", "u_status"]},
        {"id": "ar_2025_R2_C2", "year": 2025, "round": "R2", "file": "dhte/25/Round-2-Allomtment -C-II.pdf", "cat": "NON-APST",
         "title": "2nd round allotment, Category-II (Non-APST)",
         "layout": ["sno", None, None, "score", "ccat", None, "course", "inst", None, None, "status", None, "u_course", "u_inst", "u_status"]},
        {"id": "ar_2025_SPOT", "year": 2025, "round": "SPOT", "file": "dhte/25/Spot_Round_Allotment.pdf",
         "title": "spot round allotment of 23-09-2025 (sections Category-I / Category-II)", "layout": ["sno", None, None, "rank", "course", "inst"]},
        {"id": "ar_2025_STRAY", "year": 2025, "round": "STRAY", "file": "dhte/25/Stray_Round_allotment.pdf", "cat": "APST",
         # the circular of 26-09-2025: "the following seats are lying vacant for the Cat-I (APST) candidates"
         "round_name": "Stray round (vacant seats after the spot round, circular of 26-09-2025)",
         "title": "stray round allotment against the circular of 26-09-2025", "layout": ["sno", None, None, None, None, "rank", "course", "inst"]},
        {"id": "ar_2025_STRAY_2", "year": 2025, "round": "STRAY_2", "file": "dhte/25/Allotment_30-11-25.pdf",
         "round_name": "Allotment of 30-11-2025 (circular of 29-11-2025)",
         "title": "allotment of 30-11-2025 against the circular of 29-11-2025", "layout": ["sno", None, "rank", None, "status"]},
        {"id": "ar_2026_SPOT", "year": 2026, "merit_no": "consolidated", "round": "SPOT", "file": "dhte/26/Spot-Round_Allotment_11_9_2026.pdf",
         "title": "spot round allotment of 11-09-2026 (scan)", "hint": _ARH.format(w="spot round allotment of 11-09-2026"),
         "cols": {"sno": "Merit Sl No. (first column), a number", "rank": "AIR, a number", "score": "Marks, a number",
                  "ccat": "Cat, as printed (APST or NON-APST)", "course": "Course Allotted, as printed",
                  "inst": "College / Place, as printed"}},
        {"id": "ar_2026_STRAY", "year": 2026, "merit_no": "consolidated", "round": "STRAY", "file": "dhte/26/StrayRound_Allotment_21-9-2026.pdf",
         "round_name": "Stray round 1 (21-09-2026)", "title": "Stray Round-1 allotment of 21-09-2026",
         "layout": ["sno", None, None, None, "rank", "score", "ccat", "course", "inst"]},
        {"id": "ar_2026_STRAY_2", "year": 2026, "merit_no": "consolidated", "round": "STRAY_2", "cat": "APST",
         # the circular of 25-09-2026 (and its addendum of 26-09): seats "for all the interested APST candidates"
         "file": "dhte/26/StrayRound_Allotment_28-9-2026.pdf",
         "round_name": "Stray round 2 (lists of 28-09 and 12-10-2026)", "title": "Stray Round-2 allotment of 28-09-2026",
         "layout": ["sno", None, None, "score", "rank", "course", "inst"]},
        {"id": "ar_2026_STRAY_2_OCT", "year": 2026, "merit_no": "consolidated", "round": "STRAY_2", "file": "dhte/26/Allotment_Dtd-12_10_26.pdf",
         "round_name": "Stray round 2 (lists of 28-09 and 12-10-2026)",
         "title": "Stray Round-2 allotment of 12-10-2026, against the circular of 01-10-2026 (scan)",
         "hint": _ARH.format(w="Stray Round-2 allotment of 12-10-2026"),
         "cols": {"sno": "Merit Sl. (first column), a number", "rank": "NEET Rank, a number", "score": "Marks Obtained, a number",
                  "course": "Course Allotted, as printed", "inst": "Name of College, as printed"}},
    ]]})
for _e in CFG["ar"]["official"]:
    _e["url"] = {2024: _D24, 2025: _D25, 2026: _D26}[_e["year"]] + quote(_e["file"].split("/")[-1])
FIELDS = ("sno", "rank", "air", "score", "ccat", "sub", "course", "inst", "istate", "acat", "status", "u_course", "u_inst", "u_acat", "u_istate", "u_status")
# "Exited": Arunachal's Round 2 (2025), a candidate who left with the Round 1 seat given up
GIVEN_UP = re.compile(r"cancel|withdr|surrender|not report|resign|vacat|forfeit|waiting|exit", re.I)


def cell(c):
    return " ".join((c or "").split())


def header(row, role):
    fs, seen = [], Counter()
    for c in row:
        k = re.sub(r"[^a-z0-9#/]", "", cell(c).lower())
        f = next((f for pat, f in role if re.search(pat, k)), "?" + k) if k else "?"
        if f and f in ("course", "inst", "acat") and seen[f]:  # Arunachal Round 2 / J&K: the second course / institute /
            f = "u_" + f  # category block = the upgraded seat
        seen[f] += 1
        fs.append(f)
    # J&K 2024 special stray: only the upgraded / allotted block ("U/A INSTITUTION")
    return fs if "rank" in fs and ("inst" in fs or "seat" in fs or "u_inst" in fs) else None


def read(tables_of, n_pages, role):
    rows, odd, fs = [], [], None
    for pno in range(n_pages):
        for t in tables_of(pno):
            for raw in t:
                h = header(raw, role)
                if h:
                    fs = h
                    unknown = [f for f in fs if f and f.startswith("?") and f != "?"]
                    if unknown:
                        odd.append(f"page {pno + 1}: unknown heading {unknown}")
                    continue
                cs = [cell(c) for c in raw]
                if fs is not None and cs and re.sub(r"[^a-z]", "", cs[0].lower()) in ("srno", "slno", "sno", "serialno"):
                    fs = None  # a heading not usable (Tripura's waiting list: no institute column): its rows hold no seat
                    continue
                if fs is None or not cs or not cs[0].isdigit():
                    continue
                if len(cs) != len(fs):
                    odd.append(f"page {pno + 1}: row of {len(cs)} cells, heading {len(fs)}")
                    continue
                r = {f: "" for f in FIELDS}
                for f, c in zip(fs, cs):
                    if f in r:
                        r[f] = c
                    elif f == "seat":  # Manipur 2025: "RIMS-MBBS-001" = college, course, seat no.
                        r["inst"], r["course"] = (c.split("-") + [""])[:2]
                if not r["rank"].isdigit():
                    odd.append(f"page {pno + 1}: rank {r['rank']!r}")
                    continue
                r["sno"], r["rank"], r["page"] = int(r["sno"]) if r["sno"] else len(rows) + 1, int(r["rank"]), pno + 1  # no serial
                rows.append(r)  # column (J&K 2024 special stray): the row's place in the list
    return rows, odd


def checks(rows, order="serial", air=False, allow=()):
    """Serials 1..n, or 1..k in each section when a list restarts its numbering for each college / seat group; order "merit":
    the first column is a merit / state rank, rising with gaps. air: the AIR rises down the list (a list in merit order)."""
    out = []
    sections, cur = [], []
    if order == "merit":
        if any(r["sno"] is None for r in rows) or any(a["sno"] >= b["sno"] for a, b in zip(rows, rows[1:])):
            out.append("merit ranks not rising")
        sections = [rows]
    else:
        for r in rows:
            if r["sno"] == 1 and cur:
                sections.append(cur)
                cur = []
            cur.append(r)
        sections.append(cur)
        if any([r["sno"] for r in s] != list(range(1, len(s) + 1)) for s in sections):
            out.append("serials not 1..n")
    # allow: (page, serial) of a row the authority itself printed out of merit order (seen on the picture)
    if air and (any(r["rank"] is None for r in rows) or any(a["rank"] >= b["rank"] and (b["page"], b["sno"]) not in allow
                                                             for s in sections for a, b in zip(s, s[1:]))):
        out.append("AIR not rising down the list")
    # in a list of sections a rank twice counts only among rows holding a seat (Meghalaya: one candidate on the MBBS and BDS waiting lists)
    ranks = (Counter((r["course"], r["inst"], r["acat"], r["rank"]) for r in rows if r["inst"]) if len(sections) > 1
             else Counter(r["rank"] for r in rows))
    if ranks and max(ranks.values()) > 1:
        out.append("a rank listed twice")
    return out


def picture_rows(data, pno, c, hint, cols=None, turn=0):
    """One scanned page read from its picture by Claude (claude.py), in FIELDS form."""
    from claude import read_page
    cols = cols or {"sno": "serial number", "rank": c["rank_desc"], "course": "course allotted (MBBS or BDS); null if none",
                    "inst": "institute / college allotted; null if none", "acat": "allotted category or seat quota, as printed",
                    "status": "allotment status or remarks, if printed"}
    out = []
    for r in read_page(data, pno, cols, hint=hint + " Candidates' names and roll numbers are not needed.", turn=turn):
        sno, rank = str(r.get("sno") or "").rstrip("."), str(r.get("rank") or "")
        out.append({**{f: "" for f in FIELDS}, **{k: cell(str(r.get(k) or "")) for k in cols if k not in ("sno", "rank")},
                    "sno": int(sno) if sno.isdigit() else None, "rank": int(rank) if rank.isdigit() else None, "page": pno})
    return out


def picture_read(data, pages, c, hint, cols=None, turn=0):
    """Every page read twice; a page whose two reads differ is read a third time and the reading two reads share is kept.
    Returns rows, pages still unsettled, Claude calls."""
    rows, unsettled, calls = [], [], 0
    for pno in pages:
        a, b = picture_rows(data, pno, c, hint, cols, turn), picture_rows(data, pno, c, hint, cols, turn)
        calls += 2
        if a != b:
            t = picture_rows(data, pno, c, hint, cols, turn)
            calls += 1
            a = a if t == a else b if t == b else None
        if a is None:
            unsettled.append(pno)
        else:
            rows += a
    return rows, unsettled, calls


def entries(c):
    """Every list of a state in one form: the exampath.in mirror's 2026 files ("lists", "scan_lists") and the authority's own
    files ("official": year, file, pages, columns, order of its first column, quota fixed for the whole list)."""
    out = [{"id": _id, "year": 2026, "round": rnd, "file": f"mirror/ep_{name}", "url": EP + c["slug"] + "/" + name,
            "name": f"{c['auth']}: {title}, 2026 (official file from the exampath.in mirror)", "via": "exampath.in mirror",
            "hint": hint[0] if hint else None, "carry": True, "order": "serial", "air": False}
           for _id, rnd, name, title, *hint in c["lists"] + c.get("scan_lists", [])]
    for e in c.get("official", []):
        out.append({"name": f"{c['auth']}: {e['title']}, {e['year']}-{(e['year'] + 1) % 100:02d} session (official file)",
                    "via": None, "hint": None, "carry": False, "order": "serial", "air": True, **e})
    return out


def do_read(st, only):
    c = CFG[st]
    out = Path(__file__).parent / "data" / st
    d = db()
    sf = out / "summary.json"
    for e in entries(c):
        _id, rnd, hint = e["id"], e["round"], e["hint"]
        if only and _id not in only:
            continue
        if e.get("reader"):  # read by its own module (Arunachal's DHTE lists: ar_dhte.py)
            print(_id, "read by", e["reader"] + ".py")
            continue
        f = out / e["file"]
        data = f.read_bytes()
        keep(d, _id, {"name": e["name"], "url": e["url"], "via": e["via"]}, "result", e["year"], c["state"], data)
        for fx in e.get("fix", []):  # the authority's corrigendum to this list, kept with it
            keep(d, fx["doc"], {"name": fx["name"], "url": fx["url"], "via": e["via"]}, "result", e["year"], c["state"],
                 (out / fx["file"]).read_bytes())
        doc = pymupdf.open(stream=data)
        pages = e.get("pages") or list(range(1, len(doc) + 1))
        if hint:  # a scan without text: Claude reads the pictures (owner's rule: only where the free reader fails)
            a, unsettled, calls = picture_read(data, pages, c, hint, e.get("cols"), e.get("turn", 0))
            same, odd_a, odd_b, b = not unsettled and len(a) > 0, [f"pages not settled: {unsettled}"] if unsettled else [], [], a
        else:
            role = e.get("role") or c["role"]
            a, odd_a = read(lambda i: [t.extract() for t in mu_find(doc[i])], len(doc), role)
            with pdfplumber.open(f) as pl:
                b, odd_b = read(lambda i: plumb(pl, i, lambda p: p.extract_tables()), len(pl.pages), role)
            same, calls = a == b and len(a) > 0 and not odd_a and not odd_b, 0
            # a column holding one code into which a long name spills (Tripura stray 2025: "AVINA" / "SH UR"): its last word
            trimmed = sum(1 for r in a + b for k in e.get("one_word", ()) if len(r[k].split()) > 1)
            for r in a + b:
                for k in e.get("one_word", ()):
                    r[k] = r[k].split()[-1] if r[k] else ""
            same = a == b and len(a) > 0 and not odd_a and not odd_b
            if trimmed:
                odd_a = odd_a + [f"{trimmed} cell(s) of {e['one_word']} cut to their last word (a name's spill)"]
        with gzip.open(out / f"{_id}.jsonl.gz", "wt") as g:
            for row in a:
                g.write(json.dumps(row) + "\n")
        s = {"doc": _id, "year": e["year"], "round": rnd, "pages": len(doc), "pages_read": pages, "rows": len(a), "rows_b": len(b),
             "reads_agree": same, "checks": checks(a, e["order"], e["air"], {tuple(x) for x in e.get("allow", ())}),
             "scanned": bool(hint), "claude_calls": calls,
             "odd_a": odd_a[:8], "odd_b": odd_b[:8], "diff": [(x, y) for x, y in zip(a, b) if x != y][:4]}
        summary = [x for x in (json.loads(sf.read_text()) if sf.exists() else []) if x["doc"] != _id] + [s]
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})", s["checks"], flush=True)


def seat(r):
    """(inst, state, course, category) held after the list's round, or None."""
    if r["u_inst"] and not GIVEN_UP.search(r["u_status"]):
        return r["u_inst"], r["u_istate"] or r["istate"], r["u_course"] or r["course"], r["u_acat"] or r["acat"]
    if r["inst"] and not GIVEN_UP.search(r["status"]):
        return r["inst"], r["istate"], r["course"], r["acat"]
    return None


def build(st, dry):
    c = CFG[st]
    out = Path(__file__).parent / "data" / st
    state = c["state"]
    d = db()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    bid = f"{st}-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    summary = {s["doc"]: s for s in json.loads((out / "summary.json").read_text())}
    # a scan's ranks: Claude's reading kept only where tesseract (a reader apart from Claude) sees the same rank (mn_ocr_check.py)
    ocr = json.loads((out / "ocr_check.json").read_text()) if (out / "ocr_check.json").exists() else {}
    checks_, problems, info = Counter(), Counter(), Counter()
    cut, names, cat_of = {}, {}, {}

    def slug(inst, ist):  # one college code per name (case, spacing and punctuation ignored) and state
        return f"{st.upper()}:" + re.sub(r"[^a-z0-9]", "", (inst + ist).lower())[:60]
    for e in entries(c):
        _id, rnd, hint, y = e["id"], e["round"], e["hint"], e["year"]
        s = summary.get(_id)
        if not s or not s["reads_agree"] or s["checks"]:
            problems[f"{_id}: reads not agreed / checks {s and s['checks']}"] += 1
            continue
        if hint and (_id not in ocr or ocr[_id]["rows"] != s["rows"]):
            problems[f"{_id}: scan not checked by a second reader (run mn_ocr_check.py {st})"] += 1
            continue
        held = {(p, n, rk) for p, n, rk, *_ in ocr.get(_id, {}).get("unsettled", [])} if hint else set()
        g = defaultdict(list)
        last = {}
        for r in (json.loads(x) for x in gzip.open(out / f"{_id}.jsonl.gz", "rt")):
            checks_[f"{y} {rnd} rows"] += 1
            for fx in e.get("fix", []):  # the authority's own corrigendum
                if (r["sno"], r["rank"]) == (fx["sno"], fx["rank"]):
                    r.update(fx["set"])
                    r["fixed_by"] = fx["doc"]
                    info[f"{y} {rnd} corrected by {fx['doc']}"] += 1
            if not e["carry"]:  # the authority's own file, columns read as named: no carrying, quota fixed for a whole list
                r.update(e.get("fixed", {}))
                for k in e.get("carry_keys", ()):  # a page continuing a section prints no heading: the section's course / category
                    if not r[k] and r["sno"] != 1:
                        r[k] = last.get(k, "")
                last = r
                if e.get("acat_from"):
                    r["acat"] = r[e["acat_from"]]
                acat = re.sub(r"\s+", " ", re.sub(r"\s*&\s*", " & ", r["acat"].replace("–", "-"))).strip()
                sub = re.sub(r"\s+", " ", r["sub"]).strip().upper()
                case = e.get("case") or ("keep" if e.get("fixed") else "title" if e.get("acat_from") else "upper")
                acat = {"keep": acat, "title": acat.title()}.get(case, acat.upper())
                r["acat"] = acat + (f" ({sub})" if sub and sub not in ("-", "–", "NA", "NONE", "NULL") else "")
                r["course"] = r["course"].strip().upper()
                i_ = re.sub(r"\s+", " ", r["inst"]).strip()
                if not r["istate"] and i_.upper() in c.get("inst_alias", {}):  # a name cut at the page foot / printed without its state
                    i_, r["istate"] = c["inst_alias"][i_.upper()]
                r["inst"] = c.get("inst_names", {}).get(i_.upper()) or (i_ if c.get("inst_keep") else i_.title())
            elif not r["acat"] and not r["u_acat"] and r["rank"] in cat_of:
                # Arunachal Round 2 prints no category column: the candidate's category from the earlier list (same NEET rank)
                r["acat"] = cat_of[r["rank"]]
                info[f"{rnd}: category from the earlier list (not printed)"] += 1
            if e["carry"]:
                cat_of.setdefault(r["rank"], r["u_acat"] or r["acat"])
            if hint and e["carry"]:  # read from pictures: a page continuing a section prints no title, so its rows carry the
                # section's college / seat group from the row before (numbering not restarted); labels compared without case or dash
                for k in ("inst", "acat", "course"):
                    if not r[k] and r["sno"] != 1:
                        r[k] = last.get(k, "")
                r["acat"] = re.sub(r"\s+", " ", r["acat"].replace("–", "-")).strip().title()
                i_ = re.sub(r"\s+", " ", r["inst"]).strip()
                r["inst"] = c.get("inst_names", {}).get(i_.upper()) or i_.title()
                last = r
            if e["carry"] and c.get("cat_rule") and not r["u_acat"]:  # the seat category from the candidate's (Arunachal)
                r["acat"] = c["cat_rule"](r)
            if c.get("inst_kind"):  # a seat kind named in the institute cell (Tripura 2024), read before the name is mapped
                r["_kind"] = c["inst_kind"](r["inst"])
            if c.get("college"):  # one name and state per college, however a list prints it (Arunachal)
                for a, cs, s_, st_ in (("inst", "course", "istate", "status"), ("u_inst", "u_course", "u_istate", "u_status")):
                    course = (r[cs] or r["course"]).strip().upper()
                    if r[a] and course in ("MBBS", "BDS") and not GIVEN_UP.search(r[st_]):  # a waiting-list place ("W/L-1") is no seat
                        got = c["college"](r[a], course)
                        if got:
                            r[a], r[s_] = got
                        else:
                            problems[f"{y} {rnd}: college not known {r[a]!r} ({course})"] += 1
            info[f"{y} {rnd} status {r['u_status'] or r['status'] or '-'}"] += 1
            if (r["page"], r["sno"], r["rank"]) in held:  # its row stays in the file, kept out of the cut-offs
                info[f"{y} {rnd} held: rank not confirmed by a second reader"] += 1
                continue
            if r.get("hold"):  # the authority's own two files disagree on this row (ar_dhte.py: AIR vs its merit list)
                info[f"{y} {rnd} held: {r['hold']}"] += 1
                continue
            if c.get("cat_norm"):  # one spelling per category (J&K: "Om" read from a picture, 2024's "ST-II" = "ST2")
                r["acat"], r["u_acat"] = (c["cat_norm"](x) if x else x for x in (r["acat"], r["u_acat"]))
            if r.get("_kind") and not r["u_inst"]:
                r["acat"] += "-" + r["_kind"]
            k = seat(r)
            if k and k[2] in ("MBBS", "BDS"):
                g[(slug(k[0], k[1]), k[2], k[3])].append((r["rank"], r["page"], r["sno"], k[0], k[1]))
        for (cc, course, cat), v in g.items():
            lo, hi = min(v), max(v)
            names.setdefault(cc, (hi[3], hi[4]))
            if (y, rnd, cc, course, cat) in cut:
                problems[f"{y} {rnd} {cc} {course} {cat}: in two lists"] += 1
            cut[(y, rnd, cc, course, cat)] = {"open": lo[0], "close": hi[0], "n": len(v), "pictures": bool(hint),
                                              "note": e.get("version_note", c.get("version_note", "")), "round_name": e.get("round_name"),
                                              # a list printing no AIR (Arunachal 2025 Round 2): the merit list's at its state rank
                                              "air_from": None if "rank" in (e.get("layout") or ["rank"]) else {"merit list (state rank)": 1},
                                              "src": {"doc": _id, "page": hi[1], "sno": hi[2]}}
    print(bid, dict(checks_), len(cut), "groups")
    print("  ", dict(info))
    for k, v in list(problems.items())[:20]:
        print("  ", v, k)
    if dry:
        return
    code = {cc: cc for cc in names}
    rows = [{"_id": f"{bid}:{y}:{rnd}:{cc}:{course}:{cat}", "build": bid, "authority": state, "year": y, "round": rnd,
             "round_name": v["round_name"] or (rnd.replace("_", " ").title().replace("R", "Round ", 1) if rnd.startswith("R") else rnd.replace("_", " ").title() + " Round"),
             "version": f"as published by {c['auth']}" + (" (scan: read from its pictures, two equal reads)" if v["pictures"] else "") + v["note"],
             "stray": "STRAY" in rnd, "college": cc, "course": course, "quota": "state",
             "cat": cat, "open": v["open"], "close": v["close"], "held": v["n"], "new": None, "rank_kind": c["rank_kind"], "source": "official",
             "src": v["src"], **({"air_from": v["air_from"]} if v["air_from"] else {})} for (y, rnd, cc, course, cat), v in cut.items()]
    years = sorted({r["year"] for r in rows})
    d.wc_college_cutoffs.insert_many(rows, ordered=False)
    src = {"name": f"{c['auth']} 2026 MBBS/BDS lists (official files, exampath.in mirror)", "url": f"https://exampath.in/downloads/neet-ug/{c['slug']}"}
    if c.get("official"):
        src = {"name": f"{c['auth']} MBBS/BDS lists: official files from its own sites, and the exampath.in mirror's copies (2026)", "url": c["site"]}
    for cc, (inst, ist) in names.items():
        put(d.wc_colleges, cc, {"name": inst, "state": c.get("inst_state", {}).get(inst) or (ist.title() if ist else state), "authority": state,
                                "build": bid, "years": sorted({r["year"] for r in rows if r["college"] == cc}),
                                "type": None, "courses": sorted({r["course"] for r in rows if r["college"] == cc})}, now)
    for k in sorted({r["cat"] for r in rows}):
        put(d.wc_college_categories, f"{state}:{k}", {"authority": state, "code": k, "plain": None, "source": src,
             "review": f"{c['auth']}'s allotted category code as printed: brochure to confirm"}, now)
    gaps = []
    for g_, v_ in c["scanned"].items():
        fname, why = v_ if isinstance(v_, tuple) else (v_, None)
        gaps.append(g_)
        put(d.wc_college_notes, f"STATE:{state}:{g_.replace(' ', ':')}", {"state": state, "year": 2026, "round": g_[5:], "kind": "round-missing",
             "title": f"{state} {g_}: scanned list " + ("not used" if why else "not yet read"),
             "text": why or f"{c['auth']}'s {g_} list is a scanned image without text ({fname}); it is kept and waits for a reading of its pictures.",
             "source": {"name": f"{c['auth']} (exampath.in mirror)", "url": EP + c["slug"] + "/" + fname}}, now)
    for g_, (why, url) in c.get("missing", {}).items():
        gaps.append(g_)
        put(d.wc_college_notes, f"STATE:{state}:{g_.replace(' ', ':')}", {"state": state, "year": int(g_[:4]), "round": g_[5:],
             "kind": "round-missing", "title": f"{state} {g_}: no list found", "text": why, "source": {"name": c["auth"], "url": url}}, now)
    for y in (2024, 2025, 2026):
        nid = f"STATE:{state}:{y}"
        if y not in years:
            why, url = c.get("year_why", {}).get(y) or (
                f"{c['auth']}'s own site does not answer from this server or keeps no {y} MBBS/BDS list; the mirror holds 2026 only.",
                f"https://exampath.in/downloads/neet-ug/{c['slug']}")
            put(d.wc_college_notes, nid, {"state": state, "year": y, "kind": "year-missing", "title": f"{state} {y}: lists not reachable",
                 "text": why, "source": {"name": c["auth"], "url": url}}, now)
        elif d.wc_college_notes.find_one({"_id": nid, "kind": "year-missing"}):  # found since: the old text stays in its history
            put(d.wc_college_notes, nid, {"state": state, "year": y, "kind": "year-source", "title": f"{state} {y}: lists found",
                 "text": f"{c['auth']}'s {y} lists found on its own site(s) and read (build {bid}).", "source": {"name": c["auth"], "url": src["url"]}}, now)
    for e in entries(c):  # a round once noted missing whose list is now read (Arunachal 2026 Stray Round-2)
        nid = f"STATE:{state}:{e['year']}:{e['round']}"
        if f"{e['year']} {e['round']}" not in gaps and d.wc_college_notes.find_one({"_id": nid, "kind": "round-missing"}):
            put(d.wc_college_notes, nid, {"state": state, "year": e["year"], "round": e["round"], "kind": "round-source",
                 "title": f"{state} {e['year']} {e['round']}: list read", "text": f"{e['name']}: read (build {bid}).",
                 "source": {"name": c["auth"], "url": e["url"]}}, now)
    ok = not problems and len(rows) > 0
    d.wc_college_builds.insert_one({"_id": bid, "authority": state, "at": now, "ok": bool(ok), "years": years, "gaps": gaps,
                                    "checks": {**dict(checks_), **dict(info)}, "problems": dict(problems), "colleges": len(code),
                                    "sources": "official (own sites; 2026 rounds 1-stray: mirror copy)" if c.get("official") else "official (mirror copy)"})
    print(bid, "ok" if ok else "NOT ok", len(rows), "rows")


if __name__ == "__main__":
    st, *a = sys.argv[1:]
    if a and a[0] == "build":
        build(st, "dry" in a)
    else:
        do_read(st, {x[4:] for x in a if x.startswith("doc=")})
