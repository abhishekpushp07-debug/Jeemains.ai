# Witcircle MVP, part 1: the safe base (10 Dec 2026)

What it does, for students: nothing they can see. Every JEELIVE student gets exactly today's app. It is the base the
next parts stand on.

- **Old builds are told apart.** A Witcircle build marks its calls to our server with `X-WC-Build: 1`
  (`frontend/src/witcircle/build.ts`): the website relay, Rapid Fire (and its pass and guest pass), the switches, Rank,
  Stories. A call without the mark is an old JEELIVE build: `backend/witcircle.py` `exam_for()` answers it as JEE,
  whatever it says. The website never sees the mark (`jl_proxy.py` makes its own header list).
- **The student's type** (exam JEE/NEET, class 11/12/dropper) is kept on the phone the moment it is chosen
  (`src/witcircle/type.ts`, works offline) and on the player's account (`GET/PUT /api/rf/wc/type`, `wc_types`). The
  newer choice wins, by the time it was made; every change is added to `wc_type_changes`. A guest's choice moves into
  the account at sign-in. No type = JEE.
- **The owner's switches** (`wc_settings`): `neet` and `safe`, both off. Safe mode wins over every switch. Phones read
  them in `GET /api/app/switches` (`"witcircle"`); the owner sets them with `POST /api/owner/witcircle/switches`
  (owner sign-in; the control room page comes in part 8). Every change is kept in `wc_switch_log`.
- **Account deletion** (the stores' rule, the student's own request) also takes the student's type and its changes.
  Nothing else deletes anything; no expiry index.

## Checks (all passing)
- `backend/tests/test_witcircle_base.py`: 7/7 (types, newer wins, history, old builds, switches, safe mode, nothing
  deleted, the switches answer keeps every old key).
- Account deletion, switches, classes, contacts, Matched, tags: 60 + 13 passed.
- `tests/witcircle_p1_check.py` at 390 x 844 and 340 x 720: 16/16 (the mark on every call, no type before one is
  chosen, the TEST student's NEET · 11 reaches the account and every call carries it, Home stays today's JEE Home while
  NEET is off, the TEST account given back JEE · 12 as a newer change). Picture: `home_neet_kept_neet_off_340.jpg`.
- Database: 69/69 collections kept or grown (`plan/witcircle/phase1/tools/db_counts.py --check`); 3 new: `wc_types`,
  `wc_type_changes`, `wc_switch_log`.
- Both checks are in `tests/regress_all.sh`.
