# Phase 110 · L4 Content quality gate ($0 AI) — evidence (26 Dec 2026)

Spent on AI: **$0**. Everything here is mechanical.

| REQ | Pocket | Where | Result |
|---|---|---|---|
| 11001 | Validators | `content_build/quality.py` (Wit Cards, RF, Stories, Colleges, Rank) + `features/match/content_health.py` (Match keeps its own module boundary) | Rules: empty / length / LaTeX braces + `$` pairs / missing formula SVG (WC); 4 options, one valid key, no duplicate or empty option, explanation, LaTeX (RF); v1 schema + tile fit (Match); empty slide / latex without svg / image ref (Stories); required fields, state/UT, duplicate name+city (Colleges); category set, opening ≤ closing, monotonic marks tables (Rank) |
| 11002 | Health report | `phase110/content_health.md` + `content_health.json` | 157 chapters (JEE 75, NEET 82): verified / pending / broken / quarantined per chapter, with P114/P115 flags |
| 11003 | Quarantine, never delete | RF: `wc.served=false` + `wc.removed{at, reason "p110 quarantine (r110-1): …"}` + history; WC: `hidden` + `hidden_reason` | **3 RF quarantined** (duplicate options: NEET biotech, JEE P&C, JEE sequences). **0 WC quarantined**: the 6 first flagged only lacked their formula SVG, so they got a mechanical render instead |
| 11004 | Safe fixes with diffs | `releases/r110-1.json` (before/after per field) | **21 fixes**: 15 whitespace / zero-width / control-character cleanups + **6 formula SVGs rendered** (`wc-chem11-sbc-03/06/07/08`, `-v3-003/019`; same TeX → SVG + 64ex rule as the importer) |
| 11005 | NEET labels | RF data has `syllabus` = "NEET" (2,403) and "NEET UG" (4,723); serving maps both to `wc.exam = "NEET"` (`EXAM_OF`), so no data changes and nothing is lost. The UI says "NEET" for the exam and "NEET UG" only where it names the official exam or a data source (countdown "NEET UG 2027", MCC data) | mapping recorded in the report |
| 11006 | NEET Wit Cards gaps | After jee↔neet id mapping: **0 of 82 NEET chapters are missing Wit Cards, 0 are below 10** (min 55, median 120). The gap in the launch plan was about depth, not missing chapters | `content_health.md` |
| 11007 | Never empty a chapter | quarantine checks every chapter it touches; RF min 20, WC min 10 | 0 held; **0 chapters below minimum** (RF min 60 / 99, WC min 55) |
| 11008 | Verified-first serving | `features/rapid/router.py` `choose`: in a chapter with ≥ 20 verified questions, a round draws verified ones first; pending ones still fill it, so nothing runs short. Flag `RF_VERIFIED_FIRST=0` turns it off | **156 / 157 chapters** eligible (not: `jee-math-11-introduction-to-three-dimensional-geometry`, 19 verified, flagged P114). Verified share of served links today: 58.5 %. The offline bank on the phone (`src/rapid/bank.ts`) still picks evenly; noted for P114 |
| 11009 | Budget ledger | `/app/memory/product/budget_ledger.md` + `content_build/budget.py` | 6 buckets = $100; per-bucket estimate from today's counts × measured tokens × `core.PRICE` |
| 11010 | Spend guard | `core.Run.guard`: launch-* bucket caps, the $100 parent cap, the reserve only as far as root has approved, the reservation written before the call | `tests/test_phase110.py` |
| 11011 | Revertible release | `python3 -m content_build.quality apply r110-1` → DB + bundle (`witcards` hash resync, `content_cards` newer sync marks) + `releases/r110-1.md` (student-visible diff). **Revert: `python3 -m content_build.quality revert r110-1`** (restores every touched doc and rebuilds the bundle) | Revert drill: 24 docs restored, 0 quarantine left, then re-applied |

## Other findings (reported, not changed)
- **Match:** 3 of 4,271 published sets have W10-suffixed fact ids (`…f3-w10`) that break the v1 id pattern. They play fine. Flagged for P113; Match goldens are untouched.
- **Colleges:** `koshys-institute-of-technology` has no city. A real-world fix is not mechanical, so it is left for the data owner. Test fixtures (`test-*`) are skipped, because production never serves them.
- **Rank data:** JEE Main 2026 (10,733 rows) has 0 bad categories, 0 rows with opening > closing and 0 non-monotonic tables. COMEDK points are monotonic.
- **Production bundle:** the re-export also carries **437 visible Wit Cards** (and 116 changed) that the preview already shows but that were never exported. They go out on the next Publish; ids are in `releases/r110-1.diff_vs_published.json`.

## Speed Score (p106_score.mjs, median of 3, 4× CPU / Fast 4G, same hour, both builds use EXPO_PUBLIC_BACKEND_URL=http://localhost:8215)
The P108 build can't be rebuilt: P107/P108 were never committed on their own, and the pod restart wiped /tmp. So the baseline is the same one P108 was measured against: the **P106 HEAD build** (git worktree, exported fresh).

| Build | Score | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 |
|---|---|---|---|---|---|---|---|---|---|
| P106 HEAD (P108 scored 67 against this build's 65) | 65 | 3691 | 2027 | 72 | 1115 | 52.7 | 251 | 16.4 | 88 |
| **P109 + P110** | **65** | 3723 | 2009 | 72 | 1103 | 51.6 | 247 | 16.3 | 88 |
| points | | 66 | 60 | 91 | 54 | 67 | 61 | 22 | 100 |

The score did not drop: it matches the same-hour baseline. S5 is 1.1 fps lower, which is within run-to-run noise (P108 recorded 52.6).

## Suites
Match (goldens: phase91 / phase98 incl. the module boundary), Phase 2x/3/102–110, Stories: **396 passed**, plus the testing agent's 33 checks.
Not counted:
- the known order flake `test_rf_bank_parts_and_pool_byte_identical`, which passes alone;
- 2 legacy `test_phase3` asserts that later phases outdated (forgot-PIN copy, ingress-IP hop);
- `test_phase2::test_exam_tags`, which was updated to accept the new "p110 quarantine" state.
