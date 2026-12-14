# Phase 39a — `college.v2` format, checker and importer (engineering + medical)

Version: phase-39a. Plan: [phase39/plan.md](../phase39/plan.md) (12 stories, both streams, picture and truth rules). Existing pipeline: `backend/features/colleges/` (check.py, importer.py, pictures.py, base.py). Backend only. No screen changes.

## Goal
One file format that carries a full 12-story college for JEE (engineering) or NEET (medical). It comes with a strict checker that publishes only sourced, sane data, and an importer that takes the owner's batches (10 files or a ZIP) safely. What is live today keeps working.

## Functional requirements
- REQ-918 [always] The checker shall accept `format: "college.v2"` with `stream: "engineering"` or `stream: "medical"`, and the 12 story keys: campus, campus_life, hostel_life, about, rankings, courses, admission, fees, placements (engineering) / clinical (medical), opportunities, updates, contact.
- REQ-919 [always] The checker shall accept engineering types IIT, NIT, IIIT, GFTI, State Govt, Private, Deemed, BITS, and medical types AIIMS, JIPMER, Govt Medical, Central University, ESIC, AFMC, Deemed, Private.
- REQ-920 [always] Each story shall carry `summary`, `cards` (each card: `title`, `points` or `facts`), `pictures` and `sources` (http/https URLs) with a year or `checked_on` date.
- REQ-921 [always] Each picture entry shall carry `source` (a Wikimedia Commons file URL or a free-licence page URL), `caption`, and optional `credit` / `license`. The importer passes it to the existing pictures pipeline (licence check, webp sizes, object storage, credit).
- REQ-922 [unwanted] If a picture's licence is not CC0 / PD / CC BY / CC BY-SA (or an explicitly free official licence), then the system shall drop that picture and record why in the import report.
- REQ-923 [state] While a picture-led story (campus, campus_life, hostel_life, about, placements/clinical, opportunities) has fewer than 3 valid pictures, the system shall publish it with the existing drawing / representative fallback filling the gap and flag it "needs pictures" in the report.
- REQ-924 [always] Rankings shall accept, for engineering: NIRF Engineering, NIRF Overall, QS World, THE World, India Today, Outlook-ICARE; for medical: NIRF Medical, NIRF Overall, India Today Medical, Outlook-ICARE, The Week. Each is `{rank, year, source}`; "Not ranked" is allowed.
- REQ-925 [state] While a college has fewer than 3 ranking types, the system shall still publish the rankings story and flag "fewer than 3 rankings" in the report. (interpreted)
- REQ-926 [always] Medical admission rows shall be `{exam: "NEET UG", counselling (MCC / State / Deemed / AIIMS / JIPMER / ESIC), quota (AIQ 15% / State 85% / Management / NRI / IP), category, closing_rank, round, year}`.
- REQ-927 [always] Medical fees shall carry `by_quota` (govt / management / NRI tuition per year, INR), hostel and mess per year, one-time charges, `bond` (`years`, `penalty_inr`, or "No bond") and `stipend_per_month_inr` (internship). Only the stipend may be monthly.
- REQ-928 [always] Clinical (medical) shall carry `hospital_name`, `beds`, `daily_opd`, `specialities` and sources.
- REQ-929 [always] Placements (engineering) shall keep the v1 rules (median ≤ highest, % placed, recruiters, year) and add `news`: 0–5 items `{headline, date, source}`.
- REQ-930 [always] Updates shall be items `{kind (exam_date / form / result / admission / notice), title, date, link}`.
- REQ-931 [unwanted] If an Updates link is not on an official domain (gov.in, nic.in, ac.in, edu.in, nta.ac.in, the college's own domain from contact.website), then the system shall reject that item.
- REQ-932 [always] Contact shall carry address, pincode, phone, email, website, admissions office and an optional `map {lat, lng}`.
- REQ-933 [always] All v1 truth rules shall apply to v2: no unsourced numbers, no money ranges / "approx" / USD, no placeholder or AI-style text, no duplicate points, "Not found" stored as "Not available", a failing story is not published while the others still go live, and a college with a head error is skipped.
- REQ-934 [event] When the owner gives a ZIP or a folder, the importer shall read every .json / .md / .txt file inside (ChatGPT ```json blocks allowed) and produce one batch report.
- REQ-935 [always] The batch report shall list per college: matched / created, stories published / held (with reasons), pictures kept / dropped, and flags (needs pictures, fewer than 3 rankings).
- REQ-936 [always] Engineering colleges shall match the 379 base colleges with the existing match rules. Medical colleges shall match a new medical base list by name + city. If there is no match, a new college is created with `stream` set.
- REQ-937 [always] `college.v1` files and the live v1 data shall keep working: v1 is mapped into v2 stories (about → about, courses → courses, campus_life → campus_life, etc.) and nothing that is live today disappears.
- REQ-938 [always] Re-import shall keep versioning: a new version goes live, the old one is kept with `live: false`, and identical data is reported "unchanged".
- REQ-939 [always] The API shall return v2 colleges with their stories, for both streams, through `GET /api/colleges/index?stream=` and `GET /api/colleges/{id}`. The existing callers keep working (engineering is the default).
- REQ-940 [always] Import shall stay CLI-only (no public import route).

## Quality requirements
```
Q-382  Tag: Trust.NoFakeFacts (breaks: trust)
       Scale: published numbers / claims without a source in a fixture batch with planted bad data
       Meter: backend tests with a bad-data fixture (unsourced fees, range money, AI text, non-free photo, non-official update link)
       Must: 0 published
       Plan: 0
Q-383  Tag: Data.NoLoss (breaks: lost stuff)
       Scale: live v1 colleges / sections missing after 39a
       Meter: before/after diff of /api/colleges/index and the 3 sample colleges
       Must: 0
       Plan: 0
Q-384  Tag: Ops.BatchSpeed
       Scale: seconds to check + import a 100-college batch (pictures excluded)
       Meter: timed fixture run
       Must: <= 60 s (estimate)
       Plan: <= 20 s
Q-385  Tag: Speed.Payload
       Scale: KB of JSON for one college with 12 stories (gzip)
       Meter: measure on the fixture
       Must: <= 40 KB
       Plan: <= 20 KB
```
