# NeetLive.ai: owner decisions (confirmed 9 Dec 2026)

| # | Decision | Answer | Applies in |
|---|---|---|---|
| D1 | NEET name of JeeLive's "Score 200" | **Score 650** | G7 (practice engines), G2 words |
| D2 | Chapter-wise minutes per question | **Physics 1.4, Chemistry 1.0, Botany 0.8, Zoology 0.8** | G3/G7 (`tejas/chapter_time.py` ratio) |
| D3 | High Chance mock size | **Up to 180 questions, 45 per subject** | G7 |
| D4 | Content | **The owner uploads it himself through Super Admin** (PDFs, answer keys, tags Excel) when the upload phase is ready. Never copied from JeeLive | G4 |
| D5 | App name | **neetlive.ai** | G2 |
| D6 | Capacity target | **10,000,000 students giving a test at the same time**, efficiently. Design target for every phase; only measured numbers are claimed | every phase, G11 |
| D7 | How to work | **Never ask the owner, never stop; small isolated pockets.** A blocked pocket → PENDING_OWNER.md and the next pocket; a blocked phase → the next phase | every phase |

Orchestrator rulings (Phase 1):
- R1 (9 Dec): WEBHOOK_CRON_SECRET rotated in preview `.env` inside Phase 1 (pocket B2): new random value (token_urlsafe(48)), never printed. JWT_SECRET and ADMIN_* stay for G1 (Phase 5).
- R2 (9 Dec): JLive Command SDK `<script>` removed from `frontend/public/index.html` (pocket B3). It comes back in Phase 6/7 only from configuration with NeetLive's own key (empty = no SDK).
- R3 (9 Dec): posthog (us.i.posthog.com, us-assets.i.posthog.com), assets.emergent.sh and static.cloudflareinsights.com are platform third parties: allowed.

- 9 Dec 2026 (owner, via orchestrator; Phase 16.1, memory/product/phase16/addendum_16_1.md): baby pink does not suit — the lightest faded glass-look teal replaces it (Teal 25 #F4FBFA, 50 #E9F7F5, 100 #D3EFEB, 200 #A9E0D9, 300 #7FCDC4, Ink 700 #0D6B66). Values only, token names kept; Zoology stays #A3164F; glass only on header, bottom bar, featured cards, dialogs / sheets, toasts with solid fallbacks; never lists, palette, tables, Super Admin tables.

- Phase 22 (Dec 2026, agent): Mock Tests and Chapter-wise keep their existing defaults — they name no exam and no shift, so there was nothing NEET to change.
- Phase 22: preview NEET sections seeded in Phase 21 get the new wording / hub order once (migration site-section-defaults-p22), only where the text was still the code default; later owner edits are never overwritten.
- Phase 22: "NEET 2027 paper" shows on the hub as its own section once a paper is Live (attempt_in_hub); JeeLive keeps its attempt papers Home-card-only.
- Phase 22: NEET papers have no shift. Stored shift stays 1 internally (the identity key needs it); the dialogs hide it and paper names drop it.
- Phase 22: the one-PYQ-a-year rule is a page warning only (write + upload dialogs, from the type's own list); the server saves either way, so earlier duplicate checks are unchanged.
- Phase 22: Library exam filter always offers this site's built-in exams (0 when empty), so NEET UG is offered from day one.
- Phase 23 (agent): one subject profile for the home exam (exam_profile) instead of per-module constants; JEE Main stays the MACHINE default, NEET UG is LOCAL. Hidden JEE / BITSAT / COMEDK keep their own exam packs and rules.
- Phase 23: High Chance caps are refusals (422) beyond 180 a paper or 45 a subject, as the 75 cap already was — no silent clipping.
- Phase 23: cohorts' per-subject rows now read summary.subjects (they were empty for every exam); harmless for JEE, needed for NEET.
- Phase 23: the Bloodline / Wing Fire PDF reader keeps its JEE release DNA until NEET Score 650 releases exist; sizes, subjects and names already follow the profile.
- Phase 23: the draft-aware PYQ warning is a frontend change — left for Phase 24 (FIX_LIST).
- Phase 24 (agent): the Biology total is a summary row after Botany and Zoology, never replacing them.
- Phase 24: Score 650 and Level aur Tags show a calm coming-soon on NEET (route-level, no API call) until Phases 26 / 27.
- Phase 24: Choice / High chance exam labels use the profile key (NEET UG) — subject-flow words, not the Phase 31 word pass.
- Phase 25 (agent, source checked 10 Dec 2026): NEET UG answer-key policy = NTA NEET UG 2026 Information Bulletin as applied in the 2026 final keys (neet.nta.nic.in/documents; final key 2026 dropped one Physics question with +4 to all, and accepted two options on another — Hindustan Times / India Today reports of the NTA final key): (1) a dropped question / no correct option → +4 to every candidate who appeared, blank included = our `bonus_all`; (2) more than one correct option → +4 to anyone who marked any accepted key = `multiple_accepted`; (3) all four options correct → +4 to those who attempted it = `multiple_accepted` with A, B, C, D (blank 0). Same as the plan's assumption; no difference to note.
- Phase 25: `dropped` (taken out of the maximum) is not an NTA outcome; for NEET the owner API saves it but returns a warning naming the shrunk maximum (720 → 716) and pointing at bonus_all.
- Phase 25: an unknown policy raises scoring.PolicyError before any row is scored; the grade job stops at once (status failed, no retry) with the question number and the policy in its error; a re-grade checks every policy before writing any version.
- Phase 25: the Packet-1 safety hold (studio publish + re-grade, safety.py 'no runtime opt-out') is NOT lifted. The correction engine (new version beside the old, re-grade) is proven behind it in the isolated suite only; lifting it is parked for the owner.
- Phase 25: class stats and series rank read the original frozen ledger (summary at submit); a correction version is the student's own corrected view. Proven with a bonus question present at submit. Re-ranking after a correction is parked with the hold.
- Phase 25: 'under_review' stays a deliberate hold state (request contract allows it; approve refuses it; grading fails closed with PolicyError). Not added to scoring.KNOWN.
- Phase 26 start (root, 10 Dec 2026): the Packet-1 studio publish / re-grade safety hold stays ON. It is lifted together with a Super Admin key-correction picker in the content-tools group (G4), not in G3.
- Phase 26: a NEET row with no options and a number for its key is a numerical row (held with the MCQ-only reason), not 'unresolved'. Out-of-range letter keys are now read (A–Z) so the reason can name them.
- Phase 26: Score 650 for NEET has no credited-figure rule (profile score_figures null); the student screen is live (score_ready true), the owner Score 650 tools stay coming-soon (score_admin_ready false) until the NEET release import (content tools, G4).
- Phase 26: the word 'numerical' in a chapter / style sense (e.g. 'theoretical vs numerical' problems in Matched rubrics) is not an answer type and is left for Matched (Phase 33+).
- Phase 26: digit keys do nothing in the NEET player, even for books that print (1)–(4) labels (JRN-215 literal; A–D keys answer). Revisit with the app keypad in Phase 84 if students ask.
- Phase 27: NEET chapter classes follow the NCERT book of each chapter; the two practical chapters count as Class 12; Chemistry 14–16 are Class 11. Owner overrides stay per chapter-wise test (Level aur Tags › Class 11 / 12).
- Phase 27: an unknown chapter name holds the row / chapter (Excel flag, book mock issue) with the 3 closest pack names; it is never silently renamed. Without a subject a name found in two subjects (Biomolecules) is not guessed.
- Phase 27: the Level aur Tags JEE-only rows (2027 Jan Attempt shift, 'PYQ Papers, BITSAT') are hidden for NEET; the owner GET/PUT gain /{slug}/classes (home exam only), jee-main paths kept.
- Phase 28: the owner's Student Choice minutes are the one rate source for every made paper (choice.rates()); the analysis par uses the profile rates (par_by_subject, NEET only, so JeeLive's par is unchanged). The one-time chapter-time job is not re-run: the preview DB is empty (its marker shows changed 0).
- Phase 29: High Chance NEET units = the NMC NEET UG notice (22 Dec 2025, same source as SYLLABUS_SOURCE.md). Biology's 10 units are split into Botany and Zoology by the Phase 27 chapter map, keeping the NMC unit number; a unit with no chapter in a subject is left out of that subject (Botany 1,2,3,4,6,7,8,10; Zoology 1,2,3,5,6,7,8,9), so no unit is empty and each of the 82 chapters is in exactly one unit. Biomolecules: Chemistry 19 / Zoology 3. Version `neet-ug-hc-units v1 (NMC 22 Dec 2025)`; JEE_UNITS stay the MACHINE default.
- Phase 29: book labels PHY- / CHE- / BOT- / ZOO- recognised for NEET; MAT-, an unknown prefix or another subject's label holds every row of that book with a reason (nothing ready). Unknown chapter names in a gap list are held with a reason and the closest names (syllabus.held_reason).
- Phase 29: the 13 High Chance frontend files called `jee-main` (404 on NEET); they now use HOME_EXAM (JeeLive unchanged: its home is jee-main). Student coverage per unit is returned as `units` beside `subjects` (the old `subjects` shape kept for the app / guards). AI read prompts name the profile exam (AI stays off: TEST stub).
- Phase 29: guard hc_gaps320 compared `no_numerical` in the old insertion order; since Phase 27 the chapter table is in syllabus order, so the guard compares the set (same three chapters). hc_machine308 stays OBSOLETE (superseded 1 Dec, as recorded in Phase 23).
- Phase 30: the series constant is per exam and lives in one place each side (backend tejas/series_const.py reading site.json "series"; frontend lib/exams.js SERIES reading exam-site.json "series"); MACHINE default = JeeLive's JEE series. Old /api/series/all-india-jee… routes stay (series_const.alias adds the /all-india-neet twins on the same endpoints, so contracts are the same); routes 485/527 → 492/534, none removed.
- Phase 30: NeetLive's home series uses the built-in series code (is_jee = "the home series"): paper rule from the profile (180 = 45 MCQ × 4, 180 min, +4/−1, exam NEET UG). Its dates are LOCAL placeholders (1 Feb 2027 × 50) and are not edited in Master (409 with the reason) so hub / streak / insights never disagree; the owner can rename it and set it Live. Hidden → the catalogue answers coming_soon with no paper; Home card says "Series coming soon" without dates.
- Phase 30: old addresses: /series/all-india-jee, its deeper pages and /series/all-india-neet-2026-27 redirect (replace) to the same page under /series/all-india-neet; /exams/neet-ug/aits opens the series hub; an empty year's-paper page shows a calm "jald aa raha hai" with a way back.
- Phase 30: series share texts link the series page (origin + SERIES_PATH + the student's ?ref, so the Mission card still counts it). The Master path line reads the section name ("Website aur App: Home › NEET UG › All India NEET Test Series" — the section is named so in site.json).
- Phase 30: master_jee_series_iso181 runs on a fixed clock (1 Dec 2026 12:00 IST) — 17/17 whatever today is. The speed probe's catalogue is the home exam's (neet-ug), a real 200.
- Phase 31: word map applied to every student screen and student-readable backend message; owner / staff screens and their Hinglish untouched. Kept words are listed in WORD_LEDGER_P31.csv with a reason (code-only identifiers, JeeLive-only screens not reachable on NeetLive, JEE branches of profile switches, NTA's own "not an official percentile" disclaimers).
- Phase 31: percentile wording is a profile switch (`percentile_words`, MACHINE default on for JeeLive; NeetLive LOCAL off in both site files). Off: the percentile tile / stat / compare suffix / deep insight, the PDF percentile tile and column, and the analytics registry's percentile metrics A31 / A32 / A36 are not listed; NEET students read marks out of 720 and rank. The registry's source_sha256 still names the source spec (the site view is derived, not edited).
- Phase 31: SEO / hubs / guides JSON rewritten in NEET words with NEET public pages (/neet-ug/free-mock-tests, /neet-ug/pyq, /neet-ug/2027, /neet-ug/chapter-wise/{physics,chemistry,botany,zoology}); every old JeeLive public address redirects (replace) to its NEET page — no broken JEE page. JeeLive's PyqPublic stays in code, unrouted.
- Phase 31: Rank on NeetLive is NeetRank (marks out of 720; the NEET rank and MBBS / BDS college tools wait for owner-approved NTA / MCC data — PENDING). JEE rank tools moved, unchanged, to features/JeeRank.js (lazy, JeeLive only).
- Phase 31: landing = NEET defaults + the official tagline "Crack NEET with Live Power."; the Mission line = "100% free NEET UG prep …", marked PENDING for the owner's final words.
- Phase 31: the solution label shown to students is "Generated solution" (never "AI generated"); the results PDF already said "Auto-generated step-by-step solution".
- Phase 31: the owner's Hinglish labels are proven unchanged by scripts/neetlive/hinglish_diff_p31.py against the pre-Phase-31 copy (/root/p2/p31_base): diff 0 (frontend 1288, backend 1004 labels).
- Phase 32 follow-up (root G3 iteration 3): Studio / preference / sign-up exams come from the site (structure.form_exams(): MACHINE JEE Main, BITSAT; LOCAL NEET UG). The studio publish hold stays ON (G4).
- Phase 32 follow-up: TEST data, removable — preview fixture `TEST_NEET_FIXTURE_MOCK_1` ("TEST NEET UG Full Mock (fixture)", Live, 180 MCQ, 45 a subject, keys A–D) seeded straight into the preview DB by scripts/neetlive/seed_preview_neet_mock.py (never via publish). Remove with `--remove`. Not real content; never on production.
- Phase 33 (G4 rule): books enter only through Super Admin; the reader is proven on synthetic TEST NEET PDFs (tests/neet_pdf_maker33.py). No AI in reading or cutting.
- Phase 33: new books go up in 6 MB sha-checked parts (book_store.PART); a book whose upload began earlier keeps 512 KB parts (its record names none). A 6 MB part may take 3 minutes.
- Phase 33: LOCAL NeetLive does not re-read a book by itself when the reader version changes (site.json auto_reread false); MACHINE JeeLive keeps auto re-read. The book and each page keep the version they were read with.
- Phase 33: a Hindi page (≥ 50 % Devanagari) is classed other_language and skipped with its reason; Hindi lines on an English page are left out of every question and the page is held for the owner.
- Phase 33: NEET options printed (1)–(4) become A–D on the paper (keys and cut pieces too); the printed digits are kept as printed_labels for the cutter.
- Phase 33: two-column question pages stay held for the owner's column confirmation (JeeLive safety rule kept), though all 180 questions and keys are read.
- Phase 34: a tall figure or table printed against an option label (no blank line) is held, never given to the option (cutter v4). Building a paper's pictures stays PNG + lossless WebP copy made from the PNG (not a second stored file).
- Phase 34: storage keys keep the inner folder name "jeelive/…" under NeetLive's own root `neetlive/` (no new writes reach JeeLive's objects; see NEETLIVE_GATES Phase 34). Renaming the inner folder touches five prefix readers and stays in Phase 39.
- Phase 34: the untagged-paper tags lookup keeps its 404 until Phase 49: the student screens read 404 as "no tags" (lib/questionTags.js null) and 10 suites check it, so it is not a trivial isolated change.
- Phase 35 K4: the studio publication / re-grade hold is a site setting (site.json `released_holds`; MACHINE: none, still held). LOCAL NeetLive lifted it after K1–K3 and the publish proof passed (publish_neet_iso35 31/31, p35_walk OK). To put it back at once: `python scripts/neetlive/content_hold.py on`; the backend reloads on the file change. Every other hold (extraction, source upload, and the rest) stays ON.
- Phase 35 K2: after a key correction, attempt.summary carries the corrected score, so rank and class stats follow it. original_summary and the frozen ledger keep the original, and "Original score" on the result still shows it.
- Phase 35: /api/health adds storage_root_ok (true/false only, never the value) for a read-only production probe.
- Phase 35: TEST data on preview, removable by the owner — book "TEST NEET p35 measure" (its mock is in the Library, Off). It was used once to measure publish time and picture first byte on real storage. Deleting it is refused by design, because the TEST student's attempt reached it.
- Phase 35: the preview attempt stays stored as mode "preview". It is never counted in class stats, rank or score versions (measured). The requirement's "no attempt stored" is met as "none counted"; deleting preview attempts would remove the owner's own result screen.
- Phase 36: NeetLive chapter-wise books go through Master › ChapterSplit (/api/admin/books + /api/admin/master/chapters/*), the path the Upload dialog uses. Their records are the chapter-wise book record in tejas_books and one chapter record a chapter in tejas_book_mocks (title, number, subject, syllabus key). The legacy studio route /api/studio/chapter-books (tejas_chapter_books, the organiser worker) stays as it is: no NeetLive screen sends to it, it is BITSAT / JEE-only and refuses a NEET book with its reason. Its worker is asserted sealed.
- Phase 36: the Chapter-wise switch is the Chapter-wise Tests section's Show / Hide (hidden). site.json `off_at_start: ["chapters"]` (MACHINE: []) hides it once at seed when no chapter test is Live (migration site-off-at-start-p36; preview: hidden, 0 chapter tests). While Off, its tests are hidden from students everywhere (hub, list, My sets, direct open, start), not only the hub card. The owner turns it On in Master (section Show).
- Phase 36: a NEET chapter test whose PDF prints no time takes the Phase 28 rates a question (chapter_minutes: P 1.4 / C 1.0 / B 0.8 / Z 0.8, 180 at most), not the section's flat 60. A printed time still wins. Re-checked on each save, so a fixed subject changes the time.
- Phase 36 S1: a paper's question pictures are the signed public parts /api/media/pack/<paper content hash>/<…>.bin. A complete part now says `public, max-age=31536000, s-maxage=<link life ≤ 1 day>, immutable`: a browser keeps it a year (a new paper revision or replaced picture gives a new name), a CDN only while the signed link lives, so an old link is never served by a shared cache. Incomplete parts stay no-store; every private answer (pack, question picture, links list, owner pages and files) stays `private, no-store` (Protections middleware).
- Phase 36 S1 (measured): the preview ingress (Cloudflare, CF-Cache-Status DYNAMIC) rewrites every /api answer to `no-store, no-cache, must-revalidate`, so on preview no picture is ever cached by the browser, before or after. The app's own header is proven on 127.0.0.1 and in the walk (2nd load 0 parts from the network). Production: owner check (PENDING_OWNER Phase 36).
- Phase 36: in ChapterSplit the row number is the row's place (01, 02, 03), not the syllabus number, so two rows never share a number (tester iteration_395). The Student Choice closed card shows "Mock Tests" instead of "Chapter-wise tests" while the switch is Off.
- Phase 37: "Verified PYQ kind" = the PYQ kind of the catalogue (test_kind pyq in NEET UG › PYQ, NEET UG PYQ · <year>). A paper the owner makes in Master carries master_pyq, so its key can be imported, decided and edited. The locked state ("Verified PYQ papers are locked: only Live or Off") stays for the official-bundle import only.
- Phase 37: the key import works on a Draft only. A Live paper's key changes through Key sudhaaro (Phase 35), so results are re-graded with a version. Rows that agree change nothing, a question with no printed key takes the imported key, and every difference waits for the owner (printed or imported, question by question).
- Phase 37: one paper a year is a site-profile setting (site.json profile.papers_a_year = 1; MACHINE JeeLive has shifts, so no warning). Both the one-a-year and the duplicate (same title, same year) warnings show on save and never block.
- Phase 37: a NEET written question must use one of the four NEET subjects (422), and a pasted block not in them is marked to fix. A pasted block with two option sets, or with no four options, is held with its reason; no AI.
- Phase 37: the NEET 2027 paper section takes exactly one paper (ATTEMPTS one_paper). A second one by Write or PDF upload is refused with its reason; replacing the paper (Replace) is the way to change it. /api/attempt-papers/neet-2027 and /api/shift-papers are a list of one on NeetLive, with no 'shift' field (shift-papers rows carry 'paper': the date). MACHINE JeeLive keeps its shift rows unchanged.
- Phase 37: the PYQ list filters by year (catalogue `year=`); `years` lists the Live years, newest first.
- Phase 37 (walk tooling, TEST only): the bridge proxy now forwards request bodies byte for byte, and the walk builds the photo file in the page. Playwright cannot read the upload body of a disk file picked in a file chooser (it saw 184 bytes); not an app issue.
- Phase 37: an attempt's title is the paper's student-facing name (display_title, else title), so the list, player and result agree ("NEET UG PYQ · 2025"). The NEET 2027 one-paper check is find-then-insert without a unique index; there is a single owner, so this is accepted and recorded.
- Phase 38: after any picture switch, a part's name carries the picture number and a 10-hex hash of the paper's current picture bytes (v<n>-<hash>-, signed). A link made under an older number or other bytes answers 404 "This picture was changed. Reload the paper"; the player falls back to the private pack and fresh links. Year-long immutable caching is therefore safe: new bytes always mean a new name.
- Phase 38: a byte-identical picture already on another question is refused by Picture badlo (409), only where the site says so (site.json unique_pictures true on NeetLive; MACHINE JeeLive keeps its accepted per-slot records, iteration 249).
- Phase 38: the Fix list has an owner button to show every question, because a Live paper has no problems listed and Picture badlo was unreachable there.
- Phase 38 S1: storage delete takes only an item's own folder under neetlive/ and refuses everything else. Emergent object storage has no delete endpoint (405; playbook: objects persist), so the objects are recorded in tejas_storage_left and the app keeps no reference. Real removal happens on Supabase, or when the platform adds delete (PENDING_OWNER).
- Phase 38b: "once-Live" = anything ever published (status not draft, or published_at) or with a student attempt; only a never-published, never-attempted Draft is never-Live. "Delete all" on a Library group (group flag) is refused 409 when any paper in it was once-Live, and the group button is off with the reason shown; single deletes of a once-Live paper stay as before (score lines kept).
- Phase 38b: the NEET fix form offers options A–D only (MCQ_ONLY profile; JeeLive keeps A–E as MACHINE), and the fix API refuses an E option on NEET (422). Red-before evidenced (200 → 422).
- Phase 38b: tests/test_iter390_neet_fixture.py test_studio expected the old publish hold (503); since Phase 35 lifted it on NeetLive (switchable) it accepts 503 capability_held or a clean 422, never a 500.
- Phase 38b: the 2027 lock treats a holder under 2 minutes old as alive (its paper may still be saving), so a stale-holder takeover can never let two papers in.
- Phase 38b (iteration 397): Library Restore into a one-paper section (NEET 2027) goes through the same tejas_one_paper lock as create; two papers of one such section in one restore, or another paper holding it, → 409, nothing restored.
- Phase 38b: choosing many papers (batch "Chune hue delete karo") is the same as Delete all: off with the reason when any chosen paper was once-Live, and the API call carries group:true for more than one test. A single once-Live paper can still be deleted on its own (score lines kept). The owner-only API without the flag is not blocked (MACHINE JeeLive suites delete batches).
- Phase 38b: delete_folder checks Supabase (sb://) paths inside the item's own folder too.
- Phase 39: every PDF-opening path (t200 check / pictures / release read / machine cuts, matched check) runs in the sealed worker `tejas/pdf_seal_worker.py` (chroot, uid 65534, seccomp, CPU/memory limits); the API process never opens a PDF there.
- Phase 39: new storage writes use the NeetLive inner folder (`neetlive/books/…`, site.json `inner_folder`); old `neetlive/jeelive/…` objects stay where they are and stay readable — nothing copied or moved.
- Phase 39: "stuck upload" = still uploading and no part for 15 min (`payload.last_part_at`); shown on the Machine screen with the plain next step.
- Phase 39: the 3,800-page TEST book is the 40-page TEST mock repeated (fonts subset, 79.5 MB) so it fits the 100 MB limit; student p95 threshold for big reads stated as ≤ 250 ms per request, result ≤ 1 s.
- Phase 39: a stalled upload stays on the Machine screen until the owner deletes it (no auto-hide): a half-sent book is never silently forgotten.
- Phase 39: machine faults in the sealed worker ("Parser isolation unavailable.", over its safe time) are shown as they are; only a PDF that will not open says "PDF khul nahi saka".
- Phase 42: the G4 proof chains the eight roads' own suites on one database; between PYQ Live and the 2027 road the 2027 paper goes to the Library and the proof waits out the Phase 38 two-minute "still being saved" rule (clock moved in TEST), the rule itself unchanged.
- Phase 42: owner screens on NeetLive no longer show "JEE Main": the SEO switch heading uses the site's exam name (PROFILE.key), and JeeLive's own Library clean-up line shows only on JeeLive (Hinglish labels unchanged).
- Phase 42: stuck uploads get "Library mein bhejo" (existing dismiss route, restorable), not a delete.
- Phase 43: delete account takes an optional reason from a fixed list (exam_done / not_useful / privacy / other), stored in the deletion record only when given; free text is refused so nothing personal is kept.
- Phase 43: tap targets ≥ 44 px for the laptop header hub links and every footer link (min-height / min-width 44 px); the footer logo below the fold loads lazily.
- Phase 43: the legacy e1 test test_tscheck_studio_neet.py now expects the post-hold behaviour (an empty TEST studio set is refused 400 on its own merits, never 503, never Live).
- Phase 43: the "180 questions · 180 minutes · +4 / −1" line is the hero's three tiles (series card), kept as is; the series is hidden on the preview so the hero shows COMING SOON / "Series coming soon" and the sign-in pop-up is the homepage's own (5 s, never on Android).
- Phase 46 T1: the latest key version is the default score everywhere (result, analysis, PDF, My Tests, leaderboard, class stats, rank); "Original score" stays one tap away. The one-time celebration and the friend / cohort comparison stay on the original as submitted (they say so).
- Phase 46: "not set up here" reads (question tags of an untagged paper, Dream with no app server, the invite link with no tracking key) are asked softly by the student screens (?soft=1 → 200 with none / off and the same calm words); the plain endpoints keep their 404 / 503 contracts.
- Phase 46: the share picture prints site.json public_host (neetlive.ai); the production-domain picture is owner-pending until the domain exists.

## Final domain — every place that depends on it (Phase 54; root decision (A), public identity only, Dec 2026)
ONE LOCAL setting `site_url` = `https://neetlive.ai` (backend `assets/exams/site.json` + frontend `src/exam-site.json`; MACHINE default None = the old behaviour, JeeLive unchanged). Nothing needs a code change or a rebuild when the domain serves.
| Place | Reads now |
|---|---|
| Prerendered canonical, og:url, og:image, twitter:image, JSON-LD url / logo (frontend/scripts/prerender.js), the noindex sign-in shells' static og / twitter image | `site_url` via `frontend/src/seo/origin.js` `SITE_ORIGIN` |
| `sitemap.xml`, `robots.txt` Sitemap lines | `site_url` (SITE_ORIGIN) |
| Runtime head tags after client navigation (frontend/src/seo/Head.js) | `site_url` (SITE_ORIGIN) |
| Guides sitemap `/api/guides/sitemap.xml` | `site_url` (tejas/site.py `public_origin()`) |
| Site texts naming the site (test-pass message), share picture + PDF footer | `site_url` host (`public_name()`; the test-pass text keeps its Hinglish `{site.host()}` byte-identical — test_pass.py imports `site.public` as `site`; `public_host` = neetlive.ai keeps priority for the picture) |
| IndexNow site | `INDEXNOW_SITE_URL` if set, else `site_url`; stays OFF: it acts only when the request came in on that host (or www.) and INDEXNOW_KEY is set — before the domain serves every request comes in on the deployment host |
| App-link fallback (tejas/app_connect.py) | `site_url`, else `JEELIVE_SITE_URL` |
| CORS / own-origin write check | FRONTEND_URL (deployment host) + `CORS_ORIGINS` + LOCAL `own_origins` [https://neetlive.ai, https://www.neetlive.ai]; anything else refused (preflight 400, write 403) |
| NOT site_url (by decision) | API calls: `REACT_APP_BACKEND_URL` (frontend lib/api.js, prerender's guide / PYQ reads); the picture base without a CDN: the serving host (FRONTEND_URL, tejas/choice.py `picture_base`) |
Test `backend/tests/site_url_iso54.py` (build + server halves): red on the old build / without the LOCAL keys (12 FAIL), green 23 / 23. Known old red outside the guards: `tests/test_p6_hosts_isolated.py::test_ledger_no_open_rows` (host ledger row `scripts/neetlive/brand_name.py:13 jeelive.ai`, a Dec 10 tool, not this change).

## Series days — one source of truth (Phase 55, root decision)
The home series' days live in the DB (`tejas_series_schedule`), seeded once from the LOCAL placeholders, edited only in the owner's date editor. `live_series.FIRST / TOTAL / LAST` stay as the LOCAL seed for old imports only; every surface reads `series_days`. After the series starts only future days can change; nothing moves into today. The one-time celebration and other Phase 46 rules are unchanged.


## Witcircle model (owner, 11 Dec)
- The JeeLive app becomes **Witcircle**: ONE app for JEE (data from JeeLive) and NEET (data from NeetLive). NeetLive builds no mobile app of its own (`memory/product/overview.md` › "Witcircle model").
- NeetLive supplies Witcircle EVERY NEET content and test feed: catalogue and sections, mocks, questions, PYQ, chapter-wise, Student Choice, Score 650, High Chance, Misfire, Matched, the series days and papers, packs and pictures, keys and solutions after release, key corrections, results and analysis data, and the test data Rank needs. Witcircle supplies back only Rank and Rapid Fire.
- The pipeline is built in G9 (Phases 83–84) against a stand-in Witcircle server; the real connection (86) waits for Witcircle's address, key and contract.
- Until then, every phase: (1) `APP_START.md` and `APP_CONTRACT_NOTES.md` stay current with anything that changes a feed's shape; (2) no design that makes server-to-server supply hard later: content addressable by stable id plus revision or epoch, pictures by immutable hash URLs.
- Recorded at the Phase 63 save point (root message, 11 Dec).

## High Chance chapter-wise switch saved Off on the preview (root, Phase 74 follow-up, 12 Dec)
- Before, the switch had never been saved on the preview, so it read its code default "Sab students" (`state_of` → 'all'; JeeLive owner decision of 4 Dec) and `/api/high-chance/chapterwise/open` said open, although with every subject Off students saw nothing.
- Root asked for a deterministic state. It was saved **Off** through the owner's own control (`PUT /api/admin/high-chance/neet-ug/chapterwise`, state `off`, revision 0 → 1, audited "High chance chapter-wise switch" / off).
- Checked after the save: TEST student 9000062062 gets `chapterwise/open` → `{open: false}`. All four HC subjects are still Off. The code default is unchanged (JeeLive byte-identical). The owner opens chapter-wise from Super Admin → High Chance when he wants it.
- Nothing else on the preview was changed. Preview frozen for root's G7 gate check.

## Matched home pack on NeetLive (root, Phase 75 start, 11 Dec)
- NEET UG is Matched's home pack, read from the profile (`exam_pack.home()` = profile slug). Its cards live in the full Yaad database `tejas_yaad_cards` (on NeetLive it holds only NEET), so every Yaad action (list, edit, undo, Excel, join, Taaza karo, sheet, paid reading) works on NEET exactly as on JeeLive. `tejas_exam_cards` stays for any other pack; none is seeded on NeetLive.
- Profile keys (backend `exam_profile.JEE` defaults keep JeeLive byte-identical; NeetLive sets them in `assets/exams/site.json`): `other_packs` (JeeLive true: JEE Main + NEET UG + BITSAT packs; NeetLive false: `exam_pack.ids()` = ['neet-ug'] and `load()` refuses any other pack) and `series_section` (JeeLive "AITS"; NeetLive "Series", the home series' section in Yaad). Frontend: `PROFILE.series_section`, `SERIES_MOCKS` from the site's series days.
- Matched AITS rubric from the profile: exam, 50 mocks (series days) × 180 (paper), P/C/B/Z, MCQ only, ids `AITS-M01-Q001` (Q digits from the paper size, as Score 650's `BL-01-001`); card keys `M01-Q001`. "AITS" stays as the id prefix (All India Test Series; NEET coaching uses the same word); owner screens say "Series".
- JeeLive's ten known defects of the JEE AITS book are seeded only for the JEE series. NeetLive starts with none.
- When the Engine Pack has no chapter list yet, Yaad's chapter list and the reading prompt use the home pack's own chapters (NeetLive: the 82 NCERT chapters with their topics). JeeLive's pack has no chapter list in the pack (`source`), so nothing changes there.
- Proof: `exam_neet_iso75` (no JEE pack loads; Exams tab; Card banao across all six sections; MCQ only; no NEET fact in engine code); the JeeLive Matched and Yaad suites give the same results before and after (20 suites; `exam_pack_check` run under the JeeLive profile by `tests/jee_site_run.py`).

## Phase 81: Students tak is Off by profile
- `matched_students`: NeetLive 'off' (Off hides every student Matched door), JeeLive 'auto' (unchanged). The preview stays Off. The owner turns it On only after NEET UG 2027 and a Pass in Jaanch.
- The student JSON keeps the machine field `jee` (the real paper's question) because the Witcircle shape is shared. It is not shown as a word on screen. This is recorded in APP_CONTRACT_NOTES.

## Phase 81 fix round (root iteration_10)
- **Series ids on NeetLive.** The stored id stays `AITS-Mxx-Qyyy`, because the shape is shared with Witcircle. Every owner screen shows it through `nl()` as `Series-Mxx-Qyyy`: the Cards table, the card panel title, the pair view, and the hand-pair placeholder.
  - Exports (`cards.csv` and the `report.xlsx` Jodiyan sheet) keep a stable **ID** column holding the stored id, followed by a **Series ID** display column (`exam_profile.id_cols` / `id_cells`).
  - JeeLive is unchanged: there, the single column is still "AITS ID".
- **"Padhai chalao" asks first on NeetLive.** When the estimate (cards left × price per card) is above $0, the switch returns `need_confirm` with the price, and only "Haan, padho" (`confirm: true`) turns it On. The press is audited as "on (confirmed)". At $0 it switches On directly.
  - This is gated by the profile (`matched_auto_ai` False), so JeeLive's switch is byte-identical. Root may extend it to JeeLive.
- The 50 Mocks tab says "Har mock 180 sawaal ka." on NeetLive only.

## Phase 81 follow-ups (root iteration_11)
- **Yaad cost line on load (shared, JeeLive too):** `GET /api/admin/matched/yaad` first brings the cards in (`YS.sync()`, the same as "Taaza karo", no AI) when Yaad was never synced. The cost line is therefore true on first load, not "Padhne ko kuch baaki nahi."
  - Once synced, the 2:30 AM nightly refresh and every switch press keep it fresh, as before.
  - JeeLive's 20 Matched / Yaad suites are unchanged. Production JeeLive was already synced, so nothing changes there.
- **The G6 TEST series fixture rolls by IST day.** `seed_preview_g6.py` now also opens day 1 at once (the TEST clock), so it is "open today" at any hour; it must be re-run once each new IST day.
  - The e1 G6 tests now read the day-1 paper and dates from the fixture instead of hard-coding the gate day's ids. The assertions are unchanged.

## Phase 83: the Witcircle feed v1 (root, final)
- Pull-based, versioned `/api/feed/v1/...`, exam `neet-ug`; cursor delta with tombstones; ETag pages.
- Signed with HMAC-SHA256 and the NEW key `WITCIRCLE_FEED_KEY` (±5 min, nonce once).
- Off without the key or with the owner switch Off (the default): 503 `{off: true}`. The key is not set on the preview.
- Pictures are immutable content-hash URLs (`public, max-age=31536000, immutable`) stored under the neetlive storage root; originals stay private.
- Keys, solutions and correct flags never go out before release. Key corrections go out as new versions plus regraded results. Students appear only as HMAC pseudonyms. Only Live / released content is fed.
- Builder choices:
  - Ordinary papers' keys are not sent globally (only per submitted attempt). Phase 84 asks the owner whether Witcircle may grade on its side.
  - Misfire is sent as rules; per-student Misfire is derived from `results`.
  - The Super Admin link is NeetLive-only (`profile.witcircle_feed`); JeeLive's screens are unchanged. Its backend doors answer 503 off without a key.

## Phase 84 (root): ordinary papers' keys stay at NeetLive (PROVISIONAL)
- Witcircle does NOT get ordinary papers' keys in v1. Witcircle students take tests through NeetLive's student APIs, and NeetLive's server grades them. Keys go out only as in feed v1 (a released series day; otherwise inside a submitted attempt's result).
- Provisional: revisit when Witcircle's contract arrives. The owner confirmation item is in PENDING_OWNER.

## Phase 84: Witcircle inbound relays (root)
- Same HMAC and key as feed v1, address `WITCIRCLE_SERVER_URL` (neither set on the preview). Never JeeLive or Tribe: `app_connect` is blank on NeetLive via `profile.witcircle`.
- The student is only the p_ pseudonym. 3 s timeout; breaker 5 failures / 60 s → open 30 s.
- Rank and Rapid Fire owner switches are Off by default. On with no server or key gives 409. Off hides them from the navigation and Home; the direct URL is a calm shell.
- Calm copy is "Abhi jud nahi paaya. Thodi der baad try karein." with Try again, never a sign-out. Replies are sanitised. Dream is on 0–720, and the title is "NEET rank & college predictor".
- One Rank switch covers Rank, Dream and Mission (all three live on Witcircle's Rank); Rapid Fire has its own switch.
- JeeLive: the frontend keeps its own Rank screen and nav (`useWitcircle` returns rank shown on JeeLive), and the backend profile `witcircle` is False.

## Phase 87 (G10 I): NEET PYQ public pages + NEET Guides (12 Dec 2026)
- **Root's decisions:**
  - Year-only addresses `/neet-ug/pyq/{year}` and `/neet-ug/pyq/{year}/q{n}` from `pyq_year`, with no shift.
  - Text, options and the owner's solution come from the published PYQ paper itself. The key is the paper's current one, which is the latest answer-key ledger version (older versions stay in `tejas_set_versions`).
  - "PYQ pages" Off → 404. "Google pages" Off → noindex and no sitemap.
  - Canonical on `https://neetlive.ai`, Quiz / Question JSON-LD (PYQ) and Article JSON-LD (guides), `Cache-Control: public, max-age=300, s-maxage=300`. The preview never sends IndexNow.
- **Builder decisions:**
  - **Where the code lives:** the NEET half is `backend/tejas/seo_pyq_neet.py`. JeeLive's JEE Main half in `seo_pyq.py` is byte-identical, so JeeLive's pages are unchanged. Both share the two switches (`tejas_site_flags 'seo'`) and the cache that "Sirf mera hal" and the switches clear.
  - **One markup source:** the backend builds each page's HTML once. Three consumers use it:
    - `GET /api/pages/neet-ug/pyq/...` gives full no-JS documents with true 404s.
    - `GET /api/public/neet-ug/pyq/page` gives the app's copy, drawn by `features/NeetPyqPage.js`.
    - `GET /api/public/neet-ug/pyq?full=1` feeds the build: `scripts/prerender.js` writes the static pages, with noindex and no sitemap line while Google is Off.
    - Maths stays as `$…$` spans that KaTeX draws in the app and the build. Without JavaScript the TeX reads as written.
  - **What is public:** only papers students can open (published, not owner-Off, audience all, section `neet-ug:pyq`), one per year (the newest published).
  - **What is held, with a reason on "Roke gaye sawaal":** the owner's hold (`tejas_seo_holds`), no key or a key outside A–D, bonus, dropped, options missing, a non-NEET subject, or a forbidden word / phone / id in the text (REQ-460: such a question is held, so the page scan stays 0).
  - **Solutions:** the owner's own solution shows only while "Sirf mera hal" is On and the question has one. No AI solution is shown on NEET pages.
  - **TEST scope (root's option b):** a TEST paper (title starting "TEST") follows only the owner's TEST-scope switch (`tejas_site_flags 'seo_test'`), never the real switches, and a real paper never follows the TEST scope. On preview, all are Off.
  - **Headers:** the `/api/pages/*` and `/api/public/neet-ug/pyq*` replies keep their own `Cache-Control` / `X-Robots-Tag` (server.py `Protections.PAGES`). Everything else keeps private, no-store / noindex.
  - **Guides:** a .docx keeps its pictures (Emergent storage `neetlive/guides/pics/<sha>.<ext>`, served at `/api/media/guides/<sha>.<ext>`, immutable; Mongo holds only path / type / size), its tables (`|` rows → table blocks) and Hindi. `/api/pages/guides[/slug]` serves the no-JS HTML with Article JSON-LD. The title comes from the profile: "NEET Guides" on NeetLive, "JEE Guides" on JeeLive.
  - **IndexNow:** the owner's "Abhi bhejo" on preview answers `refused: "preview never sends"` (nothing sent; the existing `live()` check), and the card shows it.

## Phase 87 resume (12 Dec 2026): "shift", pocket T, pocket Q
- **Root's decision on "shift":**
  - The public PYQ-page word scan (`tejas/seo_pyq_neet.py` `bad_words` / `scan_pages`, used by its gate) no longer holds a question for "shift" in its science sense: Doppler shift, phase shift, red / blue shift, a shift in equilibrium, the graph shifts, a lens shift of 2 cm.
  - It holds only the exam-structure uses (`EXAM_SHIFT`):
    - "Shift 1" … "Shift 9", "Shift I / II / III / IV", "shift-n", each not followed by a unit, so "a shift 2 cm" is allowed;
    - "morning / evening / afternoon shift";
    - "<month> [day] [year] shift" (for example "January shift", "April 8 shift").
  - JEE / IIT / JoSAA / BITSAT / Maths / Mathematics, phones and ids are still held as before.
  - Only this scan changed. The student UI word rules, JeeLive's `seo_pyq.py` and every other walk or word check are unchanged.
  - Tests in `tests/seo_pyq_guides_iso87.py` cover both directions: 5 science pages published, and 7 exam-structure ones held with the reason "words".
- **Pocket T ("Search se students"):** `tejas/seo_students.py` KINDS also counts NeetLive's year-only addresses: `/neet-ug/pyq/{year}/q{n}` = PYQ question, `/neet-ug/pyq/{year}` = PYQ paper, `/neet-ug/pyq` = PYQ list. JeeLive's `/jee-main/pyq/…` patterns are unchanged. The card itself is unchanged (counts only, from `signup_source`).
- **Pocket Q (dark):** the app's copy of the PYQ pages and guides (`/neet-ug/pyq/…`, `/guides/…`) follows the app's theme, light and dark. The walk `p87_walk.py` checked 340 / 390 / 1440 × light + dark with 0 problems, and a dark screen was read for contrast. The no-JS HTML (`/api/pages/…`) and the prerendered build pages are light only, as JeeLive's SEO pages are.

## Phase 89 (G10 II): sitemap, robots, titles, 404, old paths, IndexNow (12 Dec 2026)
- **How public pages are served:**
  - Measured on production: the static host serves every built file under its clean address (`/neet-ug/pyq` → `neet-ug/pyq.html`).
  - Any unknown address gets `index.html` with HTTP 200, and every static reply carries `no-cache, no-store`.
  - Only `/api/*` reaches the backend. So crawlers get every public page from the static host, and no `/api/pages` door is needed.
- **robots.txt:** `public/robots.txt` and the build's copy both carry:
  - `Allow: /`
  - `Disallow: /super-admin`, `/studio`, `/api/`
  - `Allow: /api/media/guides/` (guide pictures)
  - `Sitemap: https://neetlive.ai/sitemap.xml`
  - The guides are in sitemap.xml, so the old `/api/guides/sitemap.xml` line is gone.
- **Sitemap:**
  - `scripts/sitemap-split.js` keeps one `<urlset>` up to 50,000 URLs / 50 MB, and beyond that writes a `<sitemapindex>` over `sitemap-N.xml`.
  - Only indexable pages are listed. TEST guides (slug `test-…` or heading "TEST…") are noindex and never in any sitemap, the backend `/api/guides/sitemap.xml` included.
- **Home JSON-LD:** Organization + WebSite with name "neetlive.ai" and the slogan "Crack NEET with Live Power". These come from `pages.json` `site.ld_name` / `site.slogan`; a site without them (JeeLive) keeps its name.
- **Search Console slot:** `site.google_site_verification` is empty, and the meta tag appears only when it is set. The owner is advised to verify by DNS TXT instead (no app change).
- **404:**
  - `build/404.html` is the NeetLive 404 page (noindex), for a host that uses it.
  - Today the host answers unknown addresses 200 with the app shell. The guard script marks them noindex and the app shows "This page isn’t here".
  - A true HTTP 404 needs a platform rule (PENDING_OWNER).
- **Old JEE addresses (NeetLive only):**
  - `src/seo/redirects.json` covers 15 addresses, including /exams/jee-main, /series/all-india-jee, /score-200 → /score-650, /jee-main/* and /bitsat/*.
  - The build writes each as a redirect file: `meta refresh 0` + canonical on the NEET page + noindex + `location.replace`.
  - The app's own redirects (App.js) are unchanged. A true HTTP 301 needs a platform rule (PENDING_OWNER).
- **Sign-in-only screens:** `/exams` and `/exams/neet-ug` (the catalogue sends signed-out visitors to the login), `/profile` and `/home` get the noindex shell, like /login.
- **IndexNow:**
  - It sends only when every condition holds:
    - this is not the preview (FRONTEND_URL or the request host on `*.preview.emergentagent.com` / localhost);
    - INDEXNOW_KEY is set;
    - the site told about is the site's own `site_url` host, neetlive.ai;
    - the request came in on that host.
  - Before posting it also checks that `https://neetlive.ai/<key>.txt` answers the key.
  - **Key file:** the static `public/152a…txt` is removed. The build asks `GET /api/public/indexnow-key` (404 while the key is unset) and writes `build/<key>.txt` only then.
  - Proven in `tests/seo_indexnow_iso89.py` with a stub receiver.

## Phase 91 / 92 (G11 I): capacity model, bottleneck ledger, page weight (12 Dec 2026)
- **How capacity is measured:**
  - The real app runs over real HTTP as **4 uvicorn worker processes** (`CAP_WORKERS`) bound to one shared disposable NEET DB, round-robin.
  - The test harness accepts `ISO_TEST_DB_NAME` (only `tejas_isolated_*`), so the workers share the parent's DB.
  - DB reads / writes come from MongoDB's profiler on the TEST DB (a 1 GB capped `system.profile`, counted by time window); CPU and memory come from /proc.
  - Pictures are read-only from the preview's TEST p35 paper.
  - `capacity_iso91.py --compare` re-checks within ±20 % (JRN-430).
- **Labels:** every number in CAPACITY_10M.md is labelled measured or estimate. **10M is a design target, not achieved.** The arithmetic is re-runnable (`scripts/neetlive/capacity_10m.py`).
- **Page weight is measured on the production bundle,** not the dev server: a same-origin proxy and Chromium's CDP throttling (390 px, slow 4G, CPU 4×).
  - There is a budget guard per route (`p92_budget.py` + `WEIGHT_BUDGET.json`).
- **Platform, not fought:** static `no-cache, no-store`, and the Emergent template's third-party scripts (emergent-main.js, PostHog) are platform / owner-pending.
- **Service worker: considered and deferred** (stale-player risk in a live exam).
- **Results charts:** making them load on demand was tried, measured with no gain (the analysis is the default view), and reverted. It moves to Phase 95's slim result (ADR-4).
- **Early read for the NEET series page:** `scripts/early-reads.js` gains `^/series/all-india-neet$`. It is timing only, and JeeLive's row is unchanged.

## Phase 92: CTO decisions on third-party scripts and measurement tools (12 Dec 2026)
- **Emergent platform script:** kept as it is (`emergent-main.js`, deferred; the platform needs it).
- **PostHog: kept, same project, same config, same events, but it never blocks first paint.**
  - The template's inline stub stays in `public/index.html`. `posthog.init` (which inserts `array.js`) now runs only after `window` load + `requestIdleCallback` (5 s timeout).
  - **Never on question / answer screens:** `/attempts`, `/results`, `/rapid-fire`, `/preview`, `/matched`, `/studio`, `/super-admin`, `/saved-drafts`.
    - Landing there, it is not loaded at all.
    - Arriving there inside the app, `before_send` drops every event (so no question / answer content is sent), and session recording is stopped if it was running.
    - Leaving, recording resumes only if it had been running.
  - `App.js` tells the page on every route change (`window.__nlAnalyticsRoute`). The app sends no PostHog events of its own.
- **Tools never touch preview fixtures:**
  - `p92_weight.py` and `p92_walk.py` run their own app worker on their own disposable DB with their own TEST mock (dropped at the end).
  - `capacity_iso91.py` reads nothing from the preview by default (`--pictures-from-preview` is opt-in and read-only).
  - The earlier preview side effects were removed with audit entries `test_data.remove` (actor `system:phase92-cleanup`); backups are in `/root/p2/p92_cleanup_backup*.json`.
- **CSS purge (pocket "global CSS"):** `scripts/neetlive/p92_css_dead.py` cuts only rules that can never match.
  - A rule counts as dead when every selector has a class that no source, server HTML or built library code can produce.
  - The exact bytes are cut; nothing else is rewritten. Library CSS and `components/ui` are never touched.
  - Proof: the computed-style walk `p92_walk.py`, every element of every screen identical before vs after.
- **Unused dependencies removed:** `axios`, `zod`, `@hookform/resolvers`, `cra-template` (never imported anywhere). `react-scripts` stays (craco runs it).

## Owner change, 12 Dec 2026: the Student Choice tile is always shown ("Icon to dikhna hi chahiye")
- **Supersedes:** the G7 / Phase 75c decision "the Student Choice tile is hidden while Choice is closed". NeetLive only; JeeLive already always showed it and is unchanged.
- **The tile:** the Home Practice grid's STUDENT CHOICE tile always renders for signed-in students: same look, same position, same testid.
  - Closed (pick / random / shuffle / misfire all Off): its line reads "jaldi khulega". It is calm, with no red or error look.
  - Tapping it opens `/choice`, which shows the existing closed card ("Student Choice abhi band hai").
  - Open, and misfire-only: unchanged.
- **The data:** the tile now reads the new tiny `GET /api/choice/status` → `{open}`.
  - It always answers 200, with no personal data, using the same rule as the bank.
  - Home no longer logs the bank's 404 in the console.
  - `/api/choice/bank`'s 404 contract is unchanged (the app uses it).
- **ChoiceCard (the second Home card):** unchanged.
- The new line is recorded in COPY_LEDGER.csv.

## Phase 93: paper delivery at scale (12 Dec 2026)
- **One shared pack per paper revision.** The questions a student sees are one immutable body, `GET /api/packs/{sha256}`. It is public, has no cookies, uses a strong ETag with 304 and `max-age=31536000, immutable`, and is CDN-ready. An allow-list check stops any key, solution, correct flag, owner field or personal field from getting in.
- **Additive and switched.** The start / attempt read leaves the questions out only when the site's `split_pack` is on (NeetLive site.json) AND the client sends `X-NL-Pack: 1` (the NeetLive website). In every other case the response is exactly as before: JeeLive, the app, old clients and finished attempts. Rollback is the switch.
- **Start limit.** `start_limit: 10` start requests a minute per student, in each process, for NeetLive. The 11th gets a calm 429: "Thoda ruko, paper khul raha hai. Ek minute baad phir se Start dabao." It comes with Retry-After. JeeLive's default is None (no limit, as before).
- **CDN optional.** `MEDIA_CDN_URL` unset gives exactly today's behaviour. When it is set, picture links and the pack's `cdn` field point at it, and the player falls back to the API by itself.
- **Pre-open warm-up.** Every 5 min, a NeetLive-only loop builds the paper pack and pictures for papers opening in the next 30 min.
- **Shared cache.** Each process keeps its own LRU (64 MB) with single-flight, and MongoDB `tejas_student_packs` is the shared back-up. Redis and a real CDN are Phase 100 switch-overs (owner-pending accounts).
- **Picture 304.** `/api/media/pack/...` answers 304 on a matching ETag. This is shared-safe: it only happens when a client sends the tag.

## Phase 94: answer saves at scale (13 Dec 2026)
- **Additive and opt-in.** `POST /api/attempts/{id}/answers/batch` is served only when the site's `batch_save` is on (NeetLive site.json) AND the client sends `X-NL-Batch: 1`. The NeetLive website does this because `batch_save: true` is set in frontend exam-site.json. In every other case the one-answer save `PUT /answers/{qid}` is used, byte for byte as before: JeeLive, the Witcircle app, old clients.
- **Device.**
  - Changed answers wait at most 1.5 s from the first change (window ≤ 2 s). They are sent at once on a question change, page hide (keepalive), submit, and in the paper's last 5 seconds.
  - The queue stays durable: the existing localStorage drafts (`tejas-draft-<user>-<attempt>`, written synchronously, read by Saved drafts) plus a second copy in IndexedDB (`nl-answer-queue`), written when the main thread is idle so it never holds up the tap's frame. The player reads the IndexedDB copy when localStorage has none.
  - localStorage stays first because it survives a tab closed in the same instant, and an IndexedDB transaction may not. The CTO asked for "IndexedDB, falling back to localStorage"; both copies are kept, and either can restore the queue.
- **Server.**
  - The batch_id is the idempotency key. Its receipt lives in `command_receipts`, which every view already hides.
  - Each answer's `revision` is its per-question sequence. An answer is applied only when it is NEWER than the stored one, so an old batch arriving late changes nothing. The device sends max(server revision, highest revision sent) + 1, so an edit made after a lost reply still wins.
  - One `find_one_and_update` with the status, deadline, opening-second, save-limit and Solution guards inside its filter. There is no read first: owner, pack and question types are cached per process after the first batch.
  - The stored answer has the same fields in the same order as the one-answer save writes, along with first_answers, visited, confidence_changed, server_seq and command_count. Grading is unchanged.
- **Fallback.** A bonus-rule paper, an open or locked Solution, or an ended paper gets a 409. The device then uses the one-answer save, whose own rules and words decide. A paper still opening gets 409 + Retry-After 2 (wait).
- **Back-pressure.** The batch path is in the existing admission lane `live` (503 + Retry-After under overload). There is a per-student budget of 240 batches a minute per process (`batch_limit`; 429 + Retry-After, with calm words). The device backs off with Retry-After + jitter and never drops an answer.
- **Write concern (ADR, pocket L).** Unchanged: `w: majority, j: true` (tejas/db.py). Saves are made cheaper by doing fewer operations (no read, merged changes), not by weaker durability. A save is acknowledged only once it is on the majority and in the journal. The replica-set chaos run proves this through two step-downs.
- **Indexes (M).** The batch update finds its attempt by the unique `id_1` index (checked by explain). No new index is needed.
- **Owner audit (W).** `POST /api/owner/answer-audit/{attempt_id}` (owner only, read only) takes a device's answer log and lists every question where the device and server differ.

## Phase 95: submit, grading and results (built 14 Dec 2026, waiting for the independent check)
- **Save +19 % (from Phase 94) closed:** same build, batch_save OFF vs ON, 10 × 5 interleaved → no regression (pod's two-peak timing; G11_GATE Phase 95 A).
- **Grading workers:** NeetLive's processes sweep the MongoDB grade queue (`grade_sweep`).
  - A fresh job is left to the submit / result request that dispatched it (5 s settle).
  - Older queued jobs, and jobs whose 60 s lease ran out (a dead worker), are taken in lane-width batches through the existing atomic claim.
  - There is no new infrastructure; the managed queue is Phase 100. Grading code is unchanged, and the ledger is frozen once, so a resumed job gives the identical score.
- **Summary first (server):** `view=summary` + `X-NL-Result: 1` returns 2.6 kB. Without both the switch and the header, the response is the same as before. The client screen is not switched yet.
- **Limits and words:**
  - PDF: 5 / min / student (`pdf_limit`), with calm Hinglish words.
  - Regrade: shows owner progress (`regrade_progress`).
  - While grading: "Result taiyar ho raha hai…" (`result_calm`).
  - All three are recorded in COPY_LEDGER.
- **Unchanged:** the corrected-default / original rule, series release, server auto-submit, leaderboard (Phase 96), My Tests paging (already paged).
- 14 Dec: the NeetLive result screen reads `?view=summary` (X-NL-Result: 1) first, also for its grading polls, paints a SCORE card (score + subjects), then reads the full result once. The full result still drives the whole screen, so no screen field can go missing; JeeLive and old clients read the full result as before.
- An open (unsubmitted) attempt gets the same 403 for the summary view as for the full result.
- 13 Dec (iteration_20 fixes): the summary view returns the asked version's ledger summary (as the full result), so "original" stays the original after a key change. The regrade progress lives in job.regrade; job.progress stays the shared 0–100 number. The owner's Key sudhaaro page shows "Dobara jaanch chal rahi hai: done / total attempts." while it runs (NeetLive regrade_progress).
- Preview checks that start papers never sit as the fixture students (starting resumes their in-progress paper); E1 uses a fresh TEST runner.

## Phase 96: leaderboard and rank at scale (13 Dec 2026)
- **ADR-B · live counts, not a stored copy of the board.**
  - The board rows were already one Mongo entry per student per class (`tejas_class_entries`). The places came from `tejas_class_stats.scores`, a full rebuild every 5 s (small class) or 10 min (big class), and each board read built the whole analysis (≈ 97 ms CPU).
  - With NeetLive `board_live`, each class keeps `tejas_board_counts` (class, score → count) and `tejas_board_meta` (v, ready).
  - The entry's `counted` field and the count move in one atomic step per entry, so a retry or a race never counts twice.
  - Place = 1 + the number of better scores; ties share a place.
  - Test accounts are taken out at read, and the viewer is put back if he is one. Staff are never entries. Same G5 rules.
- **Board reads** no longer build the analysis; they use the same class state the analysis is built on. The analysis, Compare and the result's place read the same live counts, so all agree; the analysis rebuilds when the counts change.
- **Per process:** the counts of a class are kept while its version is unchanged (1 cheap meta read per request, TTL 2 s), and the top 50 rows likewise. There is no shared cache adapter to use for boards, so cache down → MongoDB, same values.
- **Grading** now writes the student's class entry at once (flag on). Before, it was written on the first board read.
- **Key correction (G):**
  - During the regrade, moved attempts keep their old row (`class_prev`), so every board shows the old class whole.
  - At the end, the job is marked `board_switched` (every process switches within 1 s); 1.2 s later the old rows leave.
  - A student who first submits during the regrade sees the new, partial class.
- **Owner checker** `GET /api/admin/boards/{set_id}/check`: owner only, read-only. It compares each class's counts with a fresh count of its entries.
- **REQ-524 reading:** the live board is byte-identical to the old board whenever the class statistics are fresh. Between the old rebuilds it is the fresher one: the old board's places lagged up to 10 min on big classes, which JRN-470 does not allow.
- **Unchanged:** the Witcircle `rank` feed, series-rank and the series board (their own rules).
- **Flag off (JeeLive):** nothing is counted, and boards read exactly as before.
- **question-tags 422:** the tags door's path rule allows only `[A-Za-z0-9_-]{3,80}` ids. TEST fixture ids with a space got 422 before `soft` was read. The client now does not ask for an id the door cannot answer (null, as the 422 gave); the server contract is unchanged.

## Phase 97: sign-in, session and public routes (13 Dec 2026)
- The session check stays as built: JWT signature + expiry first (HS256 pinned), then the per-process 10 s student session cache. Revocation (owner block, account delete) is seen on every worker within 10 s (measured 10.2 s on 4 workers; target ≤ 30 s). There is no separate revocation list: the 10 s cache already bounds it below 30 s.
- NeetLive `auth_soft_address`: the number's wrong-PIN wait stays strict, the address's is soft (a correct PIN signs in; a wrong one gets the same 429 words). Residual risk R1 is in SECURITY_REVIEW_P97.md (edge rule in Phase 98 / 100).
- NeetLive `signup_ip_limit` 600 per address per 15 min (was 60). PIN change / reset stay at 60.
- NeetLive `staff_login_audit`: one audit row per staff sign-in try, with hashes only and never the password.
- `/health` is an alias of `/api/health` (no DB work). Public max-age answers are unchanged and proven non-personal.
- Carry-over: the TEST fixture 6000000933's in-progress paper gets a 30-day window from `seed_preview_g5.py`, which pushes it out again on every run. This is refused unless the owner marked the student a test account, and only that one active attempt is touched.

## Phase 98: the live-day control room (13 Dec 2026)
- NeetLive `live_day` flag. Counters are per-process per-minute buckets, added to MongoDB with `$inc` at most every 10 s per worker (lazily on a request, plus a 10 s loop where the app lifespan runs). There is no new infrastructure. The dashboard sums the buckets and polls every ≥ 10 s.
- Switches: one document, a 5 s cache per worker, and calm 429 words with Retry-After 300. 429 (not 503) is used so the existing start retry (503 only) shows the words at once, and the error counters do not count a pause.
- "Naye start roko" sits after every "return the open attempt" branch of start, so resumes, saves and submits never read it.
- Students learn the banner and switches from one public, non-personal `GET /api/live/status` (max-age 5). They poll every 15 s while visible, and only on NeetLive. All other student answers are unchanged with every switch Off (iso98 REQ-561).
- The extension moves that day's last start and close; it never shortens and is capped at 240 minutes per day. Open attempts that the close was cutting get the same minutes, capped at their own paper time.
- The integrity check is a day-scoped, read-only aggregation (answers vs frozen result rows, compared with `$setEquals`).
- Email alerts are pending (no Emergent-managed email here); alerts show in the app.

## Phase 99: Witcircle connection readiness (13 Dec 2026)
- Pseudonyms now use a random salt stored once in `tejas_feed_meta` (`pseudonym_salt`) instead of the feed key, so a key rotation never changes a student's pseudonym. There was no real consumer yet (the connection is parked), so changing it now costs nothing.
- Two accepted keys (`WITCIRCLE_FEED_KEY`, optional `WITCIRCLE_FEED_KEY_NEXT`). Retirement is stored as fingerprints in `tejas_site_flags`. The last accepted key cannot be retired. NeetLive signs outbound calls with the current key.
- The sandbox is a frozen JSON asset made by the real builder from a disposable TEST DB. The sandbox code path never reads the database.
- Rate limit: per key per minute, counted in Mongo across workers (TTL 1 h), 300 by default.
- The ledger `store()` uses ordered bulk writes (100k rows) and keeps the same seq order.
- Deleted students leave the feed. The additive `students` feed gives the pseudonym tombstone.
- Changed pings: one signed POST per minute at most, Off by default. A ping carries cursors only.

## Phase 100 (13 Dec 2026): scale-infrastructure switch-over paths
- No infra env = today, byte for byte. Each piece is opt-in by env name, read at worker start. Any runtime error → fallback (today's path) + Infra card "fallback" + a Live day alert.
- Redis stand-in: a real `redis-server` 7.0.15 installed in this pod (apt), started per test on a random port with a TEST password, killed by the test. Not a protocol fake.
- `REDIS_URL` is added to the Phase 93 shared-cache adapter (same commands, 150 ms, pause and doubling). Upstash REST wins if both are set.
- Queue: MongoDB stays the queue of record. `QUEUE_URL` only carries wake-ups (job ids) for grade / regrade / report; the grade sweeper waits on them instead of sleeping. A lost or doubled wake-up is harmless (atomic claim + sweep).
- Index review by MongoDB's own profiler over the whole hot path. No index added: 0 hot COLLSCAN. The 3 scanned owner config lists keep no index because an index changes the order of unsorted or tied rows (byte identity). Cap 50 docs a call, enforced by the suite.
- Pool: keep `TEJAS_DB_POOL_SIZE` 32. Recommend 16 for a big fleet (measured peak ≈ 18 at the admission limit).
- Read preference and sharding are plans only (ADR-10 / ADR-11). Nothing applied on one mongod.
- The Infra card probes on view (one Redis / queue PING, a CDN probe at most every 30 s, 1 s timeout), so a dead piece shows at once. Students never trigger a probe.
- Secret scan: preview owner password literals removed from 14 E1 / preview test files (now `os.environ['ADMIN_PASSWORD']` from backend/.env). `memory/test_credentials.md` stays the platform's required test credential store.

## Phase 101 (13 Dec 2026): measured load rehearsal + bottleneck fixes
- One load tool (`scripts/neetlive/load101.py`): spawn generator processes, real uvicorn workers, a disposable DB, a memory guard at 88 % of the pod's cgroup limit (a 5,000 try restarted the pod).
- The board is measured only when it is ready (after the window closes). During the live window it is sealed, which is what the earlier sealed-path numbers showed.
- Board fixes keep every answer the same:
  - `class_state(latest=, keep=)` reuses reads;
  - above + below come from one `$unionWith` aggregate (board_live on);
  - the counts snapshot is held 2 s per process, and this process forgets it on its own count change.
  - Places and ties are unchanged (iso96 / iso54).
- `auth.STUDENT_SESSION_SECONDS` 10 → 20. REQ-537 (rejected within 30 s on every worker) still holds.
- `read_wait` (NeetLive): GET reads wait ≤ 1 s for a read slot instead of an instant 503. JeeLive is unchanged (flag default False).
- Not done: caching per-student board reads (ledger, attempt, names), a 30 s attempt-status poll, and Redis-backed status. Recorded in the gap list.

### Phase 101 close-out (14 Dec 2026)
- **C1 read-lane contract changed on purpose (db_audit_iso194).** With NeetLive `read_wait` On, a GET read over the read lane's cap of 16 in flight now waits ≤ 1 s for a slot instead of an instant 503 (Phase 101 fix: capacity_busy 97 → 0 in the 900-read burst). The C1 gate now proves the new contract and still proves the limit: peak stays 16; 20 reads → 16 + 4 waited, 0 rejected; a burst whose holders outlast the 1 s budget → 16 ok + 4 calm 503 `capacity_busy` with `Retry-After: 2` after ≈ 1 s; the asset lane is unchanged (8 ok + 2 immediate 503, no wait). With `read_wait` Off (JeeLive and the flag default) the old 16 ok + 4 immediate 503 is still asserted, so JeeLive behaviour is proven unchanged. No app code changed.
- **Q-65 measured in two parts (paper_open_iso101).** (a) the paper open's own reads, with the sign-in / session layer (`tejas_sessions` + `tejas_phone_profiles`) excluded, against the Plan ≤ 1.1; (b) the total per open including that layer against the Must ≤ 3.01 and the before figure ≤ 2.06. The 1,000-student total (1.34 in the p101_final run) stays recorded as measured; it is the per-worker session cache being cold on a worker the student has not used yet. Sticky routing in production (CAPACITY_10M F7.2, INFRA_PLAN gap list) removes it. Auth / session behaviour and `STUDENT_SESSION_SECONDS` (20 s) are not changed.
- **integrity176 runner.** `tests/test_integrity176_isolated.py` is a `main` script (REGRESSION_SET says `main`), not a pytest file: `python -m pytest` collects 0 tests ("no tests ran"). The right command is `cd /app/backend && bash /root/p2/solo.sh python -u tests/test_integrity176_isolated.py`.
- **OpenAPI stays owner-only** (server.py `/api/openapi.json`, `Depends(auth.owner)`; security, unchanged). Testers read it with the owner session or the dumped copy `memory/neetlive/openapi_snapshot.json` (regenerated from the running app).

## Phase 103e (14 Dec 2026): launch safety before the first deploy (owner: "101 close + zaroori safety, phir deploy"; Phase 102 deferred)
**B · inherited suites (REQ-590 / 591).** No app bug was found in them. Every failure is a test that pre-dates a deliberate later change.
- `test_iter135_hardening_isolated`: 4 failing → **22 / 22** (NeetLive and JeeLive profile), test-only updates:
  1. *status header*: `solution_open` was added on purpose (attempt_status.py, the Solution sheet's light clock poll). The key set now includes it, and the leak check allows only `"solution_open":null`.
  2. *assets*: crops now render through `derivatives.render_crop` → `tejas_core._render_crop_png` (cached seam). The test faked only the old `crop_png`, so real rendering got fake bytes → 500. The fake now sits on the current seam too; every authorization / embargo / hash assertion is unchanged and passes.
  3. *drain quantum*: order-dependent. A `run_later` job left by an earlier test in the module landed on the patched `run_job` (17 vs 16). Only this test's `TEST_q_*` jobs are counted now. Alone it was always 16.
  4. *exam-navigation history*: (a) exams moved to `tejas_catalog_exams` (structure.seed), so the test DB had no `jee-main` → 404; the test seeds it now. (b) Since iteration 177 ("instant score") a live exam shows its **score** on submit; only answers, solutions and ranks wait for `competition_end` (attempts.results → status embargoed + summary). The old "summary is None" check is replaced by that contract. The DB-clock part (an app clock +1 h does not close the active attempt) still passes.
- `test_iter105_live_series_isolated`: 11 failing → **43 passed, 10 retired** (skip with the reason in the code), both profiles.
  - Two deliberate later changes broke them:
    - the JEE series moved to 9 Dec 2026 – 27 Jan 2027, 50 days (iteration 187, `series_const.JEE`);
    - the server's trusted time is the database clock (iteration 134/135: `$$NOW` / `hello.localTime`). The harness can move only the app clock, so time-travel to fixed dates no longer reaches start / deadline.
  - Retired, each with its guarding green suite:
    - `schedule_62_slots_before_dec1` → series_dates_iso187 (50 slots, 9 Dec–27 Jan, old range 422);
    - `assignment_role_matrix_and_validation` → master_jee_series_iso181 (outside the range 422, Give a day), series_dates_iso55 (stale save 409), series_dates_iso187, owner_doors_iso103 (403 / 401 on every owner door);
    - `studio_schedule_lists_only_valid_papers_and_no_keys` (cascade) → test_invalid_papers_blocked (13 cases, green) + master_jee_series_iso181;
    - `future_paper_hidden_from_public` (cascade) → series_dates_iso187 (student GET / start / my-sets before the day 404) + master_jee_series_iso181;
    - `midnight_still_closed_then_0001_live`, `last_start_2059_00_allowed_2059_01_denied`, `ended_window_then_midnight_archive_separate` → series_window_iso55 (DB clock around the real now: before open, inside, just before / after the last start, after the day → practice, the cron finish) + master_jee_series_iso181 (JEE times 12:01 AM / 8:59 PM / 11:59 PM);
    - `resume_after_cutoff_keeps_deadline` → series_window_iso55 + test_integrity176_isolated (resume returns the same attempt);
    - `embargo_until_2359_then_release` (also stale: All India series show results on submission, only the day's rank waits, `live_window.answers_sealed`) → test_iter135_hardening_isolated (solution embargo by the DB clock) + board_live_iso96;
    - `jan31_feb1_boundary` → series_dates_iso187 ("After 27 January", 50 days) + series_window_iso55.
  - Updated, not retired:
    - `standard_practice_unchanged`: the deadline is checked as real start + 180 min (the DB clock);
    - `concurrent_starts_single_live_attempt` makes its own paper when the retired assignment test did not run.
- `exam_pack_check` (JeeLive profile): 26 / 27 → **27 / 27**. Check 8 matched the substring `exam_pack`, so `syllabus.py` / `hc_syllabus.py` (which only name the data folder `exam_packs/`) were counted as engine users. It now matches the module by word.
  - Noted honestly: `syllabus.py` reads the pack's chapter families since NeetLive Phase 27, on purpose; JeeLive's pack has none, so it gets an empty syllabus (syllabus_iso27 green).
- Runner added: `tests/jee_pytest_run.py` runs a pytest suite under the JeeLive profile (as jee_site_run.py does for main scripts).

**C · owner doors.**
- The route scan (`tests/owner_doors_iso103.py`) found no leak: 355 / 355 reachable doors gave 403 / 401.
- 21 doors answer a generic shape reply (422 / held 503) before sign-in, the same for everyone, with no data. Recorded as S1, not changed (error-body byte identity). SECURITY_REVIEW_P103.md.

**N · deploy check.**
- Fixed one real blocker: writes from the deployed address (`https://<app>.emergent.host`) would have been 403 until the domain / FRONTEND_URL was set.
  - New NeetLive flag `same_origin_writes`: Origin == the request's own Host counts as same-origin.
  - Foreign and look-alike origins are still 403; flag Off (JeeLive) is unchanged.
  - Proof: same_origin_iso103 8/8.
- Kept by design, with reasons (SECURITY_REVIEW_P103 §6):
  - the run-once staff cohort-row removal;
  - the retention TTLs;
  - the inherited `.gitignore` of `.env` files;
  - the owner-path scans.

**E / G / L tools.**
- `scripts/neetlive/backup_drill103.py`: BSON export, restore, count + sha256 + index compare; target must be `tejas_isolated_*`.
- `scripts/neetlive/test_cleanup103.py`: dry run by default, refuses the preview DB name, stops on any non-TEST cascade row.
- `scripts/neetlive/drop_isolated_dbs.py`: only `tejas_isolated_*`; takes the suite lock; keeps DBs named in a running process or in a current operation.
- Proven together by `tests/launch_safety_iso103.py`.
- The TEST cleanup was NOT run on the preview DB (the tester depends on its fixtures).

**I · dependencies.** No upgrade: none is critical-and-proven-safe (DEPENDENCY_AUDIT_P103.md).
- **iter113 `test_ownership_embargo_incomplete` flake (seen once in the Phase 103e guard run).** Stale test, not a bug: it checked that `310`/`319` (hidden ranks) are absent from the whole 403 text, and the text includes a random `request_id` that sometimes contains those digits (~1.5 % per run). The test now removes `request_id` before checking. Embargo behaviour is the same; the suite passes 36/36 three times (pytest + jee_pytest_run).

## Phase 105 (14 Dec 2026): Wit Card, the second partner app on feed v1
Production (https://neetlive.ai, Phase 103e code = commit 21a668f) is the baseline. With every `WITCARD_*` unset, nothing it does may change.
- **Apps table in `feed_core.APPS`.** `witcircle` keeps its env names, its switch `witcircle_feed`, its retired doc `witcircle_feed_retired` and an empty prefix. `witcard` uses `WITCARD_FEED_KEY` / `_NEXT` / `WITCARD_SANDBOX_KEY`, the switch `witcard_feed` (Off by default), the retired doc `witcard_feed_retired` and the prefix `witcard:`. Witcircle's function signatures keep their defaults (`slots()`, `is_on()`, `retired()`, `refusals(day)`, `note(...)`, `sandbox_key()`), so every existing caller and test is unchanged.
- **Doc ids.** Witcircle's ids are exactly as before: `last_slot`, `refused:<day>`, rate ids `current:<minute>`, `next:<minute>` and `sandbox:<minute>`. Wit Card's are `witcard:last_slot`, `witcard:refused:<day>`, and rate ids `witcard:current:<minute>` etc. No Witcircle production document or counter changes shape.
- **Log lines.** Wit Card's go to their own collection, `tejas_feed_log_witcard`; each line carries `app: "witcard"`, with a 30-day TTL created only when a Wit Card key is set. Witcircle's lines stay unnamed in `tejas_feed_log` (same shape as before). This deviates from REQ-617's "each line carries its app name": a Witcircle line is identified by its collection. Adding a field to Witcircle lines would change the Witcircle owner card's `log` rows, which REQ-626 forbids. The Witcircle card therefore counts only Witcircle traffic, with no query change.
- **Refusals.** A refusal that can be tied to Wit Card is counted on Wit Card's day doc: a request signed right by Wit Card's key while Wit Card is Off, or Wit Card's 429. A refusal that cannot be tied to an app (unsigned, stale timestamp, bad nonce, bad signature, replay) stays on Witcircle's count, as before Phase 105. With Wit Card unset, every refusal is exactly today's.
- **Gate.** When a request's signature is wrong for the open apps but right for a closed app's key, the answer is 503 `{off: true}` (REQ-614), not 401. While only Wit Card is On, an unsigned request is 401 (today it is 503). That can only happen once a Wit Card key is set and its switch is On.
- **Equal keys (REQ-627).** A Wit Card key (feed, next or sandbox) equal to any Witcircle key is dropped from Wit Card's slots. The card shows "Wit Card ki key Witcircle se alag honi chahiye", and the equal key keeps working as Witcircle's own key.
- **Retired keys** are kept per app (separate fingerprint lists). The fingerprint function is shared, so the owner sees the same short name for the same key everywhere.
- **Picture door (REQ-619).** It opens when any app is open (key accepted + switch On). Witcircle is checked first, exactly as before. Wit Card is checked only when a `WITCARD_*` key is set, so with Wit Card unset there are no extra reads.
- **Rate limit.** `WITCARD_FEED_RATE` is optional and defaults to Witcircle's `WITCIRCLE_FEED_RATE` (300 / minute / key). Counters are separate per app and key.
- **Sandbox.** It is the same frozen `assets/witcircle/sandbox_v1.json`. A Wit Card sandbox request returns the same bytes as a Witcircle sandbox request.
- **Relays and pings** are untouched and stay Witcircle-only (REQ-624). The Wit Card card says "Sirf pull".
- **Owner routes.** These are new and additive: `GET/PUT /api/admin/witcard-feed` and `PUT /api/admin/witcard-feed/keys`, with route contracts `owner_only_witcard_*`. Students get 403 and signed-out users 401. No route was removed or changed.
- **Frontend.** `AdminWitcard.js` (new testids `witcard-*`) renders after the unchanged Witcircle `<section>` on Super Admin › Witcircle feed. It exists only where the Witcircle page exists (NeetLive profile), so JeeLive is unchanged.
- **Byte-diff tool.** `tests/witcircle_bytediff105.py` seeds one disposable DB, clones it twice, and probes the before tree (`/root/p2/wt105A`, files from 21a668f) and this tree with the same 80-step Witcircle sequence. Volatile values (times, request ids, ms, lag, retry_after) are normalised; everything else must be equal. It was run twice on this tree first to prove the tool is deterministic (0 differences).

## Phase 102 (14 Dec 2026): content readiness and the owner's handbook (production live since 14 Dec, no real content yet)
- **One rule set.** `tejas/content_check.py` reads the grading constants (`structure.EXAM_RULES['NEET UG']` = 180 / +4 / −1, site `paper` 180, `per_subject` 45, `score_max` 720). It applies marking per question the way `scoring.score` does (`q.scoring or rules`). It adds only what `question_issues` / `publish_validated` lacked: 180 count, 45 × 4 subjects, exactly A–D, duplicates, per-question marking plus total 720, and a picture proof for non-book papers. Existing rules still run first and their English messages are unchanged.
- **Publish gate.** It runs only when the site flag `content_check` is on (NeetLive true, default false = JeeLive) and the paper is `exam == 'NEET UG'`. Excluded: QA-only, chapter tests (`test_kind == 'chapter'`, chapter books, chapter sections) and High Chance's own uploads.
- **Gate placement.**
  - `content.publish_validated` covers studio, written and every set publish.
  - `book_publish.publish_ready` runs it before the set is saved. A failing upload is held by the worker's existing `hold()` with the Hinglish reason, and no set row is created.
  - Off → Live of an already-published paper is not re-gated. It passed at its first publish, and the existing TEST fixtures stay exactly as they are. Nothing on the preview was unpublished.
- **Pictures at the gate.** A book's paper was just proven by its own `proven()` step, so the gate does not prove it again. Other papers with file refs are proven at the gate (`picture_proof.prove`).
- **Bulk publish** re-checks, then hands only passing items to Master's own `change_status(to='live')`, so its clash, day and picture rules still apply. Blocked papers stay as they were (Off), each with its reason.
- **Chapter pool minimum:** a subject needs the Student Choice limit in use (`max_per_subject`, else `split_of(max_questions)`, which is 45 for NEET). A chapter needs ⌈need ÷ syllabus chapters of that subject⌉ (Physics 2, Chemistry 3, Botany 3, Zoology 3). This is derived from the limits, not a new owner setting.
- **Search.** Phones are masked (`•••••• 1234`). A phone match needs ≥ 4 digits and matches the end of the number only. The student result opens the existing Students directory with `?q=<last 4>` (that screen already showed phones to the owner before this phase). Hindi / Hinglish names match case-insensitively.
- **Handbook.** The source is `memory/neetlive/handbook/*.md`. The route serves a byte-identical copy in `backend/assets/handbook/` (the deploy may not ship `memory/`); `content_check_iso102` proves the two are identical.
- **Frontend.** Content check, Chapter pool, Handbook, "Ab kya karna hai" and search appear only when `exam-site.json` `content_check` is true (NeetLive). JeeLive's nav and home are unchanged. All testids are new (`content-check-*`, `chapter-pool-*`, `handbook-*`, `next-step(s)-*`, `owner-search-*`).
- **AdminStudents** now reads an optional `?q=` from the URL as its first query. With no `?q`, the initial state is '' (as before).
- **Bridge tool.** `BRIDGE_EMPTY=1` (`tests/neet_bridge22.py`) gives a production-like DB with no content, used for the empty-state walk.
- **Stale tests (Phase 102).** Three tests used tiny TEST NEET papers that the new rule now correctly holds:
  - `pyq_live_iso37` › J (3-question written mock) and › L (2027 paper).
  - `g4_proof_iso42`, which reuses it.
  - e1 `test_tscheck_g4_key_correction` (4-question written mock).

  pyq_live keeps proving the written Draft → Live machine path. Only those two Live steps run with `content_check` off, restored right after; the content rule is guarded by content_check_iso102 and dry_run102. The e1 test now writes a full 180-question TEST paper; Q1–Q4 are the same keys, so its scores (7 → 12) are unchanged. No application behaviour was changed to make a test pass.
- **Z1 Off → Live safety (CTO decision, Phase 102 close-out).**
  - **Digest stored:** a NEET UG paper that passes the content check gets an additive field, `content_check_digest`. This is a sha256 of the marking rules (correct / wrong / skipped) and, per question, number, subject, section, type, text, options, option labels, answer, disposition, scoring and picture refs. Nothing volatile goes in.
  - **When:** at the single-publish gate (`publish_validated`; `publish_ready` saves it with the new set) and for every passing set in bulk publish.
  - **Off → Live / paused → Live** (`master.set_status` → `content_check.relive`), on NeetLive, for NEET UG papers:
    - no digest (legacy, e.g. preview TEST fixtures) → as before;
    - same digest → allowed with no re-check;
    - changed → checked again. A failure is refused with the same Hinglish held line ("Paper Live nahi hua, pehle yeh theek karo: …") and the paper stays Off and unchanged; a pass stores the new digest.
  - **Pictures** stay with the Off → Live picture hold (unchanged). JeeLive (flag off) is unchanged.
  - **Proof:** content_check_iso102 Z1 cases 1–3 + legacy + JeeLive (25/25).

## Phase 103b (14 Dec 2026): final quality sweep
- **Accessibility is measured as production renders it.** axe runs after finite animations are finished and with the preview-only visual-edit wrappers (`span[data-ve-dynamic]`, `display: contents`) unwrapped, and the dev `/ws` socket blocked; hits caused only by those are not product defects.
- **Minimal a11y fixes only:** focusable sideways-scroll tables (`tabIndex=0`), spoken names that contain the visible words (`Q 1 Chhoda`, report button named by its own text), `aria-controls` dropped on Radix tab triggers (panels are not mounted), current subject tab count in `var(--text)`. No redesign, no copy meaning changed, testids unchanged.
- **Any 404 error box offers "Home par jao"** (testid `error-home`) next to "Try again"; the player's load error always does. Retrying a removed paper never helps, so a way back is required.
- **Weight rule read as the P92 budget** (`WEIGHT_BUDGET.json`, `p92_budget.py`): PASS. The raw +1.3–3.0 kB vs final3 since Phase 92 is recorded, not hidden.
- **Stale JeeLive pytest suites** (test_iter116/121/122/123: removed `jee_transfer.storage_request` attribute) fail identically on the 103e tree and this tree; they are reported as stale, not as regressions, and left unchanged.
- **Z1 · 404 words (close-out):** the app's 404 takes its words from a LOCAL `not_found` block in `exam-site.json`. NeetLive: "Yeh page nahi mila", "Shayad link purana hai ya galti se type hua. Exams dekho ya Home par jao.", buttons "Exams dekho" / "Home par jao". Without the block (JeeLive) the old English defaults in App.js apply exactly ("Page not found", "This page isn’t here", "Explore exams", "Home"). The testids `not-found-page / -exams / -home / -free-mocks` are unchanged. words_iso31 gained 2 additive checks (NeetLive Hinglish words; JeeLive defaults + testids), 24 → 26, because the 404 was the last English student screen. The prerendered static `build/404.html` (REQ-467, p89_site_check) is left as it is: the host does not serve it today, and changing it is not part of Z1.
- **Z2 · stale JeeLive pytest suites (close-out):**
  - `test_iter122_jee_transfer_isolated` and `test_iter123_jee_lock_guard_isolated` are **updated to the current contract** and are green under the JeeLive profile (39 / 39, 43 / 43). Two changes:
    - The importer now reads bytes through `tejas_storage.get_object(ref)` (it was `storage_request('GET', …).content`), so the mock patches `J.get_object`.
    - The module fixture seeds `structure.seed()`, because the exams are seeded at app start and the catalogue test reads them.
  - `test_iter121_jee_transfer_isolated` is **retired** (module-level skip with the reason). iter122 / iter123 supersede it with the same tests on the bounded PDF-verifier slot contract, and its 4 failures were exactly that contract (429 "previous PDF check is still finishing").
  - `test_iter116_jee_attempt_flow_isolated` is **retired**. Its bridge copies JeeLive's 78 real published JEE chapter sets and reads real customer PDFs, which this project does not have, and real-data reads break the TEST-only rule. Under the JeeLive profile its behaviour stays guarded by `attempt_iso264` 45 / 45, `chapter_time_iso28` 15 / 15, `answer_batch_iso94` 30 / 30 and `book_publishing_ext170` 64 / 64. It is also guarded by e1_tests.

## Phase 106 (17 Dec 2026): owner sign-in follows ADMIN_EMAIL / ADMIN_PASSWORD (NeetLive `owner_sync`)
- **At every start**, `seed_owner()` creates the owner exactly as before. On NeetLive it then runs `sync_owner`:
  - **Password:** the stored hash is checked first. It is replaced only when it does not match ADMIN_PASSWORD, with the same conditional write as `tools/set_owner_password.py` plus a `credential_generation` +1, and that owner's sessions are deleted.
  - **Other owners:** every other `role: owner` staff-password account gets `password_login_off: 'not_admin_email'` (+ `password_login_off_at`, generation +1, its sessions deleted). The account and everything it created stay.
  - **Back on:** an account that becomes ADMIN_EMAIL again has the field removed and gets the env password.
  - **Never touched:** other roles and students. Nothing is deleted except the affected owners' sessions.
- **Many workers starting at once:** every write is conditional on the read value (hash, field absent), so it happens once and the generation rises by exactly 1 (owner_sync_iso106, 4 workers).
- **A turned-off account gets the identical wrong-login answer:** the password is still verified (same timing), the failure is counted and audited as usual, and it is the same body as an unknown email. Its surviving tokens are refused on access and refresh.
- **Session end ≤ 20 s on every worker (REQ-674):** staff sessions are never cached (only student sessions are, for 20 s), so with the session row deleted and the generation bumped, the next request on any worker is refused at once.
- **If ADMIN_EMAIL belongs to a non-owner** (REQ-672), the whole sync is skipped, with one plain warning: nothing changes and no owner is turned off. Turning the other owners off in that case would leave no owner able to sign in, so this reading was chosen on purpose.
- **Logs** carry counts only: no email, password or hash (REQ-673).
- **JeeLive** has no `owner_sync` flag, so seeding stays exactly as before (REQ-675, JRN-586).
- **Preview:** the only owner is preview-owner@neetlive.ai and its hash already matches the test-slot password, so the sync is a no-op. No suite needed a change: every isolated harness runs with lifespan off, so `seed_owner` never runs inside the suites.

## Phase 107 P0 (18 Dec 2026): site-flag audit — the loader drops keys it doesn't know
- **Defect:** `exam_site.load()` copies only the site.json keys that exist in the `JEELIVE` defaults. A flag added to site.json without a default is silently None in the real server.
- **Audit:** every one of the 38 keys in the production code's site.json (HEAD, the code deployed on 18 Dec) was booted in a REAL server (uvicorn + server:app + lifespan) on a disposable DB. **Only `owner_sync` (Phase 106) was dropped.**
  - All Phase 83–105 flags were effective, including `content_check`, `read_wait`, `live_day`, `board_live`, `grade_sweep`, `same_origin_writes`, `split_pack` and `batch_save`.
  - The Witcircle / Wit Card feed switches are DB switches, not site.json, so the loader doesn't affect them.
  - The frontend reads exam-site.json directly, with no list of allowed keys.
- **Effect on production (code as of 18 Dec):**
  - **Phase 106 owner sync never ran.** The real-server test on the production code shows that after a restart with a new ADMIN_PASSWORD, the OLD password still works (200) and the new one is refused (401).
  - A new ADMIN_EMAIL would only add a second owner while the old one keeps working.
  - **Phase 102 is not affected:** on the production code, bulk-publish refuses a broken NEET paper and Off → Live refuses an edited-broken one.
- **Fix (preview, reaches production at the next redeploy):** `'owner_sync': False` and `'app_keys': False` were added to `JEELIVE` (so NeetLive's site.json switches them on and JeeLive stays off).
- **Guard:** `tests/site_flags_real_iso107.py` (in REGRESSION_SET) boots the real app under both profiles and asserts that every site.json key is effective, plus owner_sync and content_check end to end over HTTP. On the fixed tree it passes 17 / 17; on the production tree it fails exactly on owner_sync (3 checks).
- **Why the tests missed it:** owner_sync_iso106 set the flag by hand. It now also asserts that the flag comes from the file.

## Phase 107 (18 Dec 2026): the Witcircle app-server API mirror
- **Parity is proven, not assumed.** `app_api_parity_iso107` sends every brief path as the app's server sends it (relay key, `X-JeeLive-Student-IP`, `X-JL-Surface`, cookies, no Origin) under both profiles and compares envelope / field names / types / status, with values excluded (null matches any type, id-keyed maps compare their values).
  - Result: same on all 42 paths. NeetLive adds only `class_level` in `/auth/me`.
- **Paths not invented:** `/api/meta` and `/api/catalogue` are 404 on jeelive.ai too. They are mapped to `/api/health` + `meta.api_version` and to `/api/catalog/exams`, and sent to the app team as questions. `/profile` maps to `/auth/me` + `/profile/rank-details`.
- **X-JL-Surface (NeetLive `app_keys`):**
  - android / ios / web is stored as `surface` on the phone profile and as `surface_start` / `surface_submit` on the attempt, only where the field is still missing and only on the student's own attempt.
  - Anything else is ignored. It never refuses, and no response body changes. JeeLive records nothing.
- **App connection keys (NeetLive `app_keys`):**
  - `secrets.token_urlsafe(32)` (43 characters) is shown once; only its SHA-256 is stored, with a separate fingerprint. The check is a constant-time compare, and the env APP_SERVER_KEY door is unchanged.
  - At most 2 keys are active; a third is refused. Retiring the last active stored key is refused, even when the env key is set, so the screen never ends up with no stored key.
  - Workers refresh the key list every 10 s (lifespan loop). Create / retire refresh at once on the worker that served them.
  - Audit lines carry the fingerprint only. JeeLive has no routes (404) and accepts no stored key.
- **class_level:** JeeLive has no student class field, so NeetLive adds `class_level` (11 / 12 / "dropper" / null) to `/auth/me` and the session user, with `PUT /api/profile/class-level`. The name is a question to the app team.
- **Staging accounts:** two new TEST students (new, partway) made through the preview API and marked Test account, plus the existing "TEST G5 Student Done" (finished). `seed_staging107.py` re-opens the partway attempt when its time has run out.

## Phase 108: Witcircle data handover (shared chapter words + the real Rank API)
- **Chapter names:** the official NMC names stay canonical. `app_chapter` and `app_chapters` are added beside them, NeetLive only (flag `app_chapters`).
  - The fields come from `chapter_crosswalk_v1.json`: 53 exact, 22 renamed, 6 split with topic-level mapping, 1 unmapped (Experimental Skills: no fields, nothing invented).
  - They are added by one ASGI layer (`tejas/app_chapter.py`) on the named student answers, and inside the feed v1 page builder.
  - Only JSON 200s are touched, and the bytes are unchanged when nothing matches. Proven: the flag-On answer minus the two fields equals the flag-Off answer.
- **Rank API:** `tejas/rank_neet.py` (flag `rank_neet`) is entered from app_connect's existing `/api/rank/{path}` doors, so no new route was needed and OpenAPI is unchanged (554 paths).
  - The headers, the ≤5-minute in-memory GET cache, no-store POSTs, the 423 pass-through and the single retry follow the CTO brief.
  - The owner's Rank switch (Phase 84) gates the adapter too.
  - **A 401 / 403 from the app server becomes a calm 503.** The website's 401 handler would otherwise sign the student out.
- **The wire cache header stays `private, no-store`:** every `/api` answer gets it from Protections. The ≤5-minute cache is NeetLive's server memory, not the browser.
- **No new status field:** `/api/witcircle/status` stays exactly `{rank, rapid_fire}`, because two older suites assert it exactly.
  - The website asks `/api/rank/x/neet/meta` only while `rank` is On, and the new card shows only when the app server answers.
  - So the page looks the same while the address is unset.
- **Phase 107 defect fixed:** `PUT /api/profile/class-level` wrote to `tejas_users`, but phone students live in `tejas_phone_profiles`. `/auth/me` therefore never read the class back.
  - It now writes the profile and clears the 20-second student cache.
  - Phase 107's parity proof only checked that the field was present (null), so this was missed.
- **Package:** only the chapter list was used. No card or picture from the package is served (PACKAGE_20261218.md).
- **Old suites updated for the declared fields:**
  - student_pack ALLOWED gains the two fields: the pack must equal the start it stands for, so it carries them too.
  - witcircle_feed_iso83 Q-3 and witcircle_bytediff105 set them aside before comparing. The byte-diff counts them (324) and still requires 0 other differences.
- **Speed:** the layer re-encodes only answers that name an official chapter. That costs ≈3 ms on a 200-question, 339 KB start (measured); every other answer is passed through untouched.
- **Z1, the /rank 503s while unset (all pre-existing):**
  - The only failing requests on /rank are `GET /api/witcircle/rank/meta 503`, the Phase 84 relay. The calls are in `features/NeetRank.js` at HEAD 344ab1f, before Phase 108.
  - You see two per page load because `api()` retries a 503 once. A third appears when the dev build mounts the page twice.
  - Phase 108 sends no request while unset or Off: measured at 390 and 1440, there were 0 calls to `/api/rank/x/neet/*` and 0 JS errors.
  - They were left as they are (REQ-702 is about the new requests only).
- **Z2:** "Experimental Skills" carries an explicit `reason` in `chapter_crosswalk_v1.json` ("No app chapter; question for the app team (APP_TEAM_HANDOVER_P108 Q2)").
- **Package kept out of git (PENDING_OWNER 23, root decision):** `.gitignore` now has `memory/neetlive/incoming/`. The package has answer keys. The files stay on disk (92 files incl. the ZIP); none were ever tracked.

## Phase 109: the app team's answers applied
- **Rank needs no key (REQ-709):** `rank_neet` already sent `X-JL-Relay` only when `APP_SERVER_KEY` is set. Now proven: a stand-in sees no header, and the real testing server answers 7 / 7 with no key.
- **College tools (REQ-710):** any 4xx from the app server on `/api/rank/x/neet/*` (incl. 401 / 403) becomes our own 423 "Jaldi aa raha hai.", so the app server's text never reaches students.
  - The tables keep their Phase 108 rules: a 423 is passed through as served; a 401 / 403 → calm 503.
  - Proven on real bytes: the live host's meta 422 → 423 (RANK_REAL_P109.json).
- **Memory cache key = (address, path, X-WC-Type):** a class 11 table is never served to class 12, and changing the address never serves the old host's table. (Phase 108 keyed by path only.)
- **The Rank UI follows the real shapes:**
  - NTA tables (`/api/rank/neet`, collapsible, with sources);
  - marks→AIR (`/api/rank/neet/estimate` `{mode: 'marks', value}`, per year: AIR range, percentile, qualify cut off, or the app's own "why");
  - colleges through JeeLive's own X tools for exam `neet`. `XPanel` gained an optional `items` prop; JeeLive passes none, so it is unchanged.
  - The meta answer is about 250 KB and is held ≤ 5 min in our memory (the cache question stays open with the app team).
- **Experimental Skills (REQ-711, app team table, pkg_v2 APP_TEAM_REPLY_P108.md §3):** 11 rules in the crosswalk (version 1.1).
  - First match wins: the experiment is checked before the instrument it uses (a Young's modulus question that mentions a screw gauge is Elasticity). Measuring instruments comes last and also matches by its topic alone. A Chemistry question tagged Experimental Skills → Practical Chemistry.
  - Unmatched → `app_chapter: null`, `app_chapters: []`. These are now explicit fields, where Phase 108 left none.
  - The keys were re-checked against v2 `chapters.json`: the same 84.
- **Owner downloads (REQ-712):** `GET /api/admin/app-files` and `/api/admin/app-files/{name}`. They are owner-only (gated by `app_keys`, so JeeLive gets 404) and allow-listed to 4 names.
  - Files: `backend/assets/app_team/` (contract + merged handover, written by `app_contract107.py`) and `backend/assets/exams/` (the 2 JSONs).
  - No new site flag.
- **Merged handover:** `memory/neetlive/APP_TEAM_HANDOVER.md` replaces the P107 and P108 messages.
  - 5 answered ✓, 6 open questions. The 6th is the NEET Rapid Fire arena URL, the Play Store link and whether the one sign-in works the same.
  - **Owner: "Quiz hi Rapid Fire hai."** No on-site Quiz (Phase 110 parked). The existing Quiz / Rapid Fire button opens the app's NEET Rapid Fire through `REACT_APP_RAPID_FIRE_ARENA_URL` / `REACT_APP_PLAY_STORE_URL`, exactly as on JeeLive. Both are empty today, so the button stays hidden. No code changed for this.
  - The v2 card package is received and kept private; the website doesn't show the cards. The word "Witcards" is not used.
- **Real-server proof without touching .env:** `tests/rank_real_iso109.py` sets `WITCIRCLE_APP_API` inside its own process only.
  - 9 app-server calls, paced ≥ 1.1 s apart.
  - It is not in REGRESSION_SET because it calls outside servers. Re-run it by hand when needed.
- **The package v2 replaces v1** (PACKAGE_20261218.md). No card or quiz feature in Phase 109.
- **19 Dec, Rank On with the live host:**
  - The owner's Rank switch accepts On when `rank_neet` is on and `WITCIRCLE_APP_API` is set. Rapid Fire still needs the Phase 84 server + key.
  - `NeetRank.js` asks the Phase 84 `/witcircle/rank/meta` only when the real relay is not serving (`RealNeetRank onServing`). Phase 84 suites stay green.
  - While the real relay serves, the Phase 84 Predictor / Dream / Mission block on /rank is not shown. Those relays have no server on NeetLive, and Mission has its own page.

## Phase 111: launch switches On, no automatic AI
- **One-time, marker-based apply at startup** (`launch_switches_v1`, NeetLive flag `launch_switches`): production's DB is out of reach, so this is the only way to have the switches On there without clicks.
  - The marker is claimed by an insert, so only one worker applies. One audit row per change.
  - With the marker present it never changes anything again, so the owner's later Off stands.
  - The preview got it at its restart on 19 Dec. A first try wrote the Choice settings under the exam key instead of the slug; I removed that stray doc and the marker, and a restart applied it correctly.
- **Student Choice On (owner's Phase 111 change):** opened by pick + random.
  - Pool under 3 questions → "Sawaal jaldi aa rahe hain" with a Mock Tests link (NeetLive profile only; JeeLive unchanged).
  - The backend already refuses an empty paper (422).
  - NEET's Chapter-wise section is hidden by default. Until the owner shows it and publishes chapter tests, the pool stays empty and the calm state shows.
- **Stays Off:**
  - Yaad and Matched AI reading: each wakes AI by itself in the 15-minute upkeep;
  - card AI for students (paid per student press);
  - live-day pauses (On = pausing); the NEET series hub (placeholder dates); auto re-read; the Play Store badge; infra; TEST-scope pages.
- **No new AI gate was needed:** every self-starting AI path is already behind a default-Off owner switch, and those stay Off. Every other AI call is an owner button or upload, capped (astra 300 calls a day; HC 600 pages a day).
- **The preview suites now read the launch state** (`e1_tests/launch_state.py`: the marker and the flags, read-only) instead of assuming every switch Off.
  - The p84 preview test no longer switches the preview's Rapid Fire relay Off: it can't be put back without its server. I restored it once, directly, after a run did.
- **Witcircle pings On:** it needs both a server and a key, so it is idle today.

## Phase 112: Quiz button opens the app's NEET Rapid Fire (JeeLive model)
- **`lib/rapidFire.js`** (NeetLive profile only, `PROFILE.key !== 'JEE Main'`):
  - `arenaHref()` sets `class` = 11 / 12 / dropper from the signed-in student's `class_level` (else 12) and keeps every other query part;
  - `IN_BROWSER` is also true on Android while `REACT_APP_PLAY_STORE_URL` is empty and an arena is set.
- `lib/auth.js` passes `class_level` in (`setRapidClass`) on every user change and on the early session. JeeLive ignores it.
- **No App Store button anywhere.** A jest scan of every student component is 0.
- **Walk proof without .env edits:** a TEST-only build (`BUILD_PATH=/tmp/p112_build`, the arena env inline, pointing at the TESTING host) was served on the preview origin through Playwright routing, with `/api` passing through.
  - Class null / 11 / dropper → `class=12` / `11` / `dropper`.
  - Android UA at 390 → "play in your browser" with the arena link.
- `seo/origin.test.js` was already failing before Phase 112 (SITE_ORIGIN = neetlive.ai from site_url). It is not touched here.

## Phase 113: NEET Rapid Fire sign-in (the student plays under their own name)
- **NeetLive-only doors:** `rapid_fire_link.py` follows the app team's NEET contract when the profile is witcircle (`_neet()`, checked per request). JeeLive keeps every old path: the 503 door gate, the env return list, the `{JEELIVE_APP_API}/rf/website-signout` push with APP_SERVER_KEY, and `mobile` in the exchange. `rapid_fire_link_api` 50 / 50 and `rapid_fire_link_adv` 42 / 42 pass under the JeeLive profile.
- **Addresses are site config, not secrets:**
  - `assets/exams/site.json` has `rapid_fire_return` (…/api/arena/neetlive-signin) and `rapid_fire_signout` (…/api/rf/neetlive-signout). The MACHINE default is None, so JeeLive has none.
  - A non-empty `RAPID_FIRE_RETURN_URLS` overrides the return address (REQ-755).
  - `RAPID_FIRE_SIGNOUT_URL` (empty by default) overrides the push address. It exists only so the isolated suite can point the push at a local stand-in.
- **The Rapid Fire key is its own:**
  - Collection `tejas_rf_keys`. It is made only in Super Admin (`/api/admin/rapid-fire-keys`, owner-only, NeetLive-only, 404 on JeeLive).
  - Each key is 43 characters (token_urlsafe(32)), shown once, at most 2 active; the last active key can't be retired.
  - Stored as SHA-256 (to match) plus AES-GCM ciphertext (to send on the push). The encryption key is derived with HKDF from JWT_SECRET (info `rapid-fire-key-at-rest-v1`), so no new owner secret is needed. If JWT_SECRET is ever rotated, the stored keys can't be decrypted: the push stops (check still says false) until the owner makes a new key.
  - Only `X-JL-Relay` with an active Rapid Fire key opens exchange / check. APP_SERVER_KEY and the Phase 107 app keys never do, and a Rapid Fire key never opens `phone.app_server()`.
  - The key is checked in the door gate, before the handler runs. A wrong-shaped body is still answered 422 by the request-contract layer before the gate. That answer has no data.
- **No key yet:** connect answers `guest=1` (no code minted); exchange / check answer 503 "Rapid Fire is not available right now." in the envelope.
- **Push:** the body is `{links_sha256, reason: "signed_out"}` for every ending (sign-out, PIN change, Forgot PIN, owner reset, block, delete). Waits are 0 / 2 / 10 s; on 401 / 403 it tries the older active key (rotation). It never raises into the student's action.
- **Card meter:** `tejas_site_flags` row `rapid_fire_meter` keeps the last exchange / check / push time and result (time + words only, never a key or a link).
- **Exchange name** is the first word of display_name (else name, else "Learner"). The id is the phone profile id, the same as `/api/auth/me` and the app account API.

## Phase 114: files on Supabase first, Emergent as the safety net (NeetLive only)
- **Key:** `tejas_storage._sb_key()` reads SUPABASE_SERVICE_ROLE_KEY, else SUPABASE_SECRET_KEY, on NeetLive. JeeLive reads SUPABASE_SECRET_KEY as before.
- **Bucket:** SUPABASE_BUCKET only, never hardcoded. NeetLive dropped the derived `jeelive-<host>` default (REQ-787): an unset or empty bucket means Emergent. A missing bucket is made private on first use (`_bucket()`, unchanged).
- **Fallback (`_put_neet`):** any Supabase save failure (down, 5xx, hang past the 20 s read timeout, 401/403, a refused file) saves that file to Emergent under STORAGE_ROOT at once.
  - "Away" or "blocked" failures also rest Supabase (15 s, 30 s … 5 min), so the next files go straight to Emergent. The next save after the rest tries Supabase again.
  - Each such save is counted as a fallback.
  - This replaces the "wait for Supabase" rule on NeetLive only; StorageWaiting is no longer raised by NeetLive writes. Reads still go by the reference.
- **Never refuse to start:** `required_config.bucket_problem()` returns None on NeetLive. `tejas_storage.setup_problem()` names the missing setting ("Supabase adhoora: …") or warns about a JeeLive bucket name (no write to it); the Storage card shows it.
- **Card:** the summary gains NeetLive-only fields: `counts` {supabase, emergent, fallback} (shared record, `$inc` from each server's PENDING counter on flush), `bucket` and `setup`, and mode `fallback` when Supabase is away (yellow; red when blocked, e.g. 401). The pill says "Storage: Supabase" while Supabase is in use. The "naya kaam ruka hai" alert is off on NeetLive.
- **Delete:** unchanged. `delete_folder` empties the upload's Supabase folder; Emergent files are recorded, because Emergent has no delete API.
- **JeeLive:** unchanged. 13 older storage suites pass under the JeeLive profile (`tests/jee_profile_run114.py`).
