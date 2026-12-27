# Phase 111 · L5 NEET state quota A (UP, MH, KA, TN, RJ) — evidence (26 Dec 2026)

**Result: Maharashtra is ON (20/20). UP, Karnataka, Tamil Nadu and Rajasthan stay OFF**, each with its reason and official link, because wrong data is worse than none.
AI spend: **$0**. The $6 reserve approval was not used: everything was parsed in code.

| State | Body | Status | Why |
|---|---|---|---|
| Maharashtra | State CET Cell | **ON** | Official CAP Round 1 provisional selection list (MBBS/BDS, NEET(UG)-2025-26, printed 13/08/2025), parsed, validated and spot-checked 20/20 |
| Uttar Pradesh | DGME UP | OFF | `upneet.gov.in` cannot be reached from our server (connection timeout, checked twice). No official file → no data |
| Karnataka | KEA | OFF | `cetonline.karnataka.gov.in` / `kea.kar.nic.in` time out from our server (geo/IP-restricted). No official file → no data |
| Tamil Nadu | Selection Committee, DME TN | OFF | The site reaches us but only lists the **2026** cycle; its 2025 allotment files aren't linked (Archives had none). A 2026 file must not stand in for 2025 |
| Rajasthan | Rajasthan NEET UG Medical & Dental Admission Board | OFF | `rajmedical.org` / the 2025 portal can't be reached from our server |

## Maharashtra: how the data was made (REQ-11101..11109)
- **Source** (stored privately in Emergent Object Storage, `witcards/state-quota/2025/MH/f40b0a296ef2f001.pdf.*` + manifest):
  - URL: `https://dmer.maharashtra.gov.in/wp-content/uploads/2025/08/SellList-R1-MBBS-BDS.pdf`
  - fetched 2026-12-26 19:29Z
  - sha256 `f40b0a29…3bf7`, 4,415,514 bytes, 1,106 pages
  - The file holds candidate names and roll numbers. **None of that is stored**; only per-college aggregates are.
- **Parse** (`phase111/mh_parse.py`): pdfplumber word positions. The columns come from the file's own header (G / Cat. / Quota / Code), so the candidate's category can never be mistaken for the seat type.
  - **38,372 rows, Sr 1…38,372 with 0 gaps, 0 unparsed rows**
  - 10,815 allotted; 27,557 "Choice Not Available"
- **Schema** (`data/rank/neet_state/MH.json.gz`, 28 KB gz, format `neet-state.v1`):
  - rows `[college, course, quota, seat type, round, closing, opening, allotted]`
  - each college keeps its official name and our id (or null)
  - also stored: rank label, rule, rounds, source, domicile, legend
- **Closing / opening:** the highest / lowest **AIR** allotted in CAP Round 1 per college × seat type. The label is the file's own ("AIR: All India Rank") and is never converted. `(EMD)` / `(EMR)` are the list's EarMarking Donor/Receiver markers, so they are folded into their base seat type (OPEN's closing includes reserved-category students who took OPEN seats on merit).
- **Seat types:** the list's own codes (OPEN, OBC, SEBC, SC, ST, EWS, VJA, NTB, NTC, NTD, DEF1-3, HA, PWD-*, I.Q., Min, W…), with the official Legends text alongside.
- **Domicile:** copied from note 3 of the official list, with the source link. The full rules are in the CET Cell brochure (its link is shown).
- **College matching (REQ-11104):** all 94 colleges (64 MBBS, 30 BDS) are listed, none silent: `phase111/mh_college_match.md`.
  - **3 proven matches:** Tilak MC → LTMMC, GSMC → Seth GS MC & KEM, Nair MC → Topiwala National MC.
  - GMC Mumbai is ambiguous with our record, so it stays under its official name.
  - The other 90 are not in our medical list (it has 8 Maharashtra colleges) and are shown under the official name.
- **20/20 spot-check (REQ-11107):** 20 random cells (14 MBBS, 6 BDS). Each closing AIR was re-derived with a **second, independent reader** (poppler `pdftotext -layout`) over all 1,106 pages: **20/20 equal**. The one first-run miss was a reader whitespace artefact ("PWD-OPEN   PH"); the data was right.
- **Not published (REQ-11106):** rounds 2+ aren't in the file → `not_published` + official link. So are an absent seat type and an OFF state.
- **Release flag (REQ-11108):** `index.json` `on`, per state. MH went ON only after 20/20.
- **API (REQ-11105):**
  - `GET /api/rank/neet/state?state=&course=&quota=&category=&round=`
  - `/api/rank/neet/state/meta`
  - `/api/rank/neet/state/college/{id}`

  The OPEN MBBS view is 10.3 KB raw / **3.0 KB gz**.
- Tests: `tests/test_phase111.py` (4).

## Lessons
- A heavy single process (a full-PDF pdfplumber text pass) restarted the container once. The spot-check now uses poppler, which streams.
- Where an official site is unreachable or only shows another year, the state stays OFF. It is never filled from aggregators.
