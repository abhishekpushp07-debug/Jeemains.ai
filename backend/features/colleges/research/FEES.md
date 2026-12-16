# Fee sources for college pages (Phase 42b, REQ-1021)

These rules cover every fee value on a college page: tuition, hostel, mess, one-time, caution deposit, bond and
stipend. The checker already enforces the format: money as `{"inr": n}`, no ranges, no "approx", no USD, and monthly
money only for a stipend. This page says **where** a fee may come from.

## Allowed sources (in this order of preference)
1. **The college's own official fee notice or fee structure** for the admission year, on the college's own domain
   (for example `iitb.ac.in`, `aiims.edu`) or on a `gov.in` / `nic.in` / `ac.in` / `edu.in` domain.
2. **The official prospectus or information bulletin** for that year: the college's own, or the counselling body's
   (JoSAA / CSAB, MCC, a state counselling authority such as KEA / COMEDK / MCC-state).
3. **The college's NIRF data sheet** (`nirfindia.org/nirfpdfcdn/<year>/pdf/...`). It does not list tuition, but its
   numbers can support a fee page (intake, reimbursement counts). Use it only for what it actually states.
4. **A state or central government order (G.O.) or fee regulatory committee order** that fixes the fee for that
   college and year (for example a state Fee Regulatory Committee PDF).

## Never
- **Aggregators and coaching or news sites:** Shiksha, Careers360, CollegeDunia, Collegedekho, Getmyuni, Jagran Josh,
  Zollege, Embibe, any blog, YouTube, Quora or Reddit, and Wikipedia for money. Not even "to check", and not as a
  second source.
- **Fees from another year, presented as the current year.** A fee always carries its year. If only an older year is
  published, write that year (`"year": 2024`) and say so on the tab; never roll it forward.
- **Our own estimates, averages, totals of parts we did not see together, or a number read off an image** that we
  cannot cite as text.
- **Ranges ("1–2 lakh") or "approx".** If the official notice gives a range for different courses, write one row per
  course or category as the notice shows it.

## How to record a fee
- **One value, one source:** `"sources": ["<official PDF / page URL>"]`, plus `"checked_on": "YYYY-MM-DD"` (the day
  you read it) and the fee's academic year.
- **Per year or one time:** say which, exactly as the notice does. Tuition and hostel are per year. One-time
  admission charges go in the one-time row. Per-semester figures go in the row label, never doubled.
- **Different fees for different people** (category, quota, state / outside state, NRI): one row each, labelled as
  the notice labels them.
- **Not published:** leave it "Not available". Never guess, and never copy from an aggregator to fill the gap.
- **Cache the PDF or page** with the research tools (`features/colleges/research/net.py`, cached under
  `backend/data/colleges/research_cache/` with the fetch date), so a later check can show what the page said.

## Group-level fees (Phase 43a, `research/fees.py`, `data/colleges/group_fees.json`)
- One official document's fee for a whole group (all IITs, all NITs, MCC's list for central / deemed medical colleges),
  shown on each member's Fees tab as one list with the group named in the note ("Same for all IITs") and the year.
- It is used only when the document is on an allowed official domain, can be read as **text** through net.py (cached,
  polite, a refused host never worked around), and the stored `quote` is found in that text. Otherwise the Fees
  section says "Not available" with the college's Official website link.
- **State on 15 Dec 2026: none usable.** IIT: education.gov.in and pib.gov.in refuse us (HTTP 403); the MHRD letter
  of 8 Apr 2016 is only a scan (iitk.ac.in) or a garbled OCR layer (fees.iitm.ac.in); the IIT Council minutes name the
  item but not the amount. NIT: education.gov.in refuses us; the NIT Council minutes do not state the amount as text.
  MCC: publishes no fee list (its notices say each college gives its own fee structure). The way in for 43b: a person
  downloads the official page / PDF by hand and adds it with `python -m features.colleges.research.net --add URL FILE`,
  then sets `status: usable` with the exact quote; `python -m features.colleges.research.fees check` re-verifies it.

## Who checks
- The pocket runner (Phase 42c) and the link checker
  (`python -m features.colleges.research.links --drafts <file>`) flag fee sources that are dead.
- A reviewer refuses any fee whose source is not on the allowed list above.
