# Phase 42b report: the research toolkit (program pockets 9–15)

## Root's calls (Dec 14), now in
1. **Research cache:** `backend/data/colleges/research_cache/` is in `/app/.gitignore`, so it stays out of deploys and can be fetched again.
2. **MCC closing rank is by the ALLOTTED SEAT** (quota + seat category), as MCC and JoSAA publish it. A PwD candidate on an Open seat counts toward Open.
   - Retested: AIIMS New Delhi MBBS 2025 Round 1 Open closing rank is **4801** (next highest 4478; 50 seats allotted), OBC is 31622, EWS 254, SC 644, ST 1405.
   - The rule is written up in `research/MCC.md`.
3. **Honest User-Agent:** `Mozilla/5.0 (compatible; WitCardsResearch/1.0; Wit Cards study app, low-rate college research; +mailto:support@witcards.app)`. This is the usual crawler form that search-engine bots use, never a browser's string.
   - nirfindia.org accepts it, and so does MCC's CDN.
   - mcc.nic.in answers 403 and is now reported as **"refused"**, with no attempt to get round it.
   - We use MCC's own CDN file instead, or a hand-downloaded file put in the cache with `python -m features.colleges.research.net --add URL FILE` (marked `manual: true`).
   - Tests cover the honest UA, the refused host and the manual add. 11 offline tests pass, and the 2 live tests pass with RESEARCH_LIVE=1.


Nothing is committed and no real content was imported. Every tool only prints or writes JSON, and none is reachable
from the app or the API. The code is in `backend/features/colleges/research/`.

## Shared rules (`research/net.py`)
- **Politeness:**
  - 1 request a second per host.
  - `robots.txt` is read once per host and respected; a missing one allows.
  - The User-Agent names us and a contact: `… WitCardsResearch/1.0 (Wit Cards study app; low-rate college research; +mailto:support@witcards.app)`.
  - The Akamai CDN in front of `mcc.nic.in` refuses non-browser agents, so the string starts like a browser's. It still names us.
  - Wikimedia (Wikidata / Commons) is used through its APIs, which is the sanctioned bot access, with our UA at 1 request a second.
- **Cache:** every page and PDF is stored raw under `backend/data/colleges/research_cache/<host>/<sha1>.<ext>`. Beside it is a `.json` with `{url, fetched_on, status, content_type, bytes}`. Pass `--refresh` to fetch again.
  - Size today: 4.4 MB, mostly the 1,107-page MCC Round 1 PDF.
- **No gap-filling:** a page that cannot be reached raises `Unreachable` and is reported under `problems`, never filled in.
- **Sources everywhere:** every output value carries its source URL.
- **PDF text:** read with poppler's `pdftotext -layout`, which is installed in this container.

## The tools
Each tool has `--help`.

### 9. NIRF fetcher (`research.nirf`, REQ-1015)
- **Rank lists:** reads the NIRF 2025 Engineering lists (1–100 ranked, plus the 101–150 and 151–200 bands) and Medical 1–50.
  - Each row has: NIRF id, name, city, state, score, rank or band, data-sheet PDF, and the source page.
  - A band page must itself say "Rank-band: 101-150"; if it doesn't, that is a problem.
  - Rows out of order and pages that do not parse are reported.
- **Data sheets:** read from the PDF text:
  - sanctioned intake per programme (latest year);
  - median salary of placed graduates per programme (latest graduating year);
  - Ph.D. students (pursuing and graduated, full and part time);
  - if a median cannot be read, it is left out and reported.
- **Checked against the real pages first:** they parsed after one fix, which was that the Medical page is indented.

### 10. Wikidata fetcher (`research.wikidata`, REQ-1016)
- **What it reads:**
  - established year (P571, year precision or finer);
  - coordinates (P625);
  - official website (P856);
  - city (P131), and the state, found as the first state or UT up the P131 chain;
  - what the item is (P31 labels).
- **Every value carries the item URL.**
- **We do not turn P31 into our college "type";** that stays a human decision.
- **Matching:** the item's label or an alias must be the name, and the city must be its P131, the P131 of that, or its headquarters (P159), or be named in its description.
  - One match is "ok". Two or more is "needs match", with all candidates listed and none picked. None is "not found".

### 11. Commons finder (`research.commons`, REQ-1017)
- **Same finder as the picture pipeline:** `pictures._candidates`, now with a `min_width` parameter (default unchanged at 800 for the pipeline). Licences go through `pictures.licence`: CC0 / PD / CC BY / CC BY-SA only, with NC / ND refused. The pipeline's existing SKIP rules already drop logos, maps, plans, documents, portraits, people and events.
- **Research rules on top:**
  - at least **1200 px wide**;
  - teen-safe: nothing about nudity, violence, weapons, alcohol, smoking, accidents or protests;
  - no scans, notices or forms;
  - no tall frames (height over 1.25× width), which are mostly people or close-ups.
- **Output:** ranked candidates, each with file page, licence and licence URL, author, size and where it was found (the college's category or a search). The researcher picks one per photo tab.

### 12. Rank-data linker (`research.rankdata`, REQ-1018)
- **Source:** the college's `rank_ids`, run through our Rank tools (`cutoffs.py`). These are the same numbers the Cut off screen shows.
- **Output:** draft college.v3 Admission `list` tabs, one group per exam and category, best rank first.
  - A tab takes rows until the checker's limits are reached (5 rows, one screen), so long branch names split onto the next tab.
  - Every tab is passed through `v3.tab`, with the data year and the Rank data's official sources.
- **Not in our Rank data:** a college without `rank_ids` gives nothing.

### 13. Link checker (`research.links`, REQ-1019)
- **What it checks:** every link in all live college sections and stories, or one college (`--college`), draft files (`--drafts`: a file, folder or ZIP) or given `--urls`.
- **How:** a HEAD request first, then GET when HEAD answers 4xx/5xx. nirfindia.org answers HEAD with 404 and GET with 200, which is why.
- **Categories:**
  - **Dead:** 404 / 4xx / 5xx / unreachable.
  - **Refused:** 401 / 403 / 429, meaning the site turned an automated check away. Check these by hand; they are not called dead.
  - **Non-official:** an Updates link outside the official domains (v2 rule).
  - **Not checked:** robots.txt does not let us check it.
- **Each link is checked once per run.** `--no-net` applies only the official-domain rule.

### 14. MCC reader (`research.mcc`, REQ-1020)
- **Reads the MCC "Seats Allotment" result PDF** in both layouts: 2025 has no RollNo column, 2026 does.
- **AIQ:** the "All India" quota (15% of state government seats) plus the "Open Seat Quota" (AIIMS / JIPMER all-India seats). `--quota` picks one exact quota; `--quota any` keeps every quota.
- **Output:** for each institute + course + quota + allotted category:
  - the closing rank, i.e. the highest rank allotted there;
  - `next_highest`, the rank below it (a big gap is worth a look by hand);
  - seats allotted;
  - the PDF URL and the PDF's own title as the source.
- **The rule we chose:** a PwD candidate on a non-PwD seat does not set that category's closing rank.
- **Verification:**
  - Only rows whose rank, roll number (2026) and quota stand on one line of the PDF text are used, and the institute name must appear on that line.
  - When the quota and institute run together on one line, the line is split only at a quota name from the PDF's own "Quota Abbrevation" table.
  - Lines that still do not read cleanly are listed (first 100) with a count, and never guessed.
- **The real 2025 Round 1 PDF:**
  - `mcc.nic.in` and its UG archive answer HTTP 403 to our requests (Akamai).
  - The official PDF on MCC's own CDN (`cdnbbsr.s3waas.gov.in/…/2025/08/20250813289226788.pdf`, 1,107 pages) was found through a web search and is reachable. It is used directly.
  - The 2026 layout was proven on the official Round 6 2026 result PDF (linked from the MCC page).

### 15. Fee-source rules (`research/FEES.md`, REQ-1021)
- **Allowed:** official fee notices or fee structures, the official prospectus or bulletin (the college's or the counselling body's), NIRF data where it actually states the value, and government or fee-committee orders. Always with the year.
- **Never:** aggregators, coaching, news or blog sites, Wikipedia for money, another year's fee presented as current, estimates, ranges or "approx".
- It also says how to record a fee and how to cache the source.

## Real runs (output only, fetched 2026-12-14)

| Tool | IIT Bombay (engineering) | AIIMS New Delhi (medical) |
|---|---|---|
| `nirf list` | Engineering list: 201 rows, 0 problems (100 ranked + 50 in 101–150 + 51 in 151–200; NIRF lists 51 in that band). IIT Bombay: **rank 3**, score 83.65, IR-E-U-0306 | Medical list: 50 rows, 0 problems. AIIMS Delhi: **rank 1**, score 91.8, IR-D-N-15 |
| `nirf sheet` | Intake 2023-24: UG 4-yr **1161**, UG 5-yr 80, PG 2-yr 1406. Median salary (2023-24 graduates): UG 4-yr **₹19,61,000**, UG 5-yr ₹19,25,000, PG ₹15,40,000. Ph.D. pursuing 3523 full time / 466 part time, graduated 2023-24: 451 / 40. 0 problems. Checked by eye against the PDF text. | Intake 2023-24: UG 5-yr (MBBS) **132**, PG 2-yr 103, PG 3-yr 445. Median salary: PG 2-yr ₹13,50,000, PG 3-yr ₹24,00,000. **UG median not readable: reported, left out.** Ph.D. 405 pursuing, 71 graduated. |
| `wikidata` | ok: Q1661242, est. **1958**, 19.1336, 72.9169, https://www.iitb.ac.in, Mumbai, Maharashtra, "university of technology / Institute of National Importance" | ok: Q15177600, est. **1956**, 28.565, 77.21, http://www.aiims.edu, New Delhi. **State empty:** Delhi is not typed as a state / UT on the P131 chain; left empty, not guessed. |
| `commons` | 56 free candidates ≥ 1200 px (top 5 CC0 / CC BY 4.0 by Jishnu12684, 3264–4080 px). 10 tall frames dropped. **The top ones need a human look:** "Hill down view", "Hall of collage" are in IIT Bombay's category tree. | 10 candidates (CC BY-SA 4.0: "AIIMS New Delhi's Ward Block", "JPNA Trauma Center", OPD buildings, by Vishnoi M / Sumita Roy Dutta). 4 tall frames dropped. |
| `rankdata` | 80 rows (JEE Advanced 2026, last round R5, gender-neutral, 5 categories) → 25 checked Admission tabs, 0 problems. Sources josaa.admissions.nic.in ×2, jeeadv.ac.in | "not found": AIIMS is not in our Rank data (no NEET ranks there; that is what the MCC reader is for). |
| `links` | 14 links (8 unique): 14 ok, 0 dead, 0 non-official | `--urls` of its four sources (aiims.edu, NIRF Medical page, data sheet, Wikidata): 4 ok |
| `mcc` | — (engineering) | 2025 Round 1 PDF: 24,349 rows read, 24,349 verified, 2,258 lines not clean (other quotas, reported). **MBBS AIQ (Open Seat Quota) closing ranks, by seat (root's rule): Open 4801, OBC 31622, EWS 254, SC 644, ST 1405** (first run, before the rule change: Open 48, OBC 206) |

**Link checker over the whole database:**
- 371 links, 61 unique.
- Real colleges: **0 dead, 0 non-official**.
- The only dead links are in TEST fixtures:
  - test-v3's made-up domain (90 links), as designed;
  - test-medical's six made-up aiims.edu paths, which answer 404.
- 403s (mcc.nic.in, neet.nta.nic.in, topuniversities.com, in the test fixtures) are now listed as "refused" (check by hand), not dead.

## Tests
`backend/tests/test_phase42b_research.py`: 11 offline tests, plus 2 live smoke tests that run only with `RESEARCH_LIVE=1`. All pass, and the live tests passed when run once.

**Offline fixtures** are trimmed real pages and PDF text in `backend/tests/research_fixtures/`:
- the NIRF ranked pages (Engineering top 3, Medical top 2) and a 101–150 band page;
- the IIT Bombay and AIIMS data-sheet text;
- the recorded Wikidata answers for IIT Bombay (12 KB);
- the head of the MCC 2025 Round 1 text and the 2026 Round 6 text.

**What they check:**
- **NIRF:** parsing; an unparsable page or wrong band is reported; a median that is not readable is not filled.
- **Wikidata:** a name + city match; the wrong city gives "not found"; two matching items give "needs match" and nothing is picked.
- **Commons:** the research filters and the pipeline licence rule.
- **Rank data:** linker tabs pass the checker and stay within the limits.
- **Link checker:** dead, refused, non-official and robots cases.
- **MCC:** the 2025 and 2026 layouts, the PwD rule, the quota split at the PDF's own names, and every closing rank found on a PDF line.
- **Politeness:** cache, robots and the per-host wait.
- **Help:** every tool has `--help`.

**Full backend suite, run alone:** **474 passed, 2 skipped** (the live smoke tests), 0 failed (12 min 8 s). `/api/openapi.json` returns 200.

## Left / notes
1. **The MCC website itself (`mcc.nic.in`, archive-ug) refuses our requests (HTTP 403, Akamai).** Its official CDN serves the PDFs, so give the reader a PDF link from the CDN. Finding links on mcc.nic.in may need a browser.
2. **The NIRF 2026 rankings** are not handled here. That is the refresh hook in 42c.
3. **The cache is in the backend folder** (4.4 MB) and would ship with a deploy. If root wants it out of deploys, add `backend/data/colleges/research_cache/` to `.gitignore`. I did not change ignore rules.
4. **`pdftotext` (poppler) is a system tool.** It is here in the preview container, and the tools are CLI-only.
5. **Small changes outside the research folder:**
   - `pictures._candidates` gained `min_width` (default 800, so the pipeline is unchanged) and three output fields (`height`, `found_in`, `categories`) that the pipeline ignores;
   - `net.status` falls back to GET.
