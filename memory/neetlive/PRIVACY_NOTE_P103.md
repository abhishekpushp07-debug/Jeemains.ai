# NeetLive privacy note: what personal data is stored, where, and for how long (Phase 103e D, 14 Dec 2026)
Plain list for the owner (REQ-595). "Kept" means kept in MongoDB until the reason below ends. Everything is read from the code (`tejas/db.py` indexes, `account_delete.py`, `activity.py`, `feed_core.py`, `witcircle_relay.py`, `live_counters.py`).

| Personal data | Collection | Kept for |
|---|---|---|
| Student mobile number (+91…), PIN hash (never the PIN), display name, sign-up / consent / last-seen times, Test-account mark | `tejas_phone_profiles` | Until the student deletes the account. Then the 30-day job (`account_delete.DAYS = 30`) removes the number, name and PIN; the marks stay without a name |
| Sign-in sessions (user id, PIN version, expiry) | `tejas_sessions` | Until the session expires (TTL on `expires_at`) or is revoked |
| Wrong-PIN / sign-in counters (number or address hash, count) | `tejas_pin_limits`, `tejas_login_limits`, `tejas_phone_limits` | 15-minute windows, then removed (TTL) |
| Staff accounts (email, name, bcrypt password hash, role) | `tejas_users` | Until the owner removes the staff member |
| Staff sign-in audit (staff id, or a 16-hex hash of a typed unknown email; address as a 12-hex hash) | `tejas_audits` | Kept (owner audit trail) |
| Test attempts: answers, timings, visits, score, rank inputs | `tejas_attempts`, `tejas_score_versions`, `tejas_class_entries`, `tejas_cohort_entries` | Kept as the student's results; after an account delete they stay without a name |
| Saved analysis (computed from the attempt) | `tejas_analysis` | Until its `expires_at` (TTL); recomputed on demand |
| Usage events (screen opens, button taps; no phone, no PIN) | `tejas_events` | 400 days (TTL on `expires_at`, `activity.py`) |
| Live-day minute counters (counts only, no person) | `tejas_live_minutes` | 2 days (TTL) |
| AI usage counters (per user per day) | `tejas_ai_limits`, `tejas_ai_daily` | Until the day / window ends (TTL) |
| Rapid Fire one-time codes and links | `tejas_rf_codes`, `tejas_rf_links` | 60 s / one day after the website session ends (TTL) |
| Witcircle feed pull log (key id, time; pseudonyms only, no phone) | feed log (`feed_core.LOG`) | 30 days (TTL); nonces 2 × skew, rate rows 1 h |
| Witcircle relay log (no PIN, no phone) | relay log (`witcircle_relay.RLOG`) | 7 days (TTL) |
| Server logs | supervisor logs | The platform's log retention. The log scan (`scripts/neetlive/log_scan103.py`) finds 0 PINs, keys, signatures or full phone numbers |

Not stored: OTPs or SMS (there are none), card or payment data (no payments), exact location, contacts.
