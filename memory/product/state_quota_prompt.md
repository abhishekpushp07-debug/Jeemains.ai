# Prompt for Claude Opus: collect the official NEET UG 2025 state-quota counselling files

(Paste everything below the line into Claude. It should run with web browsing from an Indian internet connection if possible, because several state sites only open from India.)

---

## Who you are and what I need

You are a careful research assistant collecting **official government counselling documents** for my education app, **Wit Cards** (JEE/NEET preparation for Indian students). The app has a "NEET Rank" tool. A student enters their NEET UG AIR and category and sees which MBBS/BDS colleges they could get.

I already have the **All-India (MCC 15 %) data for 2025**. I now need the **State Quota (85 %) data for NEET UG 2025 counselling** for 12 states. Your job is to **find and download the original official PDFs/Excel files**, unchanged, and give me a clean manifest so my engineers can parse and verify them.

**I don't want you to summarise, estimate or "fill gaps".** I want the original official files plus exact proof of where each came from. Wrong data is far worse than no data: students make life decisions with it.

## Hard rules (follow every one)

1. **Official sources only.** Only download from the state's official counselling body or health department domains: `.gov.in`, `.nic.in`, `.ac.in`, or the body's own official counselling domain listed below.
2. **Never use aggregator or coaching websites**, even if they host "the same PDF": Shiksha, Careers360, CollegeDunia, CollegeDekho, Embibe, Aakash, Allen, Testbook, Jagran Josh, NDTV, Medicine Pathshala, NEETGuide, Telegram/Google Drive links, YouTube, and so on. If an aggregator mentions a file, use it only as a hint to find the **same file on the official site**.
3. **The Wayback Machine is allowed only as a copy of an official URL.** If the official file has been removed, a `web.archive.org` capture of the **official URL** is acceptable. Record both the original official URL and the full capture URL with its timestamp.
4. **Year: the 2025 counselling cycle only.** That is NEET UG 2025, counselling held roughly July–December 2025, for admission session 2025-26. Do **not** substitute 2024 or 2026 files. If only those exist, report "NOT FOUND for 2025".
5. **Do not edit, re-save, print-to-PDF, compress or convert** any file. Download the original bytes.
6. **Courses:** MBBS and BDS (both). Include every quota the state officially publishes: Government, Private/Self-financing (Government quota seats), Management, NRI, Minority, and so on, under their official names.
7. **Rounds:** collect **every** round published: Round 1, Round 2, Round 3 / Mop-up, and Stray/Special vacancy rounds.
8. **Privacy:** allotment lists contain candidate names and roll numbers. That's fine to download because they are public official documents. **Never** copy names or roll numbers into your notes or tables. We use only per-college aggregates.

## What to look for, in priority order (per state, per round)

| Priority | Document type | Typical official titles | Why we want it |
|---|---|---|---|
| **A (best)** | Round-wise **closing rank / cut-off list** (college × course × quota × category → closing rank or marks) | "Cut-off Ranks", "Closing Rank", "Last Rank Allotted", "Round-wise Cut Off" | Directly usable |
| **B** | Round-wise **allotment / selection / provisional allotment list** (candidate-wise: AIR or state merit no., category, allotted college, seat type) | "Allotment List", "Provisional Selection List", "Seat Allotment Result", "Allotment Result Round 1" | We compute closing and opening ranks from it |
| **C** | **Seat matrix** for each round | "Seat Matrix", "Seat Position", "Vacant Seats" | To validate counts |
| **D** | **Information bulletin / prospectus**: domicile and eligibility sections only | "Information Brochure NEET UG 2025", "Prospectus 2025-26" | Domicile text is shown to students, quoted exactly |
| **E** | **State merit list** (if ranks are state merit numbers, not AIR) | "State Merit List", "State Rank List" | Tells us whether ranks are AIR or state rank |

Get **A if it exists**. Otherwise get **B**. Always also get **C and D** when available. If a document uses **state merit rank** rather than AIR, say so clearly. This matters: we never convert one into the other.

## The 12 states

| # | State | Official body | Official site(s) to check (verify; the domains change by year) | Status in my app |
|---|---|---|---|---|
| 1 | Uttar Pradesh | DGME UP (Directorate General of Medical Education & Training) | upneet.gov.in, dgme.up.gov.in | **Need all rounds** |
| 2 | Maharashtra | State CET Cell / DMER | cetcell.mahacet.org, medical2025.mahacet.org (or similar), dmer.maharashtra.gov.in | Have **Round 1 only**, so need R2, R3, Stray |
| 3 | Karnataka | KEA (Karnataka Examinations Authority) | cetonline.karnataka.gov.in/kea, kea.kar.nic.in | **Need all rounds** (look for "UGNEET-2025 Cut-off ranks") |
| 4 | Tamil Nadu | Selection Committee, DME Tamil Nadu | tnmedicalselection.net, tnhealth.tn.gov.in | **Need all rounds** (site now shows 2026; use 2025-26 archives or Wayback) |
| 5 | Rajasthan | Rajasthan NEET UG Medical & Dental Admission/Counselling Board | rajmedical.org, rajugneet2025.in (or that year's portal), ruhsraj.org | **Need all rounds** |
| 6 | Bihar | BCECE Board | bceceboard.bihar.gov.in | Have **Round 1 (UGMAC-2025) only**, so need R2, R3, Stray |
| 7 | Punjab | BFUHS (Baba Farid University of Health Sciences) | bfuhs.ac.in | **Need all rounds** |
| 8 | Delhi | Run by MCC (DU Quota / IP University Quota) | mcc.nic.in | **Already have, skip** |
| 9 | Madhya Pradesh | DME MP | dme.mponline.gov.in, medicaleducation.mp.gov.in | **Need all rounds** |
| 10 | Gujarat | ACPUGMEC | medadmgujarat.org | **Need all rounds** |
| 11 | West Bengal | WBMCC | wbmcc.nic.in | **Need all rounds** |
| 12 | Kerala | CEE Kerala (Commissioner for Entrance Examinations) | cee.kerala.gov.in, cee-kerala.org | **Need all rounds** (Kerala uses its own rank list, so note it) |

## How to deliver

Make one ZIP called `neet_state_quota_2025.zip` with this structure:

```
neet_state_quota_2025/
  manifest.json
  REPORT.md
  UP/
    UP_2025_R1_allotment_MBBS-BDS.pdf
    UP_2025_R1_seat-matrix.pdf
    UP_2025_bulletin.pdf
    ...
  KA/
    ...
```

**File names:** `<STATE>_2025_<ROUND>_<doctype>_<course>.<ext>`. Rounds are R1, R2, R3, MOPUP, STRAY. Doc types are cutoff, allotment, seatmatrix, bulletin, meritlist. Never rename the content itself.

### manifest.json: one entry per file, exactly like this example

```json
[
  {
    "state": "MH",
    "file": "MH/MH_2025_R1_allotment_MBBS-BDS.pdf",
    "title_as_printed": "PROVISIONAL SELECTION LIST ONLY FOR MBBS/BDS COURSES - CAP ROUND 1 (NEET(UG)-2025-2026)",
    "issuing_body": "State Common Entrance Test Cell, Maharashtra",
    "official_url": "https://dmer.maharashtra.gov.in/wp-content/uploads/2025/08/SellList-R1-MBBS-BDS.pdf",
    "found_on_page": "https://cetcell.mahacet.org/ (NEET UG 2025 → CAP Round 1 → Selection List)",
    "wayback_url": null,
    "printed_or_published_date": "2025-08-13",
    "downloaded_at": "2026-12-28T10:15:00+05:30",
    "sha256": "<64 hex chars of the exact downloaded bytes>",
    "bytes": 8412345,
    "pages": 1106,
    "doc_type": "allotment",
    "round": "R1",
    "courses": ["MBBS", "BDS"],
    "quotas_seen": ["State CAP"],
    "rank_type": "AIR",
    "contains_candidate_names": true,
    "sample_rows": [
      {"page": 3, "quoted_text": "<copy one row exactly as printed, but REPLACE the name and roll no. with ***>"},
      {"page": 512, "quoted_text": "..."},
      {"page": 1050, "quoted_text": "..."}
    ],
    "notes": "Legend on page 1 explains seat-type codes (EMD/EMR = Ear-marking)."
  },
  {
    "state": "BR",
    "file": "BR/BR_2025_R1_allotment_MBBS-BDS.pdf",
    "title_as_printed": "UGMAC-2025 First Round Allotment Result",
    "issuing_body": "Bihar Combined Entrance Competitive Examination Board",
    "official_url": "https://bceceboard.bihar.gov.in/<path-to-file>.pdf",
    "found_on_page": "https://bceceboard.bihar.gov.in/ (UGMAC-2025 → Notices)",
    "wayback_url": "https://web.archive.org/web/20250828194250/https://bceceboard.bihar.gov.in/<path-to-file>.pdf",
    "printed_or_published_date": "2025-08-24",
    "rank_type": "NEET AIR",
    "doc_type": "allotment",
    "round": "R1",
    "...": "same fields as above"
  }
]
```

### REPORT.md: a table per state

| State | Round | Doc type | Found? | Official URL | Rank type | Notes |
|---|---|---|---|---|---|---|

For **every document you could NOT find**, write:
- the URLs you tried, and the menu path you clicked (for example "Home → NEET UG 2025 → Results → Round 2", "404" or "only 2026 shown");
- whether the site didn't open at all (timeout or blocked);
- any official notice that says the round was not held or was cancelled. That is a valid answer, so quote it.

**Never write "probably" or give a number from memory.** Use only "FOUND (with URL)" or "NOT FOUND (with what you tried)".

## Self-check before you hand over (tick each)

- [ ] Every file is from an official domain, or a Wayback copy of an official URL.
- [ ] Every file is for the **2025** NEET UG counselling (check the title and date printed inside the PDF, not just the link text).
- [ ] The SHA-256 in the manifest equals the SHA-256 of the file in the ZIP.
- [ ] Each entry has 3 `sample_rows` quoted exactly from different pages (names and roll numbers masked).
- [ ] `rank_type` says AIR or state merit rank exactly as the document prints it.
- [ ] No aggregator files anywhere in the ZIP.
- [ ] REPORT.md lists every missing document with what you tried.

## What happens next (so you understand the intention)

My engineers will:
- re-check the SHA-256 and the domains;
- parse each file with code into per-college rows: `[college_code, course, quota, category, round, closing_rank, opening_rank, seats_allotted]`.

  For example, from the Maharashtra list, Seth GS Medical College & KEM Hospital Mumbai, MBBS, State CAP, OPEN, R1 has closing AIR **971**. Another row from the same file: `["1101", "MBBS", "State CAP", "DEF1", "R1", 10842, 9252, 2]`.
- independently re-read 20 random values from your files;
- switch a state ON in the app only if all 20 match.

So the **original file and its exact source** matter more than anything you write about it.
