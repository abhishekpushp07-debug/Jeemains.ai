# Phase 128 evidence: Tamil Nadu ON + Karnataka (discovery)

Release: `release_p128.json` (`on: true` in the flip commit). Before the flip, TN was tested only through a preview-only `/tmp` marker; production never honours it.

## TN files: each classified from its own text (REQ-12801)
| File | Pages | What it is (as printed) | Used as |
|---|---|---|---|
| 25072025065324.pdf | 997 | Provisional rank list, MBBS/BDS 2025-26 (Government Quota): RANK, APPNO, NEET roll, NAME, community, NEET mark, com. rank | not served; no AIR printed (marks only), so there is no AIR→TN lookup (REQ-12805 optional, not offered) |
| 25072025064121.pdf | 102 | Provisional rank list, Govt school 7.5 % reservation | not served (same reason) |
| 18082025015708.pdf | 155 | MBBS/BDS (Management Quota) allotted on 18.08.2025 | MQ Round 1 |
| 24092025031752.pdf | 159 | MBBS/BDS (Management Quota) allotted on 24.09.2025, FROM/TO + Status | MQ Round 2 |
| 24092025032122.pdf | 655 | MBBS/BDS (Government Quota) allotted on 24.09.2025, FROM/TO + Status | GQ Round 2 |
| 24092025032550.pdf | 49 | MBBS/BDS (7.5 % Reservation) allotted on 24.09.2025 | 7.5 % Round 2 |
| 03112025085045.pdf | 672 | MBBS/BDS (Government Quota) allotted on 03.11.2025 | GQ Round 3 |
| 17112025002649.pdf | 20 | Notification 47 (17.11.2025) + the MQ stray-round allotment list | MQ Stray Round |

The 2025 GQ Round 1 list was not stored in P125. The live site now lists only the 2026 cycle, so GQ shows Round 2 and Round 3.

## How it is shown (root's TN ruling)
- **Community, not seat category.** The lists print the candidate's COMMUNITY, not the seat's category. A GQ / 7.5 % row is "Last rank allotted to <community> candidates · GQ / 7.5 % · <round>", with the info note "TN list candidate ki community chhaapti hai, seat ki category nahi". The word "cut-off" is never used (tested).
- **Three separate groups,** each on its own rank list:
  - Government Quota: "TN merit rank (state)". A1 (ESIC) seats are a sub-quota.
  - 7.5 % Govt school reservation: "TN 7.5 % rank".
  - Management Quota: "TN Management Quota rank". NRI is a sub-quota, and the categories are as printed: Management Quota, Christian / Telugu / Malayalam Minority, CMC General / Staff, Minority Network.
- **Typed rank, GQ only.** The typed TN merit rank applies to GQ only. 7.5 % and MQ show a scale note and no fit band.
- **Tie ranks** print a letter suffix (701A). Rows keep the number for sorting; `printed_ranks` keeps the printed text, and the API sends it for the rows it returns.
- **Privacy.** Only aggregates are kept. No names, ARNO application numbers or roll numbers anywhere (test: no 9+ digit number and no `25UG…` in rows / colleges / categories).
- **Domicile:** the official link only (no domicile text in these files).

## Checks
- **Full-row check of the SERVED API** (`fullcheck128.py`, every course × seat type through the API): R1 78 / 78, R2 927 / 927, R3 556 / 556, STRAY 37 / 37, **0 mismatches** (closing, opening, count, tie suffix as printed).
  - The second reader is poppler `-bbox` words placed into the table's ruled cells. Each column is named by the header words printed inside it on that page.
  - Headers seen: GQ `SNO|GRANK|ARNO|NAME|COMMUNITY|T.MARK|FROM|TO|CATEGORY|STATUS`; MQ R2 has no COMMUNITY; 7.5 % has no CATEGORY; MQ R1 and Stray have no FROM / STATUS.
- **Independent tester's reader** (iteration 113): it found the tie-rank rows that both of my readers had dropped through the same digits-only filter. Fixed in the builder, both readers and the API. Iteration 115: 1598 / 1598 match the served API.
- **20/20 samples** (`spot_tn.json`): R1, R2, R3 and STRAY each 20/20 (poppler layout).
- **Memory:** the 997 / 672 / 655-page PDFs were streamed page by page (pdfplumber cache flushed), niced, under prlimit 2.5 GB, with checkpoints every 25 pages. 0 pod restarts.
- **Size / speed:** TN MBBS with no seat type is 13.9 KB gz. State pick → rows at 4× CPU: median 455 ms on the preview (iteration 113).
- **Snapshot (Q-12803):** `snap126.py diff` = 0 (MH / BR / KL / WB / MCC / JEE unchanged).
- **Hint flags** (`hint_flags.json`, internal): 294 TN hint lines, 195 numbers checked, 31 flags over 15 %, all reviewed:
  - 25: the hint's CSV row puts quotas, categories and AIR side by side.
  - 2: the number belongs to another college on a multi-college line.
  - 2: NEET marks figures.
  - 2: CSV cells run together.
  - Official values kept; nothing is shown.
- **Independent tests:** iteration 113 (2 HIGH: tie ranks; the group snapping back on a seat-type reload), iteration 114 (the API dropped `printed_ranks`), iteration 115 (all pass).

## Karnataka (REQ-12808/12810)
- **Retry** (`ka128.py`) of every KA official URL: pod with 60 s connect / 120 s read, then Wayback of the exact URL. The crawl tool is not counted as a source. Each outcome is on its register row as `tries.p128_retry_*`.
  - Every `ugcet2025` / `ugneet2025` allotment and cut-off file still times out from the pod and has no Wayback capture.
  - One CDX capture under `ugneet2025/` was fetched and stored (sha 6603bee2c822…): a 2-page Kannada KEA notice dated 14-07-2025. It has no allotment rows, so it is not used. `kea.kar.nic.in` returned a 133-byte redirect stub.
- **Result:** Karnataka stays **Not published yet**, with the official link and the reason that the files time out and have no Wayback capture. No Kannada header help was needed ($0 spent; nothing to map without originals).
- **Full suite after the flip:** 2038 passed, 49 skipped. Two failures, both resolved:
  - test_phase2 exam_tags did not yet allow the 4 'p133 orphan fix' quarantines (iteration 133). The allow-list was updated and the test passes.
  - test_phase118_public PIN-reset flow: the daily PIN-reset cap (10 per network per day) was used up by repeated suite and tester runs today. This is the cap working as designed, not a regression; it passed in the earlier runs today.
- **AIR→TN lookup (root, iteration 134):** both TN rank lists (25072025065324 GQ, 25072025064121 7.5 %) print only RANK, APPNO, NEET roll, NAME, community, NEET MARK and community rank. No NEET AIR is printed on any row, so there is no exact 'Official TN list: AIR a → TN rank k' lookup; the typed TN merit rank stays the only input.
