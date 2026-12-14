# Website → App: charan 9 (2027 Jan Attempt) — preview only, not live

Status: built on PREVIEW (30 Nov 2026). Live only after the Owner writes "deploy".

1. List door: `GET /api/shift-papers` (the suggested path, unchanged). Usual envelope `{data, error, meta}`.
   - Without sign-in: `tile` ("on"/"off") and `papers`. Each row: `shift`, `set_id`, `source` ("memory"/"official"), `count`, `of` (75), `minutes`, `maximum`, `title`, `updated_at` (unix seconds), optional `levels` {`easy`,`medium`,`hard`,`extreme`} (sum = `count`).
   - Signed in: also `attempt` {id, status, started_at, deadline, score, resumable, result_available} or null, `latest_result_id`, `attempt_count`, `first` {score, maximum, rank, n} or null (rank/n null until the leaderboard is ready).
   - Only the paper to take now per shift (NTA over memory-based). `levels` only when the paper has its own level sheet and the Owner's switch is On.
2. The paper: `test_kind` "shift" on paper page, attempt, result, My Tests rows; +4 / −1 / 0; whole paper 180 min, part paper 2.4 / 1.6 / 3.2 min a question rounded up (max 180).
3. A paper that left the list: running attempt finishes; a new start gets 404 with `error.message` "Is shift ka naya paper aa gaya hai, list se naya paper kholiye."
4. Rank: `GET /api/attempts/<id>/leaderboard` as for every paper; only the first attempt is ranked (a re-attempt sees the same board, `you` = first attempt). Fixed on preview for every leaderboard: a TEST account was taken out of rank and n twice (a student below it could see rank 0).
   A running attempt on a paper that NTA has hidden is not in the list (as your note C says); it finishes from My Tests.
5. Not done yet: no real 2027 paper; the first TEST paper on live will be told to you before students see anything.
