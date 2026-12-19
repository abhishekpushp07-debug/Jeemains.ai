# NeetLive.ai handover (Phase 104 Q–T · REQ-660 · JRN-576), 14 Dec 2026

**The project is closed.** Production is live at https://neetlive.ai on the Phase 103e code. Phases 105, 102 and 103b are closed on the preview and reach production with **one owner redeploy** (DEPLOY_GUIDE_OWNER.md › Redeploy addendum). Cross-check: `python scripts/neetlive/handover_check104.py` (0 missing).

## 1. What exists and where
| Thing | Where |
|---|---|
| Backend (FastAPI, one codebase for JeeLive + NeetLive, profile-gated) | `backend/server.py`, `backend/tejas/*` (engine), `backend/assets/exams/site.json` (NeetLive site flags) |
| Frontend (React) | `frontend/src` (student: `features/`, owner: `features/admin/`, `components/admin/`), `frontend/src/exam-site.json` (NeetLive LOCAL words and flags) |
| Product requirements + journeys per phase | `memory/product/phase*/requirement.md`, `journeys.md`; plan: `memory/product/plan/FINAL_12_PHASES.md` |
| Gates (proof of every phase) | `memory/neetlive/G1_GATE.md` … `G12_GATE.md` |
| Decisions | `memory/neetlive/DECISIONS.md` |
| Changelog | `memory/CHANGELOG.md`; plain-words summary of 91–105: `memory/neetlive/FINAL_CHANGELOG_91_105.md` |
| Owner handbook (Hinglish) | `memory/neetlive/handbook/01_upload.md` … `07_daily_check.md`, also in Super Admin › Handbook |
| Owner deploy guide + redeploy addendum + production checklist | `memory/neetlive/DEPLOY_GUIDE_OWNER.md` |
| Launch checklist | `memory/neetlive/LAUNCH_CHECKLIST.md` |
| Owner's open list | `memory/neetlive/PENDING_OWNER.md` (top section) |
| Capacity | `memory/neetlive/CAPACITY_STATEMENT.md` (owner), `CAPACITY_10M.md` (model), `INFRA_PLAN.md` |
| Partner hand-overs | `memory/neetlive/WITCIRCLE_*`, `memory/neetlive/WITCARD_HANDOVER.md`, app-server API: `NEETLIVE_APP_API_V1.md`, `APP_GO_LIVE_P107.md`, `APP_TEAM_HANDOVER_P107.md`, `APP_API_PARITY_P107.md` |
| Quality record | `memory/neetlive/QUALITY_P103B.md`, `PARITY_TABLE_P103.md`, `WALK_P103B*.json` |
| Test credentials | `memory/test_credentials.md` |

## 2. How to run every check
Rules: TEST data only. Every tool uses its own disposable `tejas_isolated_*` DB and drops it. Production gets **only** `prod_check104.py`, which sends GET requests only.
| Check | Command (from `/app/backend` unless noted) |
|---|---|
| Production, read-only | `python ../scripts/neetlive/prod_check104.py` (self-test on the preview: `--base <preview url>`) |
| Final smoke on the preview (JRN-578) | start `tests/neet_bridge22.py` (`BRIDGE_OUT=/tmp/w103 BRIDGE_PORT=8795`), then `python ../scripts/neetlive/smoke104.py` |
| Every guard suite (REGRESSION_SET, §6) | `bash /root/p2/solo.sh bash /app/scripts/neetlive/p62_guards.sh` |
| e1_tests | `python -m pytest e1_tests -q -p no:cacheprovider` |
| Full screen walk / a11y / words / brand / states | bridge as above, then `python ../scripts/neetlive/walk103b.py` (env WALK_THEMES, WALK_WIDTHS, WALK_STUDENT, WALK_OWNER, WALK_STATES_ONLY) |
| Witcircle byte-diff | `bash /root/p2/bd105.sh A B && python tests/witcircle_bytediff105.py diff /root/p2/bd105_A.json /root/p2/bd105_B.json` |
| Speed A/B vs the start-of-G11 baseline | `bash /root/p2/ab93.sh` per group, then `python ../scripts/neetlive/ab_summary.py /root/p2/<groups>` |
| Weight | `python ../scripts/neetlive/p92_weight.py --build --tag <tag> && python ../scripts/neetlive/p92_budget.py <tag>` |
| Student journey (prod builds) | `python ../scripts/neetlive/p92_journey.py` |
| JeeLive same | `bash ../scripts/neetlive/jee_same103b.sh` |
| Hinglish words | `python ../scripts/neetlive/hinglish_diff_p31.py` (expect DIFF 0) |
| Drop leftover disposable DBs | `set -a && . ./.env && set +a && python ../scripts/neetlive/drop_isolated_dbs.py --apply` |
| TEST cleanup / backup drill (preview only) | `python ../scripts/neetlive/test_cleanup103.py`, `python ../scripts/neetlive/backup_drill103.py` |
| App-server API parity / keys / real-server flags | `python tests/app_api_parity_iso107.py`, `python tests/app_key_iso107.py`, `python tests/site_flags_real_iso107.py` |
| App contract doc (after the parity run) | `python ../scripts/neetlive/app_contract107.py` |
| Staging TEST accounts (preview) | `python ../scripts/neetlive/seed_staging107.py` |
| Frontend build | `cd /app/frontend && yarn build` |

## 3. Every owner switch and its default
| Switch | Default | Where |
|---|---|---|
| Rapid Fire tile / relay | Off (hidden) | Super Admin › Witcircle feed; needs WITCIRCLE_SERVER_URL |
| Rank relay | Off | the same card |
| Witcircle feed | Off (503 off) | Super Admin › Witcircle feed + WITCIRCLE_FEED_KEY (unset) |
| Wit Card feed | Off (503 off) | Super Admin › Witcircle › Wit Card card + WITCARD_FEED_KEY (unset; must differ from Witcircle's), sandbox WITCARD_SANDBOX_KEY |
| Play Store badge | Hidden | frontend `lib/appLinks` PLAY_STORE (empty) |
| NEET series | "coming soon" (placeholder dates from 1 Feb 2027, hidden hub) | `tejas_series` all-india-neet-2026-27 |
| Redis / CDN / queue | Not set: today's MongoDB / same-server path | env REDIS_URL / UPSTASH_*, MEDIA_CDN_URL, QUEUE_URL |
| Student Choice tile | Visible (says "abhi band hai" while Choice is closed) | NeetLive Home; readiness in Super Admin › Content check › Chapter pool |
| Live day pauses (starts, pdf, share, analysis, board, email) | Off (nothing paused) | Super Admin › Live day |
| Google pages / PYQ pages (+ TEST scope) | Off | Super Admin › Master › Google pages |
| One solution, card AI for students, Yaad, App first | Off | their Super Admin cards |
| Content check before a NEET paper goes Live (Phase 102) | On (`content_check`) | site flag; a failing paper stays Off with its Hinglish reason |
| IndexNow | key file served; owner key optional | env INDEXNOW_KEY |
| App connection keys for the Witcircle app's server (Phase 107) | On (`app_keys`); no key until the owner makes one; env APP_SERVER_KEY still works | Super Admin › App connection (APP_GO_LIVE_P107.md) |
| Shared chapter words for the Witcircle app (Phase 108) | On (`app_chapters`): `app_chapter` / `app_chapters` beside official names | chapter_crosswalk_v1.json; APP_TEAM_HANDOVER_P108.md |
| Real Witcircle Rank API relay (Phase 108) | On (`rank_neet`), but idle until `WITCIRCLE_APP_API` + `APP_SERVER_KEY` are set and the Rank switch is On | NEETLIVE_APP_API_V1.md › Phase 108 |
| Owner sign-in follows ADMIN_EMAIL / ADMIN_PASSWORD at every start (Phase 106) | On (`owner_sync`) | site flag; other owner accounts get `password_login_off: not_admin_email` (kept, not deleted) |
| Site flags, NeetLive LOCAL On | `attempt_in_hub`, `unique_pictures`, `split_pack`, `batch_save`, `regrade_progress`, `board_live`, `live_day`, `infra_card`, `read_wait`, `content_check`, `same_origin_writes`, `auth_soft_address`, `staff_login_audit`, `result_split`, `grade_sweep`, `result_calm`, `owner_sync`, `app_keys` | `backend/assets/exams/site.json`, `frontend/src/exam-site.json` |
| Site flags, NeetLive LOCAL Off | `shifts` (NEET has no shifts), `auto_reread` | the same files |

**Phase 111 (launch, 19 Dec):** the defaults above changed once, by `launch_switches_v1` at the next start. The full table and reasons are in LAUNCH_SWITCHES_P111.md and on Super Admin home › Switches.
- **Turned On:** Rank, Rapid Fire relay, Rapid Fire one sign-in, Witcircle feed, Wit Card feed, Witcircle pings, Google + PYQ pages, One solution, App first, Student Choice (pick + random).
- **Stay Off:** live-day pauses, NEET series hub, card AI for students, Yaad, Matched AI reading, auto re-read, Play Store badge, Redis / CDN / queue, TEST scope pages.
- The apply runs once per database; after that the owner's own choice stands. AI runs only when the owner presses a button.

## 4. Every owner task (handbook)
| # | Task | Handbook |
|---|---|---|
| 1 | Upload a Mock / PYQ / Chapter book PDF | [01_upload](handbook/01_upload.md) |
| 2 | Fix held questions | [01_upload](handbook/01_upload.md) |
| 3 | Run the content check, read a failing line | [01_upload](handbook/01_upload.md) |
| 4 | Bulk publish with preview | [01_upload](handbook/01_upload.md) |
| 5 | Make the answer key complete | [02_keys_regrade](handbook/02_keys_regrade.md) |
| 6 | Correct a key after the exam (bonus / new option) and regrade | [02_keys_regrade](handbook/02_keys_regrade.md) |
| 7 | Set series dates, give a paper its day | [03_series_live_day](handbook/03_series_live_day.md) |
| 8 | Release time and late release | [03_series_live_day](handbook/03_series_live_day.md) |
| 9 | Run a live day (control room, runbook) | [03_series_live_day](handbook/03_series_live_day.md) |
| 10 | Score 650 / High Chance / Matched / Misfire | [04_score650_hc_matched](handbook/04_score650_hc_matched.md) |
| 11 | Student Choice settings + chapter pool | [04_score650_hc_matched](handbook/04_score650_hc_matched.md) |
| 12 | Guides, PYQ pages, Google switches | [05_guides_pyq_google](handbook/05_guides_pyq_google.md) |
| 13 | Witcircle connect day, relays, pings | [06_connect_day](handbook/06_connect_day.md) |
| 14 | Wit Card connect day (own key, pull-only) | [06_connect_day](handbook/06_connect_day.md) |
| 15 | Key rotation (`..._NEXT`, retire) | [06_connect_day](handbook/06_connect_day.md) |
| 16 | Daily: "Ab kya karna hai", search, Final check, TEST cleanup, switch list | [07_daily_check](handbook/07_daily_check.md) |
| 17 | Redeploy + production checklist | DEPLOY_GUIDE_OWNER.md › Redeploy addendum, Owner production checklist |

## 5. Open items and their owners (the same numbers as the top of PENDING_OWNER.md)
| # | Item | Owner |
|---|---|---|
| 1 | Domain: DONE (verified 14 Dec 2026) | owner (done) |
| 2 | First real NEET paper | owner |
| 3 | Real NEET PYQ papers + keys, then the PYQ Google pages switch | owner |
| 4 | Chapter-wise books (82 chapters) and Student Choice readiness | owner |
| 5 | All India NEET Test Series dates and papers | owner |
| 6 | Real Score 650 bank and series names | owner |
| 7 | Tags workbooks and the Engine Pack | owner |
| 8 | NeetLive guides | owner |
| 9 | Witcircle connect day + Rank / Rapid Fire contract | Witcircle + owner |
| 10 | Wit Card key and hand-over | Wit Card + owner |
| 11 | Search Console and IndexNow | owner |
| 12 | Production owner password | owner |
| 13 | Contact email, tagline, SVG logo, Play Store package | owner |
| 14 | NEET rank / college data | Witcircle (app team) |
| 15 | `/static/*` long cache, a real 301 and 404 | platform (Emergent Support) |
| 16 | 10M scale-up | owner + platform |
| 17 | Pillow 12 → 13 | agent (a separately tested pocket) |
| 18 | **Redeploy** for the Phase 107 owner-sync fix + App connection | owner (next step) |
| 19 | Witcircle app LIVE key on production (App connection) | owner |
| 20 | WEBSITE_CEO_TOKEN (optional) | owner |
| 21 | **Witcircle Rank API:** set `WITCIRCLE_APP_API` + `APP_SERVER_KEY` in Secrets, Rank switch On, redeploy | owner |
| 22 | Send APP_TEAM_HANDOVER_P108.md (3 questions) to the app team | owner |
| 28 | **Storage (Phase 114):** Live SUPABASE_BUCKET = `neetlive`, Test = `neetlive-test`; then Redeploy when the owner says | owner |
| 27 | **NEET Rapid Fire sign-in (Phase 113):** create the Rapid Fire key in Super Admin › App connection → paste it into the app's card → tell the app team "keys ready" → Redeploy | owner (next step) |

## 6. How to resume work
- **Read first:** this file, then the newest resume note (`memory/neetlive/PHASE104_RESUME.md`), then G12_GATE.md.
- **Rules that never change:** production is sacred (read-only GETs only); TEST data only; disposable `tejas_isolated_*` DBs, dropped afterwards; no git reset / checkout / stash; commit / push / deploy only by the owner; routes are never removed; scores, response bodies, testids and the meaning of Hinglish copy stay unchanged; speed ≤ +5 %; weight ≤ the P92 budget; JeeLive unchanged.
- **Fixtures:**
  - The bridge `tests/neet_bridge22.py` seeds TEST students, the TEST owner and the 180-question TEST paper in its own DB.
  - The preview seeds (`seed_preview_g6 / g8`, TEST_NEET_FIXTURE) are listed in `memory/test_credentials.md`.
  - Trees for before/after comparisons: `/root/p2/wtA39` (speed baseline), `/root/p2/wt105A` (103e-closed tree).
- **Suites:** every suite in `memory/neetlive/REGRESSION_SET.txt` runs in the guards. They are listed here so nothing is missing:

<!-- SUITES (generated from REGRESSION_SET.txt by handover_check104.py --write) -->
- `backend/tests/chapter_time_iso28.py`
- `backend/tests/syllabus_iso27.py`
- `backend/tests/mcq_iso26.py`
- `backend/tests/scoring_iso25.py`
- `backend/tests/neet180_iso23.py`
- `backend/tests/p23_extra_t1_iso.py`
- `backend/tests/test_integrity176_isolated.py`
- `backend/tests/test_iter113_bitsat_branches_isolated.py`
- `backend/tests/test_iter135_hardening_isolated.py`
- `backend/tests/test_iter105_live_series_isolated.py`
- `backend/tests/db_audit_iso194.py`
- `backend/tests/book_publishing_iso170.py`
- `backend/tests/matched_neet_iso75.py`
- `backend/tests/t1_scoring_iso25.py`
- `backend/tests/t1_mcq_iso26.py`
- `backend/tests/hc_units_iso29.py`
- `backend/tests/series_neet_iso30.py`
- `backend/tests/master_jee_series_iso181.py`
- `backend/tests/series_dates_iso187.py`
- `backend/tests/library_aits_iso180.py`
- `backend/tests/words_iso31.py`
- `backend/tests/g3_proof_iso32.py`
- `backend/tests/studio_exams_iso32.py`
- `backend/tests/reader_neet_iso33.py`
- `backend/tests/cutter_neet_iso34.py`
- `backend/tests/storage_root_iso34.py`
- `backend/tests/publish_neet_iso35.py`
- `backend/tests/chapter_neet_iso36.py`
- `backend/tests/picture_cache_iso36.py`
- `backend/tests/pyq_write_iso37.py`
- `backend/tests/pyq_live_iso37.py`
- `backend/tests/g4_proof_iso42.py`
- `backend/tests/g5_accounts_iso43.py`
- `backend/tests/g5_journey_iso46.py`
- `backend/tests/board_basis_iso54.py`
- `backend/tests/site_url_iso54.py`
- `backend/tests/series_dates_iso55.py`
- `backend/tests/series_window_iso55.py`
- `backend/tests/series_dates_adversarial_iso55.py`
- `backend/tests/g7_engines_iso63.py`
- `backend/tests/g7_hc_iso66.py`
- `backend/tests/g7_s650_iso66.py`
- `backend/tests/t200_jee_same_iso66.py`
- `backend/tests/exam_neet_iso75.py`
- `backend/tests/yaad_neet_iso75.py`
- `backend/tests/yaad_padhai_neet_iso75.py`
- `backend/tests/matched_paper_neet_iso78.py`
- `backend/tests/matched_students_neet_iso81.py`
- `backend/tests/witcircle_feed_iso83.py`
- `backend/tests/witcircle_inbound_iso84.py`
- `backend/tests/seo_pyq_guides_iso87.py`
- `backend/tests/seo_indexnow_iso89.py`
- `backend/tests/capacity_iso91.py`
- `backend/tests/weight_guard_iso92.py`
- `backend/tests/student_pack_iso93.py`
- `backend/tests/start_reads_iso93.py`
- `backend/tests/answer_batch_iso94.py`
- `backend/tests/grade_sweep_iso95.py`
- `backend/tests/board_live_iso96.py`
- `backend/tests/auth_iso97.py`
- `backend/tests/live_day_iso98.py`
- `backend/tests/witcircle_ready_iso99.py`
- `backend/tests/infra_iso100.py`
- `backend/tests/queue_iso100.py`
- `backend/tests/cdn_iso100.py`
- `backend/tests/index_review_iso100.py`
- `backend/tests/paper_open_iso101.py`
- `backend/tests/capacity_busy_iso101.py`
- `backend/tests/deploy_safety_iso101.py`
- `backend/tests/owner_doors_iso103.py`
- `backend/tests/launch_safety_iso103.py`
- `backend/tests/same_origin_iso103.py`
- `backend/tests/witcard_iso105.py`
- `backend/tests/content_check_iso102.py`
- `backend/tests/dry_run102.py`
- `backend/tests/account_iso103b.py`
- `backend/tests/owner_sync_iso106.py`
- `backend/tests/site_flags_real_iso107.py`
- `backend/tests/app_api_parity_iso107.py`
- `backend/tests/app_key_iso107.py`
- `backend/tests/sections_neet_iso22.py`
- `backend/tests/chapters_iso182.py`
- `backend/tests/book_publishing_ext170.py`
- `backend/tests/book_publishing_rules_iso170.py`
- `backend/tests/book_reader_regressions178.py`
- `backend/tests/key_table_split190.py`
- `backend/tests/reread_iso179.py`
- `backend/tests/solution_head300.py`
- `backend/tests/media_cdn_iso198.py`
- `backend/tests/media_four_qa216.py`
- `backend/tests/shift_iso279.py`
- `backend/tests/attempt_iso264.py`
- `backend/tests/written_live244.py`
- `backend/tests/master_iso181.py`
- `backend/tests/replace_neet_iso38.py`
- `backend/tests/library_neet_iso38.py`
- `backend/tests/one_paper_lock_iso38.py`
- `backend/tests/option_e_neet_iso38.py`
- `backend/tests/one_paper_restore_t1_iso38.py`
- `backend/tests/t1_one_paper_restore2_iso398.py`
- `backend/tests/pdf_seal_iso39.py`
- `backend/tests/upload_neet_iso39.py`
- `backend/tests/big_neet_iso39.py`
- `backend/tests/matched_machine_iso280.py`
- `backend/tests/matched_intake_iso266.py`
- `backend/tests/hc_whole322.py`
- `backend/tests/t1_upload_iso39.py`
- `backend/tests/t1_pdf_seal_probe_iso39.py`
- `backend/tests/t1_pdf_seal_wall_iso39.py`
- `backend/tests/t1_stalled_dismiss_restore_iso400.py`
- `backend/tests/key_latest_iso46.py`
- `backend/tests/replace_iso300.py`
- `backend/tests/replace_shared_t1_249.py`
- `backend/tests/upload_delete234.py`
- `backend/tests/one_paper_restore_t1_iso38.py`
- `backend/tests/rush_iso55.py`
- `backend/tests/pin_scan_iso62.py`
