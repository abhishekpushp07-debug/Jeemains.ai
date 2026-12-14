# NeetLive.ai · the 100 × 26 pocket plan (v1, 9 Dec 2026)

Read with `../overview.md`. One file per gate, so a builder reads only the gate it works in (lean context).
This plan is the map. Before each phase starts, the orchestrator writes `../phase{N}/requirement.md` + `journeys.md` from this plan **and from what earlier phases actually delivered**, and may rename or reorder that phase's pockets (with a line in the phase doc saying why). Phase 1 is already written in full.

| File | Gate | Phases |
|---|---|---|
| G00_G01.md | G0 The copy boots · G1 Cut every cord | 1–10 |
| G02.md | G2 Brand | 11–20 |
| G03.md | G3 The exam | 21–32 |
| G04.md | G4 Content in | 33–42 |
| G05.md | G5 Student core | 43–54 |
| G06_G07.md | G6 All India NEET Test Series · G7 Practice engines | 55–74 |
| G08_G09_G10.md | G8 Matched · G9 Rank + app · G10 Search | 75–90 |
| G11_G12.md | G11 Ready for 10,000,000 · G12 Launch | 91–100 |

## The pocket contract (every pocket, every phase)
1. **Small:** one change with one proof. If it needs two proofs, it is two pockets.
2. **Isolated:** a pocket touches only the files it names. Two pockets that need the same file run one after the other, and each leaves the file green. A pocket never changes a shared contract (route, request model, data shape, token name, `data-testid`) without re-running every user of it.
3. **Proven:** a pocket is done only with fresh evidence: a test result with counts, a measured number, a screenshot path, or a search result. Each claim is labelled measured / inferred / guessed; guessed is not done.
4. **Reversible:** additive first (new field, new token, new config name). Hide, don't delete. No data is dropped; students' records are never edited.
5. **Never blocks:** a pocket that needs the owner is parked in `memory/neetlive/PENDING_OWNER.md` with what is needed and why, and work moves to the next pocket.
6. **Lean:** read only the phase docs and the files the pocket names (`rg -n`, line ranges); bulk work in one script; cap output (`| head -c 3000`); mask personal data; isolated suites one at a time through the lock.

## The three fixed pockets (A, Y, Z) in every phase from 2 to 100
- **A · Scope and before-state.** Read this phase's requirement.md + journeys.md and only the named files; record the before-state (counts, suite results, screenshots, speed numbers) in the phase's gate entry.
- **Y · Regression and speed guard.** Re-run every earlier suite and walk that covers a file this phase changed (through the lock), plus the speed baseline from Phase 4: API p95 (start, save, submit, result), first load at 390 px, JS bundle size. No regression beyond 5 % without a written reason.
- **Z · Phase record.** `memory/NEETLIVE_GATES.md` entry (07_GATES.md template), `memory/CHANGELOG.md` lines marked MACHINE or LOCAL, `PENDING_OWNER.md` updated, `make_inventory.py` re-run where words, colours or modules changed, handback in 15 lines or fewer.

Pockets B to X (23 a phase) are listed in the gate files. Their proofs are written in each pocket's line or, when obvious, are the pocket's own test.

## After every phase (the orchestrator, not a pocket)
The independent tester (`e2e_tester`) checks that phase's journeys. Failures go back to the builder as narrow fixes (at most two rounds, then the owner is told). The next phase starts only after the tester's report is read.
