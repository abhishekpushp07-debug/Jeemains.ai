# Phase 127: R3 Maharashtra later rounds + West Bengal + Gujarat (discovery)

Version: phase-127 (28 Dec 2026). Plan: [plan_v2_rank_first.md](../plan_v2_rank_first.md) P127, re-ordered by root: West Bengal moves here from P129 because its 3 round files are already stored (P125), while Gujarat's host is blocked. Rules: overview.md F-66, F-71, Phase 111 REQ-11101…11108, and P126 REQ-12604/12606/12612/12618/12619/12620 apply unchanged.

## Goal
Maharashtra shows every official 2025 round we can prove (not only R1). West Bengal turns ON with Rounds 1–3. Gujarat is found through every official route and turned ON only if its originals can be stored and checked; otherwise it stays "Not published yet" with the exact missing documents.

## Inputs
- **MH:** P125 stored R1 files (`SellList-R1-MBBS-BDS.pdf`, `merit-grpa-r1-1.pdf`, `SeatMatrix-MBBSBDS-R1.pdf`) and the image-only s3waas `2025061472.pdf` (needs OCR). R2, R3 and stray files are **not stored yet**: discover them on the official hosts (dmer.maharashtra.gov.in, cetcell.mahacet.org, medical2025.mahacet.org, cdnbbsr.s3waas.gov.in DMER folders 2025/08–2025/12) and Wayback captures of those exact official URLs, through P125's 3-way fetch.
- **WB:** P125 stored WBMCC Round 1/2/3 allotment PDFs (484/509/551 pages, candidate-wise) + the official archive page.
- **GJ:** official archive page medadmgujarat.org/ug/Archive_MD_2025.aspx (stored); the ncode.in files time out. Try every official mirror and Wayback for the exact URLs, and any other medadmgujarat.org path linked from the archive page.

## Functional requirements
- REQ-12701 [always] The system shall run the P125 3-way fetch (pod → crawl tool → Wayback) on every MH R2/R3/stray and GJ R1–R6 official URL it discovers, and add each to `register.json` with its outcome.
- REQ-12702 [always] The system shall OCR the image-only MH PDF with a local OCR tool ($0) and confirm or reject its 2025 cycle from the OCR text.
- REQ-12703 [always] The system shall derive each closing rank from an official allotment list as the last (highest) AIR allotted per college, course, quota and category, labelled "Last rank allotted · <round> · official allotment list" (interpreted).
- REQ-12704 [always] The system shall keep the existing MH R1 rows byte-equal (snapshot test).
- REQ-12705 [always] The system shall store derived aggregates only: no names, roll numbers or application numbers from any candidate-wise list.
- REQ-12706 [always] The system shall serve West Bengal Rounds 1–3 with AIR as printed, the WBMCC quota and category names as printed, and the source line "WBMCC · <round> · 2025".
- REQ-12707 [state] While Maharashtra or West Bengal is chosen, the system shall list only the rounds that pass 20/20, with the latest selected.
- REQ-12708 [optional] Where Gujarat originals are stored and pass 20/20, the system shall serve them labelled "Gujarat merit no. (state)" as printed.
- REQ-12709 [unwanted] If Gujarat originals cannot be stored, then the system shall keep Gujarat "Not published yet" with the official link and the exact document titles in `register.md`.
- REQ-12710 [always] The system shall copy the MH, WB and GJ domicile notes from official text with the source, or show only the official link.
- REQ-12711 [always] The system shall match college names to our medical college ids where our catalog has the college, and show the rest under the official name (no silent drops).
- REQ-12712 [always] The system shall flag internally every value >15 % off the `sq2025_hints` value and record each review outcome.
- REQ-12713 [always] The system shall ship all new data behind release flags OFF until 20/20 and an independent test pass, then flip in one commit (Deploy can happen at any moment).
- REQ-12714 [always] The system shall keep each state view ≤ 60 KB gz and lazy-loaded per state.

## Quality requirements
```
Q-12701  Tag: Data.SpotCheck
         Scale: random rows matching the official file per served round (allotment-derived rows: the last allotted rank re-found in the PDF with the second reader)
         Meter: spot-check script, pdftotext -layout, 20 rows per round
         Must: 20/20
         Plan: 20/20
Q-12702  Tag: Data.Privacy (breaks: exposure)
         Scale: names / roll / application numbers in derivatives or API
         Meter: scan + test
         Must: 0
         Plan: 0
Q-12703  Tag: Regression.Rank
         Scale: diffs in MH R1 / BR / KL / MCC / JEE Rank API vs before the phase
         Meter: snapshot diff
         Must: 0
         Plan: 0
Q-12704  Tag: Speed.StateView
         Scale: ms state pick → rows painted, 4× CPU, production export
         Meter: browser harness, median of 3
         Must: ≤ 600 ms
         Plan: ≤ 300 ms
Q-12705  Tag: Ops.Memory (breaks: preview outage)
         Scale: pod restarts while parsing the 500-page WB PDFs
         Meter: supervisor log
         Must: 0
         Plan: 0
```
AI budget: $0.
