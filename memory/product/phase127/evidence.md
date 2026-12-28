# Phase 127 evidence: Maharashtra later rounds + West Bengal + Gujarat (discovery)

Status: built behind `data/rank/neet_state/release_p127.json` (`on: false`). Nothing is student-visible until the flip commit.

## What was found (REQ-12701, JRN-12705)
- **Maharashtra.** State CET Cell's NEET-UG 2025 portal (`medicalug2025.mahacet.org/NEET-UG-2025/login`, linked from `cetcell.mahacet.org` → CAP 2025-26) links every 2025 MBBS/BDS list on the Cell's own bucket (`statecetcell.s3.ap-south-1.amazonaws.com/Notifications_UG25/`). These files count as official because the official portal links them; the portal page itself is stored as provenance (`linked_from` on each register row).
  - Fetched and stored (pod) in `research-cache/state-quota-2025/MH/`, with sha256 in `register.json`:
    - CAP Round 2 (927 pages), CAP Round 3 (873 pages), Stray CAP Round 1 (649 pages)
    - Govt. Stray CAP Rounds 2 and 3 (1 page each)
    - BDS Special Stray CAP Rounds 1–3 (1 page each)
    - Seat matrices R2–R4
  - DMER's own site (and its Wayback CDX) has only the R1 files. 40 file-name guesses for later rounds on dmer.maharashtra.gov.in returned 0 hits.
- **OCR (REQ-12702).** The image-only `cdnbbsr.s3waas…/2025/06/2025061472.pdf` was read with local tesseract ($0): 16/16 pages at 200 dpi. It is NTA's national press release of 14 June 2025 declaring the NEET (UG) 2025 results.
  - Cycle confirmed 2025.
  - Rejected as a state-quota source: it has no Maharashtra rows. Recorded in its register row (`ocr`).
- **West Bengal.** The 3 WBMCC allotment results stored in P125 (484 / 509 / 551 pages, candidate-wise, no names printed).
- **Gujarat (REQ-12709).** Every UG 2025 file is on `medadmgujarat.ncode.in`. Each URL was tried three ways: the pod (ConnectTimeout), the crawl tool (ERR_TUNNEL_CONNECTION_FAILED) and Wayback (no capture; the archive was also offline during this phase).
  - Files tried: R1–R6 "Last Rank" (`r1_/r2_/r3_last_merit_mopwise.pdf`, `ROUND4_last_merit_mopwise.pdf`, `r5_…`, `R6_…`) and the final admitted lists.
  - The exact titles on the official archive page are: "Last Rank" (Round 3, 4, 6), "Last Rank (Updated on 24-12-2025 11:00 PM)" (Round 5), "Final Admitted list MBBS and BDS 2025", "Institute Wise Result", and "Rank Wise Result".
  - Gujarat stays **Not published yet**, with the official link and this reason (`index_p127.json`).

## How each value is built (REQ-12703/12705)
- **Closing rank.** "Last rank allotted" is the highest AIR holding a seat for each college + course + quota + category (WB), or for each college + seat type (MH), in that round's official list. It is labelled per round: "Last rank allotted · <round> · official allotment/selection list". The frontend shows it in the source line.
- **What each list contains.** These lists are cumulative:
  - WB Rounds 2–3 include Retained / Upgraded / Not Upgraded seats.
  - MH CAP Rounds 2–3 and Stray Round 1 list every seat holder (the "(Ret.)" and "(No Pref)" suffixes are printed).
  - The Govt. stray rounds 2–3 and the BDS special strays list only their own few allotments. So the MH default round is **Stray Round 1**, the latest complete round. S2, S3 and BS1–3 stay in the switch, and the BDS-only rounds show only for BDS.
- **Privacy.** Only aggregates are stored (closing, opening, count). Names, roll numbers and application / form numbers are read past and never written (test: no 9+ digit number in rows / colleges / categories; `register.md` privacy hits 0).
- **Byte-equal history.** MH R1 is byte-equal: `MH_p127.json.gz` copies P111's R1 rows unchanged (asserted in `mh127.py` and in the test).

## Checks (root's iteration-132 rule: a full-row check by a header-driven second reader, 0 mismatches)
`fullcheck127.py` → `fullcheck.json`. Every served value is compared with every printed cell, both ways:

| State | Rounds | Build reader | Second reader (header-driven) | Mismatches |
|---|---|---|---|---|
| MH | R1, R2, R3, S1, S2, S3, BS1, BS2, BS3 (2339 / 2334 / 2407 / 2422 / 22 / 10 / 6 / 1 / 1 cells) | pdfplumber words, x of each page's "G / Cat. / Quota / Code" | poppler `pdftotext -bbox` word boxes, x of each page's "Quota / Code" | **0** (closing, opening, count) |
| WB | R1, R2, R3 (304 / 311 / 313) | pdfplumber table cells | poppler layout text, column bands from each page's header row | **0** |
| KL | P1, P2, P3 | poppler layout, header-driven | pdfplumber text, header-driven, plus the tester's `p126_spot.kl_table` | **0** |
| BR | R1, R2, R3, STRAY | poppler (R1) / poppler layout | poppler layout + header column order (R1), pdfplumber words with header x-bands | **0** |

- **20/20 samples:** WB 20/20 ×3 (pdftotext on the page holding the last allotted rank). MH (`spot_mh.json`): R2, R3 and S1 each 20/20; S2 20/20; S3 10/10; BS1 6/6; BS2 1/1; BS3 1/1 (all rows when a round has fewer than 20).
- **Memory (Q-12705):** the WB PDFs were streamed page by page (pdfplumber cache flushed), niced and run under prlimit 2.5 GB, with checkpoints every 25 pages. 0 pod restarts.
- **Size (REQ-12714):** the largest view is MH MBBS with no seat type, 24 KB gz. That answer seeds the picker, so it carries the latest round's rows; with a seat type it is 6.5 KB. WB: 10 KB / 3.7 KB. All views ≤ 60 KB gz.
- **College match (REQ-12711):** see `match_and_flags.json`.
  - WB: 2 of 45 colleges matched, against our 3 West Bengal medical colleges. IPGMER is a reviewed alias; Medical College Kolkata is exact.
  - MH: 0 new matches for the 3 colleges new after R1.
  - The rule is now symmetric (a city name alone never matches). The rest show under the official name. The catalog gap is P130 pocket work.
- **Hint flags (REQ-12712, internal only):** WB has 2 flags. Both are numbers for CNMC / Jalpaiguri on a three-college hint line that the matcher tied to Burdwan; Burdwan's own hint is within 15 %. The official values were kept. MH has 0 flags.

## Independent tests and the flip (REQ-12713)
- **Iteration 111** (preview-only `/tmp` marker; the flag stayed off): the data passed. The tester re-derived every WB and MH row from the PDFs with their own header-driven parser: 0 mismatches. Four UI issues were found and fixed:
  - Seat types are now listed per course, and a known-but-empty seat type answers ok with no rows, so the strips stay and the round shows "Not published".
  - One request per state pick, with the state's default seat type.
  - MH CAP Round 1 has its round line, and every MH row says "Last rank allotted".
  - The doubled "Domicile rules:" text is gone.
  The tester also fixed a duplicate row key (WB repeats the same college, category and round across quotas).
- **Iteration 112:** all four fixes pass. State pick → rows painted at 4× CPU on the web preview: WB median 580 ms, MH median 516 ms (≤ 600 ms).
- **Flip:** `release_p127.json` set `on: true`, in one commit. Older assertions superseded by P127 were updated (13 in total):
  - WB is now in the on-state lists.
  - MH has 6 MBBS rounds, with S1 as the default.
  - Old not-published probes for MH round R2/R3 now use R9.
  - The unknown-vs-empty seat-type rule changed.
- **Snapshot (Q-12703):** before the re-baseline, `snap126.py diff` showed exactly 2 diffs, MH MBBS and MH BDS (intended: new rounds). MCC, JEE and the rest showed 0. BR and KL are byte-stable (their files are unchanged in P127; test_phase126 / p132 pass). The baseline was then re-saved for later phases.
- **Full suite after the flip:** 2009 passed, 49 skipped, 1 failed. The failure was test_phase3 lock: a real bug. After ~33 repeat strikes inside 24 h, the PIN-lock backoff overflowed a timedelta and returned a 500. The exponent is now capped in features/accounts/limits.py; the re-run passed. bundlecheck118 ALL EQUAL.
