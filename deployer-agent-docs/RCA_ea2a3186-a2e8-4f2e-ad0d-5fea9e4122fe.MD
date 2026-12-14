# Read-only production data report — jeelive.ai (JEELIVE.AI)

Scope: READ-ONLY MongoDB inspection. No deploy/write/update/delete performed.
DB: jlive-ceo-inspect-test_database | active run: ea2a3186-a2e8-4f2e-ad0d-5fea9e4122fe

Owner concern: Super Admin > Matched > "Real papers" > "Purane PYQ paper (rehearsal)" lets an old 2025/2026 JEE Main PYQ paper be registered as a REAL Matched paper. Owner's rule: 2025/2026 PYQs must only be in OUR match-against DB, never real papers.

## VERDICT
CONFIRMED. 2025 AND 2026 JEE Main PYQ papers ARE registered as real Matched papers. All are MANUAL registrations (no `auto` field). There are ZERO auto (2027-attempt intake) matched papers.

## 1. tejas_matched_papers — 30 docs, ALL MANUAL
- None of the 30 docs has an `auto` field (verified: count auto exists = 0) -> all 30 are manual registrations, not 2027 auto-intake.
- Common fields on all: on=true, origin="nta", questions=75, by="edc17534-b756-4b0b-9734-7e1f9a9d3b97", no site.gone field. created_at/updated_at epoch ~1796419135-1796419206 (single burst).
- Year split: 2026 = 19 docs; 2025 = 11 docs.
  - 2026: 01-21 s1/s2, 01-22 s1/s2, 01-23 s1/s2, 01-24 s1/s2, 01-28 s1/s2, 04-02 s1/s2, 04-04 s1/s2, 04-05 s1/s2, 04-06 s1/s2, 04-08 s2
  - 2025: 01-22 s1/s2, 04-02 s1/s2, 04-03 s1/s2, 04-04 s1/s2, 04-07 s1/s2, 04-08 s2

## 2. tejas_matched_reals — total 2250
- Per paper: uniform 75 each across all 30 papers (verified 2 papers; 30x75=2250).
- Per stage (global): queued=2223, done=26, shortlisted=1.
- 30 distinct `paper` values == the 30 matched_papers _ids.

## 3. tejas_matched_shifts — DOES NOT EXIST in this DB.
Nearest existing candidates (NOT queried, to avoid guessing a renamed collection): tejas_matched_cards, tejas_matched_settings. Need correct name to read.

## 4. tejas_matched_pairs — count per paper
Only one paper present: jee-main-pyq-2026-01-28-s2 = 19. No other papers.

## 5. tejas_abhyaas_runs — DOES NOT EXIST.

## 6. tejas_yaad_cards — DOES NOT EXIST. (no locations/section or read.state data available)

## 7. tejas_yaad_settings — DOES NOT EXIST. (no _id:"yaad" doc)

## 8. tejas_sets (test_kind="pyq", exam="JEE Main", is_deleted!=true) — 30 docs
- pyq_date years: 2026 = 19, 2025 = 11 (same dates/shifts as matched_papers).
- catalog_section_id="jee-main:jan-2027": 0 docs. No catalog_section_id field present on any of the 30.

## Absent collections note
tejas_matched_shifts, tejas_abhyaas_runs, tejas_yaad_cards, tejas_yaad_settings are not present. Present matched/* collections: tejas_matched_papers, tejas_matched_reals, tejas_matched_pairs, tejas_matched_cards, tejas_matched_settings, tejas_matched_history, tejas_matched_rows, tejas_matched_reference, tejas_matched_locks, tejas_matched_issues, tejas_matched_imports, tejas_matched_parts, tejas_matched_files.

## Suggested code fix (for E1 — NOT applied)
In the "Purane PYQ paper (rehearsal)" registration path, guard against registering a PYQ whose year < current attempt year (e.g., block 2025/2026 PYQ dates from becoming real matched papers; they should remain match-against corpus only). The 30 existing manual entries (19x 2026 + 11x 2025) and their 2250 matched_reals / 1 matched_pairs paper may need cleanup per owner's decision.
