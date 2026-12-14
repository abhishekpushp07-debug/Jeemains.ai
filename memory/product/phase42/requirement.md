# Phase 42: College data and storage system, research toolkit, the two 200-lists (25 pockets)

Version: phase-42. Program: [colleges_program/plan.md](../colleges_program/plan.md) (pocket list). Builds on 39a (v2 checker / importer / pictures), 39b (720 px mid, testdata) and 41 (`viewer/fields.ts` is the only reader).

## Goal
A data system made for us to build 400 colleges, one per pocket, fast and truthfully. It has a tab-native format, a checker that guarantees every tab fits one screen, a photo pipeline, a light API, research helpers that pull facts from official / open sources with their citations, the two ranked lists, and a pocket runner that turns "one college" into a repeatable checklist.

## Functional requirements
### Format and checker
- REQ-1006 [always] The checker shall accept `college.v3`: `sections[]` in the 12-section order, each with `tabs[]` (1–6). Each tab has a `kind` from the Phase 41 kinds (photo, band, tiles, ranks, list, route, big, chips, seats, links, plus table / quota as Phase 41 renders them), its fields, `sources[]` and `checked_on`.
- REQ-1007 [always] The checker shall enforce per-kind size limits that match the Phase 41 fit guard (e.g. ≤ 3 points on a band, ≤ 4 points on an info tab, ≤ 5 rows per table, caption ≤ 60, note ≤ 90, point ≤ 90 characters), so an accepted file always fits 340×720.
- REQ-1008 [always] The system shall map v2 and v1 data to v3 through one function. `viewer/fields.ts` shall read v3 directly, and v2/v1 colleges keep working through the mapping.
- REQ-1009 [always] All v2 truth rules shall apply per tab: sources on every fact tab, no ranges / approx / USD money, no AI-style or placeholder text, official domains for Updates, free photo licences only, "Not available" for unknowns.

### Pictures and storage
- REQ-1010 [always] Each photo tab shall carry one picture that goes through the existing pipeline (licence check → thumb / 720 / 1080 WebP + a tiny blur placeholder → object storage → credit), deduplicated by content hash across colleges.
- REQ-1011 [always] Picture URLs shall be content-hashed and served with immutable cache headers.
- REQ-1012 [always] The API shall serve a light cover payload first (`GET /api/colleges/{id}`: head, quick facts, section list with tab counts, hero) and sections lazily (`GET /api/colleges/{id}/section/{key}`). The viewer prefetches only the next section.
- REQ-1013 [always] The on-device cache shall keep the last 12 opened colleges (cover + opened sections), as Phase 40 does.
- REQ-1014 [always] A CLI shall roll a college back to any earlier version (`--rollback <id> [--to <version>]`), keeping all versions.

### Research toolkit (CLI, offline-safe, every output cited)
- REQ-1015 [always] The NIRF fetcher shall read the NIRF 2025 Engineering and Medical rank lists and each institute's NIRF data sheet (sanctioned intake, median salary, PhD numbers) from nirfindia.org, with the page / PDF URL as source.
- REQ-1016 [always] The Wikidata fetcher shall read established year, coordinates, official website, city / state and type (CC0), with the Wikidata item URL as source.
- REQ-1017 [always] The Commons finder shall list candidate photos for a college from its Commons category / search. Filters: free licence only; ≥ 1200 px wide; no logos, maps, documents or close-up portraits; teen-safe. It returns ranked candidates with licence and author, for the researcher to pick per tab.
- REQ-1018 [always] The Rank-data linker shall pull closing ranks for a college from our own Rank data (JoSAA / JEE Adv / COMEDK / WBJEE / BITSAT) with the data year, as the engineering Admission tables.
- REQ-1019 [always] The link checker shall validate every source and Updates link (HTTP status, official-domain rule) and report dead links.
- REQ-1020 [event] When an official MCC PDF (seat matrix / allotment) is given, the MCC reader shall extract AIQ closing ranks per college, quota and category. It is used only for rows it can verify against the PDF text, and the PDF URL is the source. (interpreted)
- REQ-1021 [always] Fee research rules shall be documented: only official fee notices / prospectus / NIRF data, with the year; never aggregator sites.

### Lists, index, home
- REQ-1022 [always] `data/colleges/lists/engineering_top200.json` shall list 200 colleges in order: NIRF 2025 Engineering 1–100, then the 101–150 band, then the 151–200 band (alphabetical inside a band). Each has its NIRF name, our id (matched or new), NIRF rank / band and a source URL.
- REQ-1023 [always] `data/colleges/lists/medical_top200.json` shall list 200 medical colleges in order: NIRF 2025 Medical 1–50, then the remaining AIIMS / JIPMER campuses (by year established), then India Today Best Medical Colleges 2025 order, then MCC 2025 AIQ round-1 General MBBS closing rank. Each has a rule tag and a source.
- REQ-1024 [unwanted] If a list entry can't be matched to a base id with certainty, then the system shall mark it "needs match" in the list and never merge it with a different college.
- REQ-1025 [always] The search index shall cover all colleges in both streams, with aliases (IITB, IIT Bombay, AIIMS Delhi, KGMU, CMC Vellore…), and answer within 50 ms on device.
- REQ-1026 [always] Colleges home shall stay smooth with 400+ colleges per stream (virtualised list; the Top rail per stream reads the list order).

### Pocket runner, QA and safety
- REQ-1027 [always] The pocket runner (`python -m features.colleges.pocket <list> <n>`) shall create a v3 draft for the college at position n, pre-filled from the toolkit (NIRF, Wikidata, Rank data, Commons candidates) with every pre-filled fact cited and every unknown left empty. It then runs check → import (preview) → QA sheet → report.
- REQ-1028 [always] The QA sheet generator shall screenshot every tab of a college at 340×720 and 390×844, light and navy, into one sheet per college, with fit and contrast results.
- REQ-1029 [always] A ranking refresh hook shall update only the rankings section of all colleges when NIRF 2026 is published, keeping versions.
- REQ-1030 [always] A shared exam Updates feed (JoSAA, JEE Main / Adv, NEET UG, MCC, state counselling) shall exist per stream, official links only, and the Updates section shall show it under the college's own notices.
- REQ-1031 [always] A backup/export CLI shall write all college data (all versions) and the picture manifest to one archive, and a verify command shall check it.
- REQ-1032 [always] Import stays CLI-only. Test fixtures stay test-marked and removable. No public write routes.
- REQ-1033 [always] Everything live today shall keep working: 379 base colleges, the v1 samples, Dream, Compare, Cut off / Rank links and the Phase 40/41 viewer.

## Quality requirements
```
Q-404  Tag: Trust.Fit (breaks: vertical scroll returns)
       Scale: checker-accepted tabs that fail the Phase 41 fit check
       Meter: generate 500 random accepted tabs at the limits → fit41 at 340×720
       Must: 0
       Plan: 0
Q-405  Tag: Trust.NoFakeFacts
       Scale: toolkit pre-filled facts without a source URL
       Meter: run the pocket runner on 10 list entries (5 eng, 5 med), inspect the drafts
       Must: 0
       Plan: 0
Q-406  Tag: Ops.PocketSpeed
       Scale: minutes from `pocket <n>` to a pre-filled draft + candidates (excluding human/agent research)
       Meter: timed on 10 entries
       Must: <= 5 min
       Plan: <= 2 min
Q-407  Tag: Speed.CoverPayload
       Scale: KB gzip of the cover payload
       Meter: measure on IIT Bombay + test-max
       Must: <= 8 KB
       Plan: <= 4 KB
Q-408  Tag: Data.ListQuality
       Scale: list entries with no source or ambiguous match not marked "needs match"
       Meter: list validator
       Must: 0
       Plan: 0
Q-409  Tag: Data.NoLoss
       Scale: live colleges / fields changed or lost
       Meter: before/after API diff
       Must: 0
       Plan: 0
```
