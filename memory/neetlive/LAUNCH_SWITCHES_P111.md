# Phase 111: launch switches On (production), with no automatic AI

The owner said (19 Dec): "Sara switch on kro, pehle live ka. Switch on all. Just make sure AI doesn't run automatically."

## How it reaches production
- **`tejas/launch_switches.py`** (NeetLive flag `launch_switches`; JeeLive default False) runs `apply_once()` at startup, right after the structure seed.
  1. It claims the marker `tejas_site_flags/launch_switches_v1` with an insert. A unique `_id` means only one worker applies.
  2. It turns On each switch below that is not already On, and writes one audit row per change (actor `launch_switches_v1`).
  3. It marks the run done.
- **With the marker present it does nothing.** A switch the owner later turns Off stays Off.
- **Production gets it at the next redeploy.** The preview already has it: applied 19 Dec, marker `done`.
- **Super Admin home › "Switches"** (`GET /api/admin/switches`, owner-only) lists every switch: On / Off, a plain reason and a link, plus the line **"AI sirf aapke button dabane par chalta hai"**.

## A · Per-switch table (what On does today with no content and no keys)

| Switch | Launch | What On shows on an empty, keyless production | Proof |
|---|---|---|---|
| Rank (`witcircle_rank`) | **On** | With `WITCIRCLE_APP_API` (saved, = live host): the real NTA tables, marks→AIR and college tools. Without it, /rank looks as before and sends 0 requests. | iso111, Phase 109 live-host check |
| Rapid Fire relay (`witcircle_rapid_fire`) | **On** | No `WITCIRCLE_SERVER_URL`: its doors answer a calm 503 and nothing is sent. No student tile uses it. | iso111 |
| Rapid Fire one sign-in (`rapid_fire`) | **On** | `/rapid-fire/state` says on. The Quiz button stays hidden while `REACT_APP_RAPID_FIRE_ARENA_URL` is empty (PENDING_OWNER 24). | iso111 |
| Witcircle feed (`witcircle_feed`) | **On** | No `WITCIRCLE_FEED_KEY`: every feed request is refused; no data goes out. | iso111 |
| Wit Card feed (`witcard_feed`) | **On** | No `WITCARD_FEED_KEY`: refused. | iso111 (summary) |
| Witcircle pings (`witcircle_pings`) | **On** | No server / key: sends nothing. | code: `feed_ping` needs both |
| Google + PYQ pages (`seo`: google_pages + pyq) | **On** | Only papers with published questions get a page. Today: 0 pages, an empty sitemap, year pages 404. TEST scope (`seo_test`) stays Off. | iso111 |
| Guides | (no switch) | Only published guides are listed. Empty DB: an empty list and no guide URL in the sitemap. | iso111 |
| One solution (`one_solution`) | **On** | Shows a question's own solution where one exists; 0 places on an empty DB. No AI: new AI solutions stay off site-wide. | iso111 |
| App first (`app_first`) | **On** | The signed-out glimpses answer with names / counts only (no question text). | iso111 |
| Student Choice (pick + random, `tejas_choice_settings/neet-ug`) | **On** (owner, Phase 111 update) | With an empty or small pool (< 3 questions) students see **"Sawaal jaldi aa rahe hain"** and a Mock Tests link: no start button. The backend refuses with 422, so no paper or attempt is made. Once the owner publishes a chapter-wise test it works with no further switch. | iso111 (empty → 422, seeded 6 → a 3-question paper); preview at 390 / 1440 |
| Live day pauses | stays **Off** | On means *pausing* starts / PDF / board. | n/a |
| NEET series hub | stays **Off** | Placeholder dates (2027-02-01, `placeholder_dates: true`). | g6 seed |
| Card AI for students (`card_ai_students`) | stays **Off** | A student's press would run paid AI. | AI audit |
| Yaad (`tejas_yaad_settings`) | stays **Off** | When On, the 15-minute upkeep resumes Yaad reading by itself (`bank_match.resume`) = background AI. | AI audit |
| Matched AI reading (`ai_on`) | stays **Off** | When On, `matched_intake.routine` wakes AI reading every 15 minutes = background AI. | AI audit |
| Auto re-read (`auto_reread`) | stays **Off** | Re-reading with AI by itself. | site flag |
| Play Store badge | stays **Off** | No link yet (`REACT_APP_PLAY_STORE_URL` empty). | n/a |
| Redis / CDN / queue | stays **Off** | No accounts; the MongoDB path works. | n/a |

**Not on the list:** NEET's Chapter-wise Tests section is hidden in the default seed. That is a content decision: the owner shows it when publishing chapter tests, and Student Choice then fills by itself.

## B · AI audit: every AI-model call site

All AI goes through three entry points: `astra._call` (via `astra.ask` / `solve_and_check`), `matched_ai` and `yaad_read` (`emergentintegrations` `LlmChat`).

| Caller | Trigger | Reachable without an owner action? | Cap |
|---|---|---|---|
| book_ai (via book_worker) | owner upload (job lane) | no; the upkeep only resumes the owner's own queued uploads | astra daily budget (300 calls, owner setting) |
| hc_ai_read / hc_whole ("Poori PDF, AI se") | owner upload | no | 600 pages a day + astra budget |
| smart_imports / smart_models (Excel / chapter organiser) | owner upload | no | astra budget |
| ai_solutions | owner button; the upkeep never restarts it ("must never discover or restart solution generation") | no | astra budget |
| mock_solutions / manual_solutions | owner button (consented solving) | no | astra budget |
| abhyaas, yaad_padhai | owner button; resumes only a run the owner started | no | astra budget / Yaad limit |
| bank_match + yaad_read | background resume **while Yaad is On** | **Yaad stays Off** | Yaad limit |
| matched_ai (via matched_intake) | background 15-minute wake **while `ai_on`** | **Matched AI stays Off** | astra budget |
| card AI for students | student action | **stays Off** (`card_ai_students`) | n/a |
| ceo | quota read only (`quota_status`), no model call | n/a | n/a |

**No model call at all** (grep: no astra / LlmChat / AI-module import): chapter_reader, choice, guides, analysis_api, book_pdf_worker, hc_syllabus, and the excel / chapter-book / PDF organiser workers.

No new gate was needed: every self-starting path is already behind a default-Off owner switch, and those stay Off.

**Stand-in counter** (both entry points patched, `launch_switches_iso111`): 0 AI calls across:
- the launch apply;
- one full 15-minute upkeep (`jobs.maintenance`, `matched_intake.routine`, `bank_match.resume`);
- a student journey (me, home, choice, witcircle, my chapters, attempts, a Choice paper start);
- an owner browse of 10 admin screens;
- idle: 60 s in the regression run, 1,800 s in a separate run (see G12).
