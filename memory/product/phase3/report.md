# Phase 3 report: accounts (phone + 4-digit PIN), guest mode, sign-in pop-up (10 Dec 2026)

## Built
- **Server** (`backend/features/accounts/`):
  - `security.py`: bcrypt cost 10 for the PIN and recovery code. Session tokens are 256-bit random values, stored as sha256. Codes are XXXX-XXXX with no I, O, 0 or 1.
  - `limits.py`: atomic wrong-try limits.
  - `merge.py`: the guest → account merge registry.
  - `router.py`: the routes.
  - `seed_test.py`: TEST accounts, reset by update.
  - Routes: `POST /api/account/create | signin | forgot-pin | change-pin | recovery-code | signout | delete | merge`, `GET /api/me`, `PUT /api/me/exam`, `POST /api/guest`. All are in `/api/openapi.json`.
  - Indexes: unique phone (partial, so a deleted account frees its number), unique token hash, unique limit key, unique guest-merge id.
- **App:**
  - `AccountProvider`: the guest id, the session token in secure storage (local storage on web), quiet fall-back to guest, and the exam kept in step with the account.
  - Screens: `entry` (Sign in / Create account tabs), `recovery-code`, `forgot-pin`, `change-pin`, `new-code`, `delete-account`, `privacy`.
  - Me: a guest sees "Sign in / Create account". Signed in, it shows the name, the masked number and four rows: Change PIN, New recovery code, Sign out, Delete account. Home's greeting shows the name.
  - All in Home's glass theme. Forms use react-native-keyboard-controller (KeyboardAwareScrollView), so fields stay above the keyboard.
- **Sign-in pop-up:** `SaveProgressPrompt` component plus the `useSaveProgressPrompt().onGameFinished` hook. The rule is the pure function `promptRule.ts`, unit-tested with `node --experimental-strip-types --no-warnings src/account/promptRule.test.ts` (5 checks). It gets wired into the first game in Phase 13.

## Security (CTO decisions)
- **Recovery code** instead of a number-only reset. It is shown once: at sign-up, after every reset, and after "New recovery code" (which needs the PIN). The phone never stores it.
- **Wrong-try limits:** 5 per number per 15 min, shared by sign-in, Change PIN, New code and Delete. Recovery codes have their own 5 per 15 min.
  - Per device/IP: 30 wrong tries per 15 min.
  - A try reserves its slot with one conditional `$inc` (`count < limit`), so parallel requests can't go over the limit. A right answer clears the slots.
  - The 5th wrong try already returns the lock message.
- **Same message for unknown numbers:** "Wrong mobile number or PIN", with an equal bcrypt cost, so nobody can probe which numbers have accounts.
- **Sessions:** Change PIN ends every other session; a reset ends all of them. A dead or unknown token gets 401, and the app quietly turns back into a guest.
- **Delete** `$unset`s the name, phone, PIN hash and code hash, sets `deleted_at`, and ends every session. The number becomes free again.

## Numbers
| Meter | Result |
|---|---|
| Q-24: wrong PINs counted out of 20 parallel tries | ≤5 (the test sees ≤4 answered 401 and the rest 429; at most 5 in the DB) |
| Q-25: plain PINs or codes in DB dump, logs or answers | 0 (pytest scan) |
| Q-26: merge records per guest id after repeated merges | 1 |
| Q-27: response time, p95, external through the preview URL | sign-in 166 ms (p50 149, including one bcrypt check), `/me` 113 ms |
| Q-28: layout overflow on new screens at 340 and 390, dark and light | 0 (tester iteration 9) |

## Tests
- **pytest:** 46 tests pass (Phase 1 + 2 + 3; `tests/test_phase3.py` has 10).
- **Testing agent:** iteration 9 checked every UI journey and found 3 bugs: the notes after navigation, a doubled Me in the stack after delete, and the disabled-button look. All were fixed, and iteration 10 retested 5 of 5 as passing.
- **No-old-app guard:** 0 hits. It now skips the CTO audit folder `backend/e1_tests`, which reads the reference on purpose.

## Deviations and notes
- **Names:** letters, spaces and `.'-` only, 2–30 letters, so "TEST_Ravi" is refused.
- **Forgot PIN:** a successful reset signs this phone in at once and shows the fresh code.
- **Per-IP limit:** 30 wrong tries per 15 min. The seed clears it for testers.
- **Package id** stays `com.emergent.witcards.kt2g15`, as decided.
