# Phase 33: JEELIVE Sync — read-only card + Rank data pipeline from GitHub (Jeemains.ai, branch App)

Version: phase-33. Product rules: `../overview.md` ("Phase plan after Colleges" → Phase 33; isolation rules: never call JEELIVE servers; `/app/jeelive_reference` stays a frozen reference). Phase 2 rules for cards still apply (see `../phase2/requirement.md`).

## Facts verified by root (12 Dec 2026, via the owner's GitHub connection)
- Repo `abhishekpushp07-debug/Jeemains.ai`. JEELIVE saves to branch **`App`** (latest commit 11 Dec 07:07). Other branches: `Witcards` (= this app), `Neetlive` (a website project), `Wit-circle`, `main`, `claude/...`. **Only `App` is a source.**
- On `App`, `backend/rapidfire/cards/*.json` last changed **19 Nov 2026**; sampled blob SHAs equal our 10 Dec snapshot. `neetlive/content/cards` last changed 25 Oct. So right now the sync should find **0 new cards**; the owner's newer cards are not on GitHub yet (they will arrive when JEELIVE is saved to `App` again).
- Rank data lives in `backend/rank_data/` on `App`.
- GitHub connection id: `b7f01b14-6a34-4840-acd3-95a0070c94fc` (Emergent-held token, fetched per run via the connectors `access-token` endpoint with `EMERGENT_LLM_KEY`; token in memory only, never logged or stored).

## Functional requirements
- REQ-830 [event] **Command-line sync** (`python -m features.sync.jeelive --dry-run | --apply`, not a public route) reads, read-only over HTTPS GitHub API, the `App` branch: `backend/rapidfire/cards/**`, `neetlive/content/cards/**` (NEET cards), and `backend/rank_data/**`. It records the commit SHA it read. Uses blob SHAs to download only changed files. Polite: User-Agent, ≤ 1 request / 100 ms, resumable.
- REQ-831 [always] **Dry-run report** (plain words, saved under `backend/data/sync/reports/`): per exam → subject → chapter: new, changed, unchanged, removed cards; new or changed Rank data files with checksums; anything it cannot map (unknown subject / chapter) listed, never guessed.
- REQ-832 [event] **Apply** imports with Phase 2 rules: same card ids, JEELIVE → Wit Cards wording, chapter mapping into our syllabus backbone, review status respected (held / pending cards stay out of play), de-dup against existing cards. Changed cards update in place keeping history; **removed cards are hidden, never deleted**; player history untouched. Rank data files are staged to `backend/data/rank/` only when their checksum is new, with the old file kept; new exams (e.g. NEET) are staged but not wired (Phase 35 wires them).
- REQ-833 [always] After apply: content bundle + checksums refreshed, `/api/health/content` stays ok, Rapid Fire serving counts updated, and a one-line summary appended to `backend/data/sync/history.jsonl`.
- REQ-834 [always] Nothing outside `features/sync/`, `data/sync/`, the bundle entry and tests changes; no runtime call to GitHub or JEELIVE from the app; app.json, symlink, requirements, deploy config untouched.

## Quality requirements
```
Q-300 Tag: Read-only
      Scale: write calls made to GitHub; calls to JEELIVE hosts
      Must: 0   Plan: 0
Q-301 Tag: Diff.Correctness
      Scale: wrong new/changed/unchanged classifications on today's App branch (expected: 0 new / 0 changed cards) and on 3 synthetic fixtures (added, edited, removed cards)
      Must: 0   Plan: 0
Q-302 Tag: Apply.Safety
      Scale: deleted cards, lost history, changed player data, broken Rapid Fire rounds after an apply on fixtures
      Must: 0   Plan: 0
Q-303 Tag: Efficiency
      Scale: files downloaded on a no-change run
      Must: ≤ 3 (listings only)   Plan: listings only
Q-304 Tag: Isolation
      Scale: failing earlier tests
      Must: 0   Plan: 0
```
