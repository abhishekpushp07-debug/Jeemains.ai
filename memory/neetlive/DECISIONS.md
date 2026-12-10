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
