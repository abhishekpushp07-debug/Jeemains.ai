# Phase 103e security self-review: owner doors, uploads, storage, Witcircle feed, relays (14 Dec 2026)
Scope (REQ-592): every owner / staff door, owner uploads, file storage, the outbound Witcircle feed and the inbound relays. Sign-in and sessions were reviewed in Phase 97 (SECURITY_REVIEW_P97.md) and are not repeated. Everything below was read in code and, where marked, proven by a suite on a disposable DB [measured].

## 1. Owner doors: route scan [measured]
`tests/owner_doors_iso103.py` (disposable NEET DB, real cookie sign-in) walks every effective API route (FastAPI 0.143 keeps routers lazily; the scan uses each `_IncludedRouter`'s effective routes). It selects each route whose dependency tree holds `auth.owner` or `auth.staff`, plus every `/api/admin*` route.

| Measure | Result |
|---|---|
| owner / staff doors (method × route) | **376** (337 routes) |
| TEST student → 403 | **355 / 355** reachable doors |
| no session → 401 | **355 / 355** |
| `/api/admin*` routes without an owner / staff guard | **0** |
| owner on GET doors without path parameters | **75 checked, never 401 / 403**; 71 × 200, 4 × 404 / 422 (a required query parameter or an empty DB: question-report-group, library/export, matched/pair, levels/jee-main/classes) |
| shape-only answers | **21** doors answer the same generic reply to a student and to no session: 422 "Request fields or values do not match this operation's contract." (`data: null`, no field names) or 503 `capability_held` for everyone. No data in either. |

Bodies come from the OpenAPI schema (required fields only). The scan generator could not build a valid body for those 21 doors (patterns, multipart). FastAPI checks the request shape before the sign-in dependency runs.

- **Finding S1 (low, recorded):** shape check before sign-in on 16 write doors (generic 422). The 5 `capability_held` doors answer 503 to everyone, owner included, while the content-safety hold is on.
  - Risk: none for data. An unauthenticated caller learns only that the body shape is wrong.
  - Not changed: moving auth ahead of validation would change error bodies on every write route (byte identity).
  - Multipart upload doors parse the upload before the 403. Book uploads are chunked with declared sizes (`book_imports` 413), and the platform's ingress caps the body size.

## 2. Uploads (owner only)
- Book PDF upload (`/api/admin/books…`): chunked parts with a declared size and sha256 (413 on oversize), an owner guard on every part, and a PDF check (`validate_pdf`) before reading. Proven earlier: upload_neet_iso39, t1_upload_iso39, pdf_seal_iso39 (green in guards).
- Studio source files (`/api/studio/sets/{id}/files`): owner guard + the `SOURCE_UPLOAD` capability hold (503 for everyone while held); `rights_upload` required.
- Matched / Score 200 / Guides files: owner guard; types checked (Guides: only .md / .txt / .docx, "Sirf .md, .txt ya .docx file chalegi.").
- **No student upload door exists.**

## 3. Storage
- Objects live in Emergent object storage under `neetlive/…` (STORAGE_ROOT checked at start, Phase 34 storage_root_iso34).
- Students get pictures only through attempt-bound routes. An attempt asset needs the student's own attempt (foreign user / question → 404) and a released solution (403 before). Frozen sources are hash-checked (mismatch → 503, no crop). Proven by `test_iter135_hardening_isolated` (now green; Phase 103e B).
- Public picture CDN links are content-hash, immutable and signed (Phase 93). `delete_folder` asserts the TEST folder (Phase 38).
- **Finding S2 (info):** Emergent object storage has no delete API; removed objects are recorded in `tejas_storage_left` (Phase 38). Recorded.

## 4. Witcircle feed (outbound)
- Off by default: every feed door answers 503 `{"off": true}` without the key and the switch (proven on the preview by `switch_proof103.py`).
- When on: HMAC signature over the sorted query with a timestamp skew window, nonces kept 2 × skew (TTL), per-key rate rows (TTL 1 h) and a 30-day pull log.
- The feed carries pseudonyms only; deleted students leave it as tombstones (Phase 83 / 100). Proven: witcircle_feed_iso83 (40/40).

## 5. Inbound relays (Rank, Rapid Fire)
- Off by default (`/api/witcircle/status` → rank false, rapid_fire false on the preview). On is refused with 409 while `WITCIRCLE_SERVER_URL` / key are unset.
- When on: signed requests, a breaker, a 7-day relay log, and no PIN or phone sent. Proven: witcircle_check.sh (31/31).

## 6. Deploy check findings (Phase 103e N)
| # | Finding (deployment health check) | Decision |
|---|---|---|
| N1 | Writes from the deployed address `https://<app>.emergent.host` would get 403 `origin_denied` until FRONTEND_URL / the domain is set | **FIXED**: `same_origin_writes` (NeetLive): a write whose Origin is the request's own Host is not cross-origin. Foreign or look-alike origins are still 403; JeeLive (flag off) is unchanged. `tests/same_origin_iso103.py` 8/8 |
| N2 | Startup run-once `remove_staff_entries` deletes cohort rows | **Kept, by design**: marker-guarded, one time; deletes only peer-stat rows of STAFF accounts (iteration 194), never student data; 0 rows on a fresh DB |
| N3 | TTL indexes on `tejas_analysis`, `tejas_events`, `tejas_live_minutes` | **Kept, by design**: retention limits (PRIVACY_NOTE_P103.md). The analysis rows are a recomputable cache. No source-of-truth data (profiles, attempts, answers, scores, papers) has a TTL |
| N4 | `.gitignore` ignores `.env` files | **Kept, owner-side**: inherited since the fork; the owner's earlier deploys worked with it (the platform injects env). Committing `.env` would push secrets to GitHub |
| N5 | Unbounded `tejas_sets` scans in owner / one-time startup paths | Recorded (performance, owner-only paths, sets are hundreds not millions) |
| N6 | JeeLive one-time cleanups (`fresh_start_once`, `old_look`) would archive content on a DB with no `tejas_migrations` markers | Recorded: they are soft and reversible (Library restore), and the production DB already carries the markers from earlier deploys. Keep `tejas_migrations` in any DB move (DEPLOY_GUIDE_OWNER, PROD_CONFIG_CHECKLIST) |
| N7 | `google-auth==2.49.0.dev0` pin; dev tools in requirements.txt | Recorded: the same file installed for the owner's earlier deploys; not changed without a proven need |

## How to re-check
- `cd /app/backend && bash /root/p2/solo.sh python -u tests/owner_doors_iso103.py` → `TOTAL 7 PASS 7 FAIL 0` (report: memory/neetlive/OWNER_DOORS_P103.json)
- `… tests/same_origin_iso103.py` → `TOTAL 8 PASS 8 FAIL 0`
