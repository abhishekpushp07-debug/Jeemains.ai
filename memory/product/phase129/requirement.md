# Phase 129: R5 Rajasthan, Madhya Pradesh, Uttar Pradesh, Punjab

Version: phase-129 (28 Dec 2026). Plan: [plan_v2_rank_first.md](../plan_v2_rank_first.md) P129 (West Bengal already done in P127). Rules: overview.md F-66, F-71, Phase 111 REQ-11101…11108, P126 REQ-12604/12606/12612/12618/12619/12620, P127 REQ-12703/12705/12713/12714 and P128 REQ-12812/12813 apply unchanged (full-row header-driven 0 mismatches before any flip; community vs seat category labelled honestly, as in TN).

## Goal
Every one of the four states is either ON with official 2025 rounds that pass the full-row check, or "Not published yet" with the exact missing documents. Nothing is shown from a non-official or 2024/2026 file.

## Inputs
- **MP (DME, dme.mponline.gov.in):** P125 stored `2025_DME_UG_DISPLAY FINAL RESULT_FR_V001_29.pdf` (198 p). Discover the earlier 2025 round results in the same official `DMEUG/2025/` folder and their Wayback captures.
- **UP (DGME, upneet.gov.in):** the live site shows 2026 only. Look for Wayback captures (Jul–Dec 2025) of the 2025 round result / allotment / cut-off PDFs on upneet.gov.in, dgme.up.gov.in and any official 2025 path.
- **RJ:** the 2025 counselling site (rajugneet2025.in) is dead. Use Wayback captures of it, but only if an official Rajasthan government page (rajmedical.org, medicaleducation.rajasthan.gov.in, rajasthan.gov.in) links that domain as the official 2025 counselling site. Store that linking page as provenance.
- **PB (BFUHS, bfuhs.ac.in):** Wayback captures (2025) of the MBBS/BDS round result / merit / cut-off PDFs.

## Functional requirements
- REQ-12901 [always] The system shall run every discovered URL for the four states through the 3-way fetch and add each outcome to `register.json` and `register.md`.
- REQ-12902 [unwanted] If a counselling domain is not a government domain, then the system shall accept it only with a stored official government page that names it as the 2025 counselling site (interpreted).
- REQ-12903 [always] The system shall confirm the 2025 cycle from each file's own text and reject 2024/2026 files with the reason.
- REQ-12904 [always] The system shall show each state's rank exactly as printed (AIR, state merit, or both as separate fields), never converted.
- REQ-12905 [always] The system shall label allotment-derived values "Last rank allotted · <round> · official allotment list", and label community-based values as in P128 when the list prints the candidate's category and not the seat's.
- REQ-12906 [always] The system shall show quota groups (Govt / Private / NRI / Management, as printed) separately, with fit bands only between same-scale ranks.
- REQ-12907 [always] The system shall pass the full-row header-driven comparison with 0 mismatches, plus 20/20, before a state's flag goes ON.
- REQ-12908 [unwanted] If a state's originals cannot be stored, then the system shall keep it "Not published yet" with the official link and the exact document titles to look for.
- REQ-12909 [always] The system shall copy each state's domicile note from official text with the source, or show only the official link.
- REQ-12910 [always] The system shall store no names, roll numbers or application numbers.

## Quality requirements
```
Q-12901  Tag: Data.FullRow (breaks: trust)
         Scale: served values differing from the official PDF (header-driven second reader)
         Meter: script over every served row
         Must: 0
         Plan: 0
Q-12902  Tag: Data.Provenance (breaks: trust)
         Scale: served rows whose file lacks an official URL (or an official page linking its domain) and a SHA-256
         Meter: register audit script
         Must: 0
         Plan: 0
Q-12903  Tag: Data.Privacy
         Scale: names / roll / application numbers in derivatives or API
         Meter: scan + test
         Must: 0
         Plan: 0
Q-12904  Tag: Regression.Rank
         Scale: diffs in MH / BR / KL / WB / TN / MCC / JEE Rank API vs before the phase
         Meter: snapshot diff
         Must: 0
         Plan: 0
Q-12905  Tag: Speed.StateView
         Scale: ms state pick → rows painted, 4× CPU, production export
         Meter: browser harness, median of 3
         Must: ≤ 600 ms
         Plan: ≤ 300 ms
```
AI budget: $0.
