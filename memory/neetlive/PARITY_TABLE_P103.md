# Parity table (Phase 103b A, 14 Dec 2026): every JeeLive tool and screen → NeetLive
**Status words:**
- **same:** the same machine, with NeetLive words and NEET rules.
- **replaced:** NEET's own version of the same job.
- **not offered:** has no meaning for NEET. Each one comes with its reason and its 404 / hidden proof.

**Missing: 0.** Sources: G3–G12 gate records, WITCIRCLE_APP_PARITY.md (app doors), the Phase 4 / 20 / 54 / 74 / 82 / 98 tables, the frontend route list (`App.js`) and the Super Admin nav (`AdminWorkspace.js`).

## Student screens
| JeeLive | NeetLive | Status | Evidence |
|---|---|---|---|
| Landing `/` | NeetLive landing (NEET words, og / twitter tags) | same | g5_accounts_iso43 (built public pages, no JEE word); walk103b |
| Home `/home` (exam cards) | NEET UG cards + Student Choice / High Chance / Score 650 tiles | same | switch_proof103; walk103b |
| `/exams/:slug` hub | `/exams/neet-ug` | same | sections_neet_iso22 |
| Mock Tests `/exams/:slug/mocks` | NEET UG Mock Tests (180 = 45 × 4) | same | publish_neet_iso35, neet180_iso23 |
| PYQ `/exams/jee-main/pyq` (shift papers) | `/exams/neet-ug/pyq` by year, one paper per year, no shift | replaced | pyq_live_iso37 (L: one paper, no shift field) |
| Attempt papers `/exams/jee-main/jan-2027` (sessions + shifts) | `neet-2027` attempt section (one paper, no shift) | replaced | pyq_live_iso37 › L |
| Chapter-wise `/exams/:slug/chapters` | NEET chapter-wise (NCERT 11 / 12 syllabus) | same | chapter_neet_iso36 |
| Results `/exams/:slug/results` | same, +4 / −1, max 720 | same | g4_proof_iso42, dry_run102 |
| Series `/series/:id` (JEE series) | All India NEET series (50 days) | same | series_window_iso55 |
| Player `/attempts/:id` | same player, NEET sections, answer batch | same | answer_batch_iso94, chaos_iso94 |
| Result `/results/:id` (+ key-correction note) | same, NEET marking, regrade note | same | grade_sweep_iso95, dry_run102 |
| Leaderboard `/rank` | Witcircle Rank relay (off-state calm copy) | replaced | witcircle_inbound_iso84 |
| Rapid Fire `/rapid-fire`, Mission, Misfire | same doors (Rapid Fire / Mission via Witcircle relay; Misfire local) | same | witcircle_inbound_iso84, g7_engines_iso63 |
| Student Choice `/choice` | NEET pool (Physics / Chemistry / Botany / Zoology) | same | g7_engines_iso63, content_check_iso102 › 554 |
| High Chance `/high-chance` | NEET High Chance (45 per subject) | same | high-chance suites in guards |
| Score 200 `/score-200` | Score 650 (of 720) | replaced | t200 / score650 suites in guards |
| Matched `/matched` | same, NEET cards | same | matched_students_neet_iso81 |
| Test pass `/test-pass` | same | same | guards (test_pass) |
| My tests / saved drafts / profile | same | same | walk103b, g5_accounts_iso43 |
| Sign-up / sign-in / Forgot PIN / delete account | same (phone + PIN), delete + owner "Wapas lao" | same | g5_accounts_iso43, auth_iso97 |
| Competitions `/competitions` | same | same | guards |
| Book series `/book-series` | same | same | guards |
| PYQ public pages `/neet-ug/pyq/:year` | NEET only (switch Off by default → 404) | same | walk103b (K state) |
| Guides `/guides` | same | same | walk103b |
| Privacy / accessibility / contact | NeetLive copy | same | walk103b |
| JoSAA / college choice, BITSAT, IIT words | none | not offered: no NEET meaning (words scan proves no such word on student screens) | walk103b › words |

## Super Admin (owner)
| JeeLive | NeetLive | Status | Evidence |
|---|---|---|---|
| Master home + exam pages + Upload PDF | same (NEET UG) + "Ab kya karna hai" + search | same (+ Phase 102) | content_check_iso102, walk102 |
| Fix list / rules repair | same | same | book_publishing_iso170, dry_run102 |
| Key correction + regrade | same | same | dry_run102, grade_sweep_iso95 |
| Library, Students, Team | same (Students opens `?q=`) | same | owner_doors_iso103 |
| Student Choice / High chance / Solution button / Matched / Level aur Tags | same | same | guards |
| Final check | same | same | launch_safety_iso103 |
| Guides admin / Brand | same (NeetLive palette) | same | brand_name.py |
| Live day / Infra | same | same | live_day_iso98, infra_iso100 |
| Studio (JEE question studio) | same doors; NEET rules at publish | same | content_check gate |
| BITSAT / JEE Main shift tools | none | not offered: NEET has one paper, no shift, no BITSAT | pyq_live_iso37 › L; exam_pack_check |
| — | Witcircle feed + Wit Card, Content check, Handbook | NeetLive-only additions | witcard_iso105, content_check_iso102 |

## App doors (Witcircle app)
See WITCIRCLE_APP_PARITY.md §1–3: every door is mapped, 0 missing.
