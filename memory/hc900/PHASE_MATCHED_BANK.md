# Matched from the whole database (Yaad + bank). Built 4 Dec 2026, preview only, every switch Off

## What it is
- **Yaad:** one card per identical question (same words, options and answer) across the whole JEE Main database.
  Each card lists every place the question appears (AITS, PYQ, High Chance, Chapter-wise, Bloodline, Wing Fire, Mocks) and keeps one reading.
- **Bank match:** each counted real paper's questions are matched against Yaad. Code first: five routes, the top 8 each, 40 at most.
  Then AI: a shortlist of 5, more in fives up to 15, a deep check, and a second checker with the lower grade winning.
  Rungs Same question … Same chapter. A pair the AI calls Not a match falls back to its honest tag rung. "Not a match" is never shown.
- **Shift:** 38–51 matches, owner-set in Yaad limits. Five checks ("Pakki jaanch"): read, checked, rung, before-shift, deterministic.
  Red (Same chapter fill) needs the owner's OK. Hatao / Wapas lo per claim. Publish goes into the same `tejas_matched_shifts` doc the app polls.

## Files
- `tejas/yaad_cards.py`: identity, sections (`SECTIONS`, `READ_ORDER`), card building.
- `tejas/yaad_sync.py`: sync from sources. Hidden, deleted and TEST sources are left out.
- `tejas/yaad_read.py`: reads cards (reuses AITS Matched readings). Stand-in hooks: `CALLS['opus'|'second'|'figure']`.
- `tejas/bank_match.py`: worker (`queue`, `queue_again`, drain). Real questions first. Re-runs send only new cards to AI.
- `tejas/bank_pick.py`: ranking, `choose` (deterministic tie-break, one row at a time), `checks`, `signature`.
- `tejas/bank_view.py`: one shift for the owner and for publish (nearest 4 per real question).
- `tejas/bank_api.py`: owner doors under `/api/admin/matched/yaad*` and `/api/admin/matched/bank*`.
  - Publish keeps only matches at Same topic or better, unless the closest one is lower.
  - The doc has `engine: 'bank'` and a `headline`. The AITS publish writes `engine: 'aits'`, `headline: None`.
- `tejas/matched_publish.py`: student `/api/matched/{sid}` and the list carry `headline` when present.
- UI: `features/admin/matched/MatchedYaad.js`, `MatchedBank.js`, tabs `yaad` and `bank` in `MatchedHome.js`. Student `features/Matched.js` shows the headline.

## Tests
- `tests/bank327.py` **29/29** (isolated, stand-in AI). It also writes `docs/app_reply_v7/samples/34_matched_whole_database_shift.json`.

## Open
- Model: Yaad reads, shortlists and the first checker call `('anthropic', 'claude-opus-5-5')`, which is in the integration playbook's model list (checked 4 Dec).
  The second checker is the website's GPT (`astra`). AITS Matched models are unchanged.
- No real 2027 paper exists yet. The first live run needs the owner: Yaad "Padhai chalao", then a real paper in Real papers.
