# Phase 51 report (15 Dec 2026): PARTLY DONE. Pockets a, f, h, i, j (part) and k are done; b, c, d, e and g are NOT started.

Engineering is untouched (Q-494 0). No photos changed. The database only gained the two held colleges imported under h (medical). Metro was not restarted by
me. No memory-heavy jobs ran (most of the time at most 2 browsers in parallel, all under nice, pdftotext only).

## Done
**a) Phase 50 fixes + stale checks.**
- No-photo medical hero at 340×720: the monogram now sits at the top (48 px, below the safe area) and the hero is 440 px.
  The name + chips no longer overlap it. Measured on KGMU / DY Patil: text top 146 px is below the monogram's last line.
- Apostrophes: "King George`s" → "King George’s" and "Siksha `O` Anusandhan" → "Siksha ‘O’ Anusandhan". This is done when
  a medical name is served (index + college), medical only; stored rows are unchanged.
- Saved checks rewritten for live NEET:
  - `p28-placeholders-layout-340`: NEET Rank grid, Cut off and College world at 340 px, no overflow.
  - `p39b-neet-medical-dream`: the in-place sections (fees / clinical / updates read through the card).
  - `rank-neet-soon` (already live-NEET).

**f) Updates (NEET / MCC + state counselling).** Every live medical college now has a published Updates section, built by
template from official links only:
- the shared NEET (NTA) / MCC feed;
- the MCC 2025 result PDF read for that college;
- its state's counselling site when the college has state-quota seats and the link answered 200.

The sentences are in the template file. 18 tabs were added, and they pass the Q-488 checks.

**i) Speed table, ONE environment** (this container, web export, 4× CPU + Fast 3G; `phase49/proof/timings_p51*.json`,
`phase50/proof/inplace_p51.json`):

| | Must | Phase 50 build | Phase 51 build |
|---|---|---|---|
| cold open (median) | ≤ 1000 ms | 1,146 | **1,084 – 1,116 ✗** |
| cached open (median) | ≤ 300 ms | 431 | **299 – 318 (borderline)** |
| first photo, cold | ≤ 1200 ms | 1,148 | **1,092 – 1,123 ✓** |
| in-place open p95 | ≤ 150 ms | 86 | **58 ✓** (n = 45) |

Two speed changes were made:
1. The college page paints the hero first and the body one frame later (cached 431 → ~300).
2. The medical-only code (hero chips, Your chance, in-place reader, presented tabs, NEET links) moved into its own lazy
   chunk. The Colleges screens chunk went from 102 KB to 45 KB.

Cold open is still about 100 ms over budget here. A request trace (proof/net51.mjs) shows each cold open is one 2–3 KB
gzipped cover request at the emulated 562 ms round trip, ~200 ms of JS before it and ~300 ms of render after. Tried and
kept: medical parts in their own lazy chunk (screens chunk 102 → 45 KB), body one frame after the hero (cached 411 → 299),
route-chunk prefetch on Colleges home idle (web only; removes the route chunk from the first open). Asking for the cover
from the route file changed nothing (1,106). The Phase 49 build measured in this same container was 1,146, so today's
container is slower than Phase 49's; on the Android APK routes are not split at all.

**j) Checks (part).**
- `medical_check_50.py`: Q-488 0 failures (161 tabs), Q-491 163 links 0 mismatch, Q-494 0 differences (100 engineering
  colleges, 1,200 sections).
- qa.py on all 20 live medical in both modes: story 776 / in-place 696 tab checks, 0 failing.
- release `r-a725029604a39f94` (NEET dataset with the IPGMER tie, template with the Updates lines): `release check` ok, every sha256 matches; double-load test passes.
- tsc / eslint clean.
- `batch_workflow.md`: medical standing rules added (template-only words, MCC dataset rules, memory rule, the MCC 403 note,
  per-batch checks).

**h) Held colleges, retried once.** New official type source: NMC's final MBBS seat matrix
(nmc.org.in/whats-new/download/1870, its management column). nmc.org.in was added to `official_hosts`; each quote is
re-found by the verifier.

| College | Phase 48 hold | Retry result |
|---|---|---|
| **CMC Vellore** | type unsettled | **imported**: Private (NMC row TN/008/P/4). Sections: rankings, courses, opportunities, updates. Not in MCC's lists (own counselling). |
| **IPGMER Kolkata** | type unsettled | **imported**: Government (NMC row WB/014/G/1). Sections: about, rankings, courses, opportunities, updates and a Cut-off from the MCC rows. MCC calls it "INST OF PG MED EDU & RESEARCH,KOLKATA" (hand-checked tie, `neet_build.MANUAL_TIES`). |
| SGPGI | type unsettled | still held: no MBBS row in NMC's matrix, no other official type line |
| Sree Chitra | type unsettled | still held: short name 65 letters (> 60); its own site's brand line can't be read |
| PGIMER, KMC, KIIT | too thin | still held: 5 sections with a Wikidata item (the rule wants more) |

AI calls: 0. Live medical colleges are now **20**; all checks below include the two new ones.

## Q-495..502
| Q | Must | Result |
|---|---|---|
| Q-495 photo slots (≥ 3 own-photo slots incl. main building / academic) | ≥ 50 % | **0 %**: slots not built (pocket b) |
| Q-496 bad live photos | 0 | 0 new photos this phase (the Phase 48 vision-checked photos unchanged) |
| Q-497 official tuition + year | ≥ 60 % | **10 %** (2 / 20, the stored ones): pocket e blocked (MCC 403), not done |
| Q-498 fee amounts not verbatim official | 0 | 0 (no new fee amounts) |
| Q-499 published sections per college | ≥ 10 median | **7** (was 6; + Updates) |
| Q-500 representative images misused | 0 | 0 (none made) |
| Q-501 AI $ per college | ≤ 0.50 | **$0** |
| Q-502 cold / cached / first photo / in-place | ≤ 1000 / 300 / 1200 / 150 | **1,106 ✗ / 299 ✓ (runs 299–318) / 1,108 ✓ / p95 56 ✓**: one quiet environment, final build /tmp/web51b |

## NOT done (next session), and why
- **b) Vision photo slots** (main building / academic / hospital / hostel / mess / library / sports / auditorium) and
  slot-ordered Campus: not started.
- **c) Openverse source:** not started.
- **d) Representative image set** (one-time generation, object storage, badge): not started, $0 spent.
- **e) Official fees:** blocked at the first source. mcc.nic.in (College Information) answers HTTP 403 to our server
  (robots.txt too), so MCC fee pages can't be read; only its CDN files can. The college's own notices / prospectus and
  state brochures need per-college research (1 search + 2 reads each).
- **g) Hostel life + Campus life:** not started (needs b–e).
- **Q-495..Q-501 therefore stay at their Phase 50 values** (no slots, no fees, no hostel / campus life); only Q-502 was
  measured.

## $ this phase
Vision $0, image generation $0 (not started).

## Restarts
- **Backend (Phase 51, mine):** 15:40, 15:42, 16:00, 16:03, 16:08, 16:44 UTC, each to load presenter changes (names, Updates, admission from MCC rows, the Updates gating).
- **Metro:** not restarted.
- **Container:** no restart since 13:50 UTC. Heavy jobs ran at nice, at most 3 QA browsers at a time.

## Tests after the fixes
- Independent tests: iteration_65 (hero overlap still on 5 long-name colleges; p39b assertion stale), then iteration_66: all pass. A last LOW from 66 (empty quick-facts / Your-chance wrappers leaving ~50 px gap on plain medical pages) is fixed: those wrappers render only with content, medical only; checked at 340.
- Hero fix: no-photo medical hero now has a spacer under the monogram and grows with the name (min 440). 340x720: monogram ends 135 px, type line starts ≥ 172 px, no clipping on PGIMER, IPGMER, VMMC, Saveetha, Sri Ramachandra, KGMU, DY Patil, CMC.
- Updates gating: Updates only for a college tied to the MCC dataset that has a section of its own. Kalinga, KMC and PGIMER keep their Phase 50 page; CMC (not in MCC) has none.
- Backend suite at nice: 588 passed, 2 skipped (14:47); test_phase51_medical.py 5/5 after the gating change; release + double-load tests pass.
- qa.py: 20 live medical colleges, story 776 tab checks 0 failing, in-place 696 tab checks 0 failing. Q-488 checklist 0 failures. Engineering 100 colleges: 0 different.
- Saved checks: p28-placeholders-layout-340, p39b-neet-medical-dream (now live in-place), rank-neet-soon: PASS.

---
# Phase 51 continued (15 Dec 2026, pockets b, c, d, e, g + root's decisions)

## Q-495..502 (final)
| Q | Must | Result |
|---|---|---|
| Q-495 own photos in ≥ 3 slots incl. Main building / Academic | ≥ 50 % | **15 % ✗** (3 / 20: AIIMS Delhi, BHU, NIMHANS). Commons is the only source left (Openverse blocked, below) |
| Q-496 bad live photos | 0 | tester (iteration_67) flagged 1: BHU "Broacha bhu" (a science hostel) → excluded and BHU re-published; 2 borderline road / traffic shots kept (Madras gate, GH Chennai) |
| Q-497 official tuition + year | ≥ 60 % | **25 % ✗** (5 / 20: AIIMS Delhi, Madras (Phase 48) + CMC Vellore, Amrita (Kochi), SOA (IMS & SUM) new) |
| Q-498 fee amounts not verbatim official | 0 | **0**: `medical_fees check` ok for all 3 new (quote + amount + year found, official host) |
| Q-499 published sections per college | median ≥ 10 | **9 ✗** (was 7; + Hostel life, Campus life, 3 Fees) |
| Q-500 representative images misused | 0 | **0**: 116 representative tabs, all badged and in Hostel / Campus life only; checklist + tester |
| Q-501 AI $ per college | ≤ 0.50 | **$0.084** (vision slots $0.0695 for 148 calls = $0.0035 / college + the one-time image set $1.608 / 20) |
| Q-502 hero / cached / first photo / in-place | ≤ 1000 / 300 / 1200 / 150 | **378 ✓ / 293 ✓ / 1,115 ✓ / p95 61 ✓**; tap → first section cold 1,112 (reported, root's decision) |

## b) Photo slots (REQ-1177/1178)
- `research/medical_photos.py`: the vision check returns only a slot enum + 3 booleans; the file name settles the slot when
  it names the place (ward / OPD → Hospital); ≤ 2 per slot; slot order; caption "Hospital · <file name>".
- Medical-only file filter (engineering's `pictures.SKIP` stays frozen; its bare "graph" also matched "photograph", which
  had hidden e.g. all 12 AIIMS Bhopal files).
- Applied to all 20 live colleges (snapshot `/tmp/before51b` first); 3 live photos withdrawn (Amrita engineering school,
  SRM biotech block, NIMHANS duplicate) and BHU Broacha hostel excluded by hand. Slot report: `proof/slots51.json`.
- Medical index rows now carry the first Campus photo as `hero_thumb` (instant hero without a layout jump).

## c) Openverse: NOT used
`https://api.openverse.org/robots.txt` disallows `/v1/images/` for `User-agent: *` (and all AI agents). Our rule is to
never bypass robots.txt, so no Openverse request was made. A registered client uses the same disallowed path. Owner / CTO
call needed if the API terms should override robots.

## d) Representative set (REQ-1181/1182)
12 images (hostel room, hostel corridor, mess, late-night study, hospital corridor, white-coat ceremony × government /
private), generated once (gemini-3-pro-image-preview), no people / text / logos / gore; stored in object storage as
WebP thumb / 720 / 1080 (`research/representative.py`, college_drawings `generated: true`). Shown only in Hostel life /
Campus life, with the "Representative image" badge on the photo and "Representative image, not this college" under it;
only for a slot the college has no own photo of. **One-time $1.608** (ledger kind "images").

## e) Fees (REQ-1183)
MCC's CDN has no fee PDF (MCC says fees are on the colleges' sites); mcc.nic.in stays refused (never bypassed).
`data/colleges/medical_fees.json` + `research/medical_fees.py check` (verbatim quote, amount inside it, year quote,
official host). New: CMC Vellore (prospectus 2025-26), Amrita Kochi (2026-27), SOA IMS & SUM (AY 2025-26). Not found
(each with its reason in the file): DMIHER (scanned PDF), DY Patil (403), Saveetha (no year), KGMU (script-only), AIIMS
Rishikesh (image annexure), JIPMER (TLS refused), IPGMER, VMMC, SRM, SRIHER, BHU, AIIMS Bhopal / Bhubaneswar / Jodhpur,
NIMHANS (no MBBS). Madras' stored fee no longer double-counts its "Total per year" row.

## g) Hostel life + Campus life (REQ-1185)
Every live medical college: Hostel life = own hostel / mess photos, the two fixed template cards ("Hostel: questions to
ask", "What to pack"), then representative images; Campus life = own library / auditorium / sports photos, then
representative images (late-night study, white-coat ceremony, hospital corridor) for slots with no own photo.
No own hostel-capacity facts were found in a source we may read, so no facts tab yet.

## Root's decisions
- Instant hero from the cached index row (same tree, no remount); a spinner below until the cover arrives.
- City = state deduped on the medical path only ("INSTITUTE OF NATIONAL IMPORTANCE · CHANDIGARH").
- Long fee amounts: 3 big tiles wrap two-a-row (medical Lead only).

## Checks
- qa.py all 20 live medical, both modes (before the last fixes): story 1,512 / in-place 1,432 tab checks, 0 failing; the 6
  fee / BHU colleges re-run after the fixes: see below.
- Q-488 checklist (`proof/medical_check_51.py`): 0 failures over 358 tabs (152 photo, 116 representative, 40 fixed cards);
  Q-491 0 mismatches; Q-494 engineering 0 differences over 100 colleges.
- Backend suite at nice: 595 passed, 2 skipped, 3 failed → the 2 phase15 502s were the tester's backend reload (re-run:
  pass) and test_phase31b's drawing count now excludes the representative set (pass).
- Independent test iteration_67: all core checks pass; its 2 bugs (fee tiles cut, hero jump) and 5 small items fixed.
- Independent retest iteration_68: 7 / 8 pass (fee tiles 20 / 20 runs, BHU, Madras total, Amrita campus line, Hospital
  corridor rule, SOA quotes, badges, engineering). Its MEDIUM (the medical page reflows when the lazy medical chunk
  arrives: chips row pushed the hero text up 34 px) is fixed: the chips row holds its exact height while the chunk loads
  (chip height 30 fixed), the chunk is requested with the cover (and on the medical list after 600 ms).
- Amrita: its Commons photos are of the Coimbatore campus while its MBBS is taught at Kochi → its Campus photos are
  withdrawn (NOT_THIS_CAMPUS, versions kept); Hostel / Campus life use the representative set. (This also removes the
  'アムリタ大学-1' caption.)
- Release after all changes: see the reply to root.
- Independent retests: iteration_69 (list-tap jump on a slow network: the first paint off the index row had no chips
  placeholder; Amrita data restored by a release double-load from an older release) → fixed; iteration_70: both pass,
  regressions pass. Open LOW: on a slow DEEP LINK (no list first) the body below the hero still reflows when the medical
  chunk arrives (~8 s at 150 KB/s); the hero itself does not move.
- Final: backend suite at nice **598 passed, 2 skipped**; qa.py 20 colleges both modes 0 failing (fee / BHU / Amrita
  re-runs 0 failing); Q-488 checklist 0; engineering diff 0; tsc / eslint clean.
- **Release `r-4b476fdda13a7eb1`** (check ok; ships medical_fees.json, the template, the NEET dataset, the representative set).
- Restarts this round: backend 17:33, 18:13 UTC; Metro none; container none.
- $ this round: vision slots $0.0695 (148 calls); one-time representative images $1.608 (12 × gemini-3-pro-image-preview).

---
# Phase 51, CTO decisions round (15 Dec 2026)

## Openverse (registered client)
- Registered client "WitCards college photos" (client_credentials). 35 queries (≤ 1/s, cached in
  data/colleges/openverse_cache.json, 35 of the 200 / day), 342 results: 189 Wikimedia, 153 Flickr.
- Wikimedia results were read as their Commons files (licence + author from the file page's own metadata): no new
  slot photo beyond what the Commons category / search already gave.
- Flickr: 14 results named a college, but **flickr.com answers this server with HTTP 502 for every page (robots.txt
  too)**, so no source page could confirm licence + author → all 14 skipped as the rule says. Not worked around.
  A Flickr API key (owner's) would let flickr.photos.getInfo confirm them; not available.
- Slot assignment re-run for all 20 (snapshot /tmp/before51c first): unchanged result.

## Fees, new reading paths
- OCR (tesseract 300 + 400 dpi, both must agree, column label in both, page image sha256 kept): **DMIHER** (2025-26:
  tuition 22,00,000, university fee 1,25,000 a year, enrolment 1,50,000 once) and **VMMC** (2023-24: tuition 15,000,
  university dues 25,000, student activity 5,000). AIIMS Rishikesh's annexure OCR disagrees between passes → not used.
- No year stated: **Saveetha** ("as published on the official site · checked 2026-12-15": tuition 25,00,000 + lab fee
  2,00,000 a year, admission charge 50,000 once).
- Headless render: KGMU's fee pages render "Connection failed:" (their server); SRIHER's shows only a selector.
- State brochures: UP (no fee table found in the official documents), WB (2025 bulletin: no fee table), Delhi (VMMC via
  its own PDF above). Karnataka / Maharashtra / Odisha: no live college of ours is in their state-quota brochures
  (NIMHANS no MBBS; DY Patil / DMIHER / SOA are deemed: own documents).
- Still not found: KGMU, JIPMER (TLS refused), IPGMER, SRM, SRIHER, BHU, AIIMS Bhopal (timeout) / Bhubaneswar / Jodhpur /
  Rishikesh, DY Patil (403), NIMHANS (no MBBS).

## Final (CTO round)
| Q | Must | Result |
|---|---|---|
| Q-495 own photos in ≥ 3 slots incl. Main building / Academic | ≥ 50 % | **15 % ✗** (3 / 20; Openverse added nothing usable: Flickr source pages unreadable from this server) |
| Q-497 official tuition + year (or "as published") | ≥ 60 % | **40 % ✗** (8 / 20: AIIMS Delhi, Madras, CMC, Amrita, SOA, Saveetha, DMIHER, VMMC) |
| Q-499 published sections per college | median ≥ 10 | **10 ✓** |
| Q-498 / Q-500 | 0 / 0 | 0 / 0 |
| Q-501 AI $ per college | ≤ 0.50 | $0.084 (vision slots now $0.0705 / 150 calls total; images $1.608 once; Openverse, OCR, render: $0) |
- Fees tab: the yearly total is a line, not a 3rd tile (qa found Saveetha / DMIHER off screen at 340 → fixed, re-run 0 failing).
- qa.py all 20 both modes: story 1,504 / in-place 1,424 tab checks, 0 failing. Q-488 0 (356 tabs), Q-491 0, engineering 0.
- Backend suite at nice: 599 passed, 2 skipped. Release **r-b98c70580a723ad1** (check ok; double-load test in the suite).
- Restarts: backend 19:34, 19:50 UTC; Metro none. tesseract-ocr installed (apt) for research only (not used at runtime).
