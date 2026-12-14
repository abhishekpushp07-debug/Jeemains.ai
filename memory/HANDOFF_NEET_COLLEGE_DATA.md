# NEET college data: handoff for the next fork (written 13 Dec 2026, 22:30 UTC)

Read this first, then `plan/witcircle/part11/states/PROGRESS.md`, `plan/witcircle/part11/mcc/PROGRESS.md`,
`plan/plan.md` (plan v9) and the newest sections at the end of `memory/PRD.md`.

## Owner's rules (they do not change)
- "Saare 36 states ke baad, ek saath": the 5 NEET college tools (Cut Off, Target Marks, College World, College
  Compare, Dream College) stay **SOON** until MCC and all 36 states/UTs are covered. Then they all open together.
  Rank World is already live.
- "Database se kuch delete nahi." Nothing is ever deleted from the database and nothing gets an expiry. A new build
  is added, never a replacement. Revised lists replace a round's first list, and both are kept.
- Work in small, separate pockets. Changing one state must never touch another state, JEE, users, accounts,
  wallets, streaks, friends or progress.
- The owner wants the agent to act as CTO and decide on its own, without stopping to ask. No per-student AI in
  the app, no new paid services, no unrequested push notifications. Only the owner publishes or builds the app
  (package `com.witcircle.app`).
- Only official sources (MCC, state counselling bodies, their own CDN or Drive links, or Internet Archive copies
  of those same official addresses). Secondary websites may be used only to discover links, never as numbers.

## NEW owner instruction: use Claude Sonnet 5.5 to read the data and bring it from the internet
- Model: provider `anthropic`, model `claude-sonnet-5-5`, through the Emergent LLM key (load the `llm` skill;
  this model has `web_search`). Run it only from backend or scripts code, never from the phone app.
- **Bring the data:** use Sonnet 5.5 with web search to find each state's official counselling pages and
  allotment PDF links for 2024, 2025 and 2026, every round (including revised, stray and special stray). The
  server still downloads the PDF itself, checks that it really is a PDF (`%PDF`), and stores it with
  `states_register.keep()` (object storage + fingerprint).
- **Read the data:** use Sonnet 5.5 to read the PDF pages, especially scanned image-only lists (Tripura 2025 and
  2026 Round 1), odd fonts and layouts the code readers fail on. Keep the two-reads rule: the Sonnet read and
  the existing code read (PyMuPDF / pdfplumber) must agree row for row before a list is used. Where they differ,
  look at the page image and decide.
- Never get round a CAPTCHA or a login (Dadra & Nagar Haveli and Daman & Diu lists are behind a CAPTCHA).
- These Sonnet calls use the Emergent LLM key balance. Big lists (MCC rounds have 1,000 to 3,000 pages) are
  expensive. Use Sonnet where the code readers fail, and send pages in batches.

## What is done (preview database; the testing agent has NOT yet checked the college data)
Builds are in `wc_college_builds` (newest passing build per authority); cutoffs are in `wc_college_cutoffs`
(about 248,000 rows); official PDFs are in `wc_college_docs` (879 docs) plus object storage.

| Authority | Newest build | State |
|---|---|---|
| MCC | `mcc-20261213-104909` | 19 rounds 2024-2026, 32,034 cutoffs, 639 colleges. Second read compared on 14 of 19 rounds, 0 differences |
| West Bengal | `wb-20261213-211826` | 22 of 22 lists agree, every round 2024-2026 incl. 2026 R2, revised R3, stray, special stray, R6 BDS. Type3 fonts decoded by `wb_glyphs.py` |
| Maharashtra | `mh-20261213-142831` | 28 of 28 lists agree, 28,850 cutoffs. Codes 1179, 1181, 1380 to review |
| Tamil Nadu | `tn-20261213-160358` | 64 lists agree. TN merit ranks (not AIR) |
| Kerala | `kl-20261213-151814` | 24 of 24 agree. KEAM ranks (not AIR) |
| Telangana | `tg-20261213-162836` | 47 of 47 agree. KNRUHS ranks |
| Uttar Pradesh | `up-20261213-202903` | 2026 only. 2024 and 2025 noted as not published anywhere |
| Bihar | `br-20261213-202818` | 12 lists agree. Gap: 2026 SSTRAY-2 (result not out yet) |
| Chhattisgarh | `cg-20261213-200633` | 24 lists agree. Gap: 2026 SSTRAY5 (result not out yet) |
| Haryana | `hr-20261213-184803` | 18 of 18 agree. Gap noted: 2024 SSTRAY2-BDS (not archived) |
| Jharkhand | `jh-20261213-175109` | 17 of 17 agree. 2024 R2 noted (never published) |
| Himachal Pradesh | `hp-20261213-195717` | 18 of 18 agree, no gaps |
| Puducherry | `py-20261213-202615` | 42 lists agree, no gaps |
| Delhi, Ladakh, Lakshadweep | notes | Covered by sourced notes (Delhi in MCC; Ladakh and Lakshadweep Central Pool only) |

Partly read, no build yet:
- **Andhra Pradesh** (`ap.py`): about 15 of 75 lists read, all agreeing except 2024 CQ R2. Seat-code parser now
  handles CON / MRC, `--` / `- -` and MQ `CA-SF` / `CA-NRI`.
- **Punjab** (`pb.py`): R1-FIRST agrees (2,410 rows). Fixed in code but not re-run: the last student on the
  2026 R2-FIRST list (a one-row table under a court note on the rotated last page; `tables_a()` reads such
  loose grids, sample agrees).
- **Odisha** (`od.py`, `od_cut.py`): 2025 R2 read, 1,936 rows agree. The rest is not read.
- **Madhya Pradesh** (`mp.py`): 3 small lists agree (2025 court 139, court OC 4, 2026 R1 OC 541).
- **Uttarakhand** (`uk.py`): discovered, sample agrees, no full read.

Found but not readable from this server: Gujarat (file host does not connect), Karnataka KEA, Assam, J&K
(JKBOPEE), Manipur, Meghalaya, Mizoram, Nagaland, Sikkim, Arunachal (TRIHMS), A&N (ANIIMS), Rajasthan 2026
(blocks automated access), Dadra/NH-DD (CAPTCHA). Tripura was found, but its 2 Round 1 lists are scanned images.
Goa has only merit lists so far. Chandigarh's admitted lists stop at 2023.

## What needs to be done (in this order)
1. **Restart the background reads.** Every job stopped when the app was published, and none is running now.
   Run at most 2 heavy jobs at a time: the machine has 4 CPUs.
   - MCC: `cd plan/witcircle/part11/mcc && nohup ./rerun_reads.sh > logs/rerun_reads3.log 2>&1 &`
     (left to do: second read + compare for 2026 R2, R3, R6, STRAY, SPECIAL_STRAY_R5).
   - Punjab: `cd plan/witcircle/part11/states && nohup python3 -W ignore pb.py again > logs/pb_read6.log 2>&1 &`
   - Then AP (`ap.py`), Odisha (`od.py`), MP (`mp.py`), Uttarakhand (`uk.py`), one after another. Each skips lists
     already in its `data/<st>/summary.json`. Use `again` or `doc=<id>` to re-read.
2. **Punjab:** after the re-run, confirm R2-FIRST is 1,783 = 1,783. Revised R1 showed "2410/2410 DIFFER": check
   the new `diff` in `data/pb/summary.json` (it is now saved before ranks are filled in). One merit / NRI number
   is not on the merit lists. Then run `pb_cut.py` and build.
3. **Andhra Pradesh:** 2024 CQ R2 gives A 3,659 vs B 3,649 and "a NEET rank listed twice". Rows are read twice
   around page 107 (Rangaraya Medical College, Kakinada block; PyMuPDF finds a second table inside the first).
   Seat `GMCO - MBBS - APUR - BCD - CAP - G MRC --- 10` is still not understood. Older summaries' seat checks are
   stale: re-check them from the saved rows. Then read the remaining lists and run `ap_cut.py`.
4. **Odisha:** read 2025 R3 and the 2026 lists, fill AIR from the state merit lists (by application number, in
   memory only), then run `od_cut.py`. 2024 and 2025 R1 are not found yet.
5. **MP, Uttarakhand, Tripura:** full reads and builds. Uttarakhand file names reuse years (2026 R1 is
   "UG2025SeatAllocationround1.pdf"), so the printed year must be read. Tripura's scanned R1 lists need the
   Sonnet 5.5 page reading.
6. **The remaining states/UTs** (Gujarat, Karnataka, Rajasthan, Assam, J&K, North-East, A&N, Goa, Chandigarh,
   DNH-DD): use Sonnet 5.5 web search for official pages and Internet Archive copies of the official addresses.
   Where a state truly publishes nothing, add a sourced note (kind "no-data" / "round-missing"). Never invent a
   number or an "absent round" from a network failure.
7. **Checks before release, for every authority:** the 50-random-numbers-per-round third look (`spot.py` style);
   category / quota meanings; retained seats not counted as fresh; state ranks turned into AIR only through
   official lists; fees and bonds official per year or marked "not published". Fix `wc_college.py::whole()` so a
   partial state (gaps or notes) cannot unlock the tools.
8. **Testing agent:** test the owner college pages (`/api/owner/witcircle/college*`), the SOON gate
   (`/api/college/neet/pack` = 423 until all 36 states/UTs are covered) and the parser fixes, with ordinary guest /
   TEST users at 390 × 844 and 340 × 720, in both exam colours.
9. **Only after MCC + all 36:** build the 5 tools (Safe = main-round closing in all 3 years; Likely = latest closing
   or up to 10% beyond; Reach = up to 25% beyond or reached only in R3 / Stray; never Safe from a stray alone; up
   to 5 dreams; compare 2-3 colleges; MCC and home-state choice lists; PDF / WhatsApp export; offline packs), then
   open them together.
10. **Later (already approved):** AITS Mock-to-Rank (NEET full AITS, 180 questions / 720 marks, latest 3,
    newer-weighted, a band after 2 or more), neetlive.ai Phase 2, and the image coverage work (50% of every
    chapter, z = x + y).

## Where things are
- State scripts: `plan/witcircle/part11/states/<st>.py` (two reads) and `<st>_cut.py` (build). Data in
  `states/data/<st>/`, logs in `states/logs/`.
- MCC scripts: `plan/witcircle/part11/mcc/` (run order in its PROGRESS.md).
- Backend: `backend/wc_college.py` (owner review, hold/release, coverage, gate). Collections: `wc_college_*`.
- Keep `/tmp` out of anything permanent: the environment wipes it.
- Test logins are in `memory/test_credentials.md`. Never use or change the QA or store-review accounts.
