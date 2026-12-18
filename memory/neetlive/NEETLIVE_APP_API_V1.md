# NeetLive app-server API v1 (for the Witcircle app's server) · Phase 107 G (REQ-691…693)

**Same API as jeelive.ai: only the address and the key change.** The paths, envelope, field names, types, status codes and cookies are the same as jeelive.ai's. This is proven by `backend/tests/app_api_parity_iso107.py`: every path below gives the same envelope / fields / types / status under the JeeLive and NeetLive profiles (APP_API_PARITY_P107.md). The values are NEET.

## Addresses
| | Address | Key |
|---|---|---|
| Staging | the preview: `https://neet-live-ai--0nm0jzod.preview.emergentagent.com`. **Not an always-on server**: it can sleep or restart, so use it for testing only | the staging app key, made by the owner on the preview (Super Admin › App connection) |
| Live | `https://neetlive.ai` (`www` points here) | the live app key, made by the owner on production. A separate database, so a staging key never works on live |

## Envelope, version
- **Every JSON answer:** `{"data": …, "error": null | {"code", "message"}, "meta": {"api_version": "1", "request_id"}}`.
- **Binary answers** (report PDF, share PNG) are not wrapped.
- **Unknown `/api/*` paths** answer FastAPI's plain `{"detail": "Not Found"}` with 404, as on jeelive.ai.

## Headers from the app's server
| Header | Meaning |
|---|---|
| `X-JL-Relay: <app key>` (or `X-JeeLive-App-Key`) | Proves the request comes from the app's server. Without it, or with a wrong key, the request is treated as an ordinary public request. |
| `X-JeeLive-Student-IP: <student's public IP>` | Trusted only with a valid key. Rate limits count this address, never the server's. |
| `X-JL-Surface: android \| ios \| web` | Optional. Recorded on sign-up, test start and submit. Any other value is ignored, and it never refuses a request. |
| no `Origin` | Server-to-server writes need no Origin. A browser Origin that isn't allowed gets 403 `origin_denied`. |

## Cookies (the student's session, kept per student by the app's server)
- **Sign-up / sign-in / refresh** set `access_token` + `refresh_token` (HttpOnly, Secure).
- `POST /api/auth/refresh` rotates them: new values are set on every refresh (proven by the parity suite).
- `POST /api/auth/logout` clears them.
- Send them back exactly as jeelive.ai's.

## Error codes
| Status | code | When |
|---|---|---|
| 401 | `http_401` | not signed in / session ended ("Sign in…") |
| 401 | `http_401` | wrong phone / PIN: the same answer for an unknown number |
| 403 | `http_403` / `origin_denied` | not allowed for this student / a cross-origin browser write |
| 404 | `http_404` | unknown paper / attempt (also "not yours") |
| 409 | `http_409` | already done in another state (e.g. a solution before submit, a duplicate sign-up) |
| 422 | `validation_error` | the body doesn't match (extra fields are refused) |
| 429 | `http_429` + `Retry-After` | rate limit; wait the given seconds |
| 503 | `capacity_busy` + `Retry-After: 2` | a busy moment; retry after 2 s (the website shows "thoda ruko") |
| 503 | `http_503` | a door that is switched off (e.g. CEO signups without `WEBSITE_CEO_TOKEN`) |

## Rate limits (NeetLive)
- **Wrong PIN:** 10 per number and 100 per student IP in 15 minutes, then a 15-minute wait.
- **Sign-ups:** 600 per student IP per 15 minutes; 5 per number.
- **Test start:** 10 a minute per student.
- **Answer batches:** 240 a minute per student.
- **Report PDF:** 5 a minute per student.

## NEET specifics
- `exam` = `"NEET UG"`.
- Every paper has 180 questions: 45 each Physics, Chemistry, Botany, Zoology.
- 4 options A–D. Marking +4 / −1 / 0, total **720**. 180 minutes.
- The series is `all-india-neet`. The jeelive.ai `all-india-jee` path shape is the same.
- `class_level` (NeetLive, additive): `11 | 12 | "dropper" | null`, in `/auth/me` and the session user. Set it with `PUT /api/profile/class-level {"class_level": 12}`.

## Data boundary (REQ-692)
- **NeetLive owns:** accounts, papers, attempts, grading, results, solutions, analysis, PDFs and the All India NEET series.
- **The app owns:** Rank, colleges, cutoffs, Quiz / Rapid Fire, Mission and Dream.
- NeetLive never computes those, and the app never grades.

## Deletion (REQ-693)
- **The only deletion path is the student's own request:** `POST /api/me/account/delete` with the PIN.
- The account closes at once and is purged after **30 days**. The owner can restore it in that window ("Wapas lao").
- There is no other delete, no bulk delete and no app-side delete.

## Optional NeetLive extra: batch answer save (not needed by the app)
- **The supported path is the same as jeelive.ai's:** `PUT /api/attempts/{id}/answers/{qid}` (one question per request, shown below).
- **NeetLive also offers** `POST /api/attempts/{id}/answers/batch`, which saves up to 200 answers in one request. It only works when the request carries **`X-NL-Batch: 1`**. Without that header, and on jeelive.ai, it answers 404.
- **Repeats are safe:** the `batch_id` is the idempotency key, so the same batch sent twice is applied once (`duplicate: true`).
- Rate limit: 240 batches a minute per student.
```http
POST /api/attempts/{id}/answers/batch
X-JL-Relay: <app key>
X-JeeLive-Student-IP: <student IP>
X-NL-Batch: 1
Content-Type: application/json

{"batch_id": "b-2f9c1e7a", "answers": [{"question_id": "<36-char question id>", "value": "B", "marked": false, "revision": 1, "request_id": "r-8d41aa02"}]}
```
```json
{"data": {"batch_id": "b-2f9c1e7a", "answers": {"<question id>": {"value": "B", "marked": false, "revision": 1}}, "applied": 1,
          "server_now": "2026-12-18T10:15:02+00:00", "deadline": "2026-12-18T13:12:40+00:00", "duplicate": false},
 "error": null, "meta": {"api_version": "1", "request_id": "…"}}
```
- The answer above is illustrative (made-up TEST values; `answers` holds each saved answer as stored). Each answer takes `question_id` (36 characters), `value` (A–D or ""), `marked`, an optional `confidence` (0–1), `revision` (≥ 1) and `request_id` (8–100 characters). Extra fields are refused with 422.

## Phase 108: the shared chapter words (NeetLive only, additive)
- **NeetLive keeps the official NMC chapter names** (82 chapters / 240 topics). Nothing is renamed.
- **Beside every official chapter name, two fields are added:** `app_chapter` (one string, your key, e.g. `"Physics|Kinematics"`) and `app_chapters` (the list, for a chapter your app splits, e.g. `["Physics|Kinematics", "Physics|Circular Motion"]`). `app_chapter` is always the first of `app_chapters`.
- **Where:** question lists (start / attempt), results, analysis and its chapter rows, `/api/my/chapters`, the chapter-test catalogue (`/api/chapter-exams`, `/api/my/chapter-exams`) when a title is an official chapter, and Witcircle feed v1 records that name a chapter. The fields sit on the same object as the chapter name (`chapter`, `topic`, `name` or `title`).
- **Split chapters:** where a record names a topic too, `app_chapter` follows the topic (Equilibrium + "Ionic equilibrium" → `Chemistry|Ionic Equilibrium`).
- **Experimental Skills (Phase 109, your full table in APP_TEAM_REPLY_P108.md section 3):** per question, by its experiment; the 11 rules are listed in `chapter_crosswalk_v1.json` (first match wins: the experiment before the instrument). Anything not matched → `app_chapter: null`, `app_chapters: []` (no Quiz rather than a wrong one).
- **The mapping files** (version 1): `backend/assets/exams/app_chapters_v1.json` (your 84 chapters, copied) and `backend/assets/exams/chapter_crosswalk_v1.json` (version 1.1: 82 official chapters → aliases, topic-level mapping for the 6 split chapters, and the 11 Experimental Skills rules). jeelive.ai answers carry none of this.

## Phase 108: the real Rank API (NeetLive only, a relay to your app server)
- **Paths (same as yours):** `GET /api/rank/neet`, `POST /api/rank/neet/estimate`, `GET /api/rank/x/neet/meta`, `POST /api/rank/x/neet/{predict, estimate, college, branch, compare}`. Any other `/api/rank/x/neet/*` path is 404.
- **NeetLive sends your server:** `X-WC-Build: 1`, `X-WC-Type: neet.12` (or `neet.11` when the signed-in student's `class_level` is 11; signed out = `neet.12`), `X-JL-Relay` **only if** a key is set on our side (Phase 109: Rank needs no key). No student cookies are forwarded.
- **Answers are passed through exactly as your server typed them** (AIR, state rank, UT rank, credits). NeetLive never computes a rank.
- **Cache:** the two GET tables are held in NeetLive's memory for at most 5 minutes; POST answers are never stored.
- **College tools (`/api/rank/x/neet/*`):** any 4xx from your server (e.g. today's 422 on the live host) becomes our own 423 "Jaldi aa raha hai.": your text never reaches students. The tables and marks→AIR keep working.
- **A 423 (SOON) on the tables** reaches the page as 423 with your words and `Retry-After`. A 5xx or no answer is retried **once**, then the page gets a calm 503. A 401 / 403 on the tables becomes a calm 503: a student is never signed out because of it.
- **Addresses:** live `https://jeelive-mobile.emergent.host`; your testing address is set only in our preview's test slot, never for students.
- **Off states:** address unset, or the owner's Rank switch Off → calm 503 and no request to your server. The website asks the Rank API only while the owner's Rank switch is On (`GET /api/witcircle/status` → `rank`), and shows nothing new until your server answers.

## Paths in the brief that jeelive.ai doesn't have either (REQ-679): questions for the app team
| Brief says | jeelive.ai | Use instead | Question |
|---|---|---|---|
| `GET /api/meta` | 404 | `GET /api/health` (service, version, status) + `meta.api_version` in every answer | Which fields did you want from `/meta`? |
| `GET /api/catalogue` | 404 | `GET /api/catalog/exams` (signed in) and `GET /api/catalog/exams/{slug}` | Did you mean `/api/catalog/exams`? |
| `/profile` (GET) | no GET `/api/profile` | `GET /api/auth/me` (account) + `GET /api/profile/rank-details` (Meri details); writes `PUT /api/profile/display-name`, `PUT /api/profile/class-level` | OK to read the account from `/auth/me`? |
| class 11 / 12 / dropper | no student class field | `class_level` (above, NeetLive-additive) | Which name does your server send, and when (sign-up or later)? |

## Live jeelive.ai cross-check (18 Dec, 7 public GETs, 1 per second, no sign-in)
- `/api/health` 200 envelope; `/api/auth/session` 200 `{user}`; `/api/series/all-india-jee` 200; `/api/catalog/exams` 401; `/api/meta` 404 `{detail}`; `/api/catalogue` 404 `{detail}`; `/api/ceo/signups` 503.
- These are the same statuses and envelopes as this codebase's JeeLive profile.
- This codebase's series answer carries a few more fields (`coming_soon`, `placeholder_dates`, `shown`, `words`), and its health answer adds `storage_root_ok`. Both are additive.

## Every request and answer (captured on a disposable NeetLive DB; TEST values, lists cut to one item)

### POST `/api/auth/phone/signup` → 200
```json
{
 "data": {
  "id": "a196fd22-7b32-49ff-8392-aa6e7b24f7ed",
  "name": "Learner",
  "phone": "+919174468685",
  "role": "student",
  "exam": "NEET UG",
  "access_type": "unverified_phone",
  "pin_configured": true,
  "display_name": null,
  "analytics": true,
  "class_level": null
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "cbf8f005-f349-458d-8c6c-94b3751a50b1"
 }
}
```
### GET `/api/auth/session` → 200
```json
{
 "data": {
  "user": {
   "id": "a196fd22-7b32-49ff-8392-aa6e7b24f7ed",
   "name": "Learner",
   "phone": "+919174468685",
   "role": "student",
   "exam": "NEET UG",
   "access_type": "unverified_phone",
   "pin_configured": true,
   "display_name": null,
   "analytics": true,
   "class_level": null
  }
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "7a44079f-4535-4e7d-9225-4c160d11fae0"
 }
}
```
### GET `/api/auth/me` → 200
```json
{
 "data": {
  "id": "a196fd22-7b32-49ff-8392-aa6e7b24f7ed",
  "name": "Learner",
  "phone": "+919174468685",
  "role": "student",
  "exam": "NEET UG",
  "access_type": "unverified_phone",
  "pin_configured": true,
  "display_name": null,
  "analytics": true,
  "class_level": null
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "8b0e5942-b489-4af1-982b-f2c9c52ce7d2"
 }
}
```
### POST `/api/auth/logout` → 200
```json
{
 "data": {
  "ok": true
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "e7393549-e780-42e2-8fb9-8eea67f7f310"
 }
}
```
### POST `/api/auth/phone` → 200
```json
{
 "data": {
  "id": "a196fd22-7b32-49ff-8392-aa6e7b24f7ed",
  "name": "Learner",
  "phone": "+919174468685",
  "role": "student",
  "exam": "NEET UG",
  "access_type": "unverified_phone",
  "pin_configured": true,
  "display_name": null,
  "analytics": true,
  "class_level": null
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "9ea8ed94-95dc-4655-bfb5-880f30ded226"
 }
}
```
### POST `/api/auth/refresh` → 200
```json
{
 "data": {
  "id": "a196fd22-7b32-49ff-8392-aa6e7b24f7ed",
  "name": "Learner",
  "phone": "+919174468685",
  "role": "student",
  "exam": "NEET UG",
  "access_type": "unverified_phone",
  "pin_configured": true,
  "display_name": null,
  "analytics": true,
  "class_level": null
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "c27241f3-0a14-43bb-95ae-96088fd3efd7"
 }
}
```
### PUT `/api/profile/display-name` → 200
```json
{
 "data": {
  "display_name": "TEST Aarav"
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "382929ca-c68e-444e-b0d6-93d4026cd5ee"
 }
}
```
### GET `/api/profile/rank-details` → 200
```json
{
 "data": {
  "rank_details": null,
  "at": 0
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "4a9f8b67-dd75-4045-abb7-7c7643ab337c"
 }
}
```
### GET `/api/catalog/exams` → 200
```json
{
 "data": {
  "items": [
   {
    "slug": "neet-ug",
    "key": "NEET UG",
    "name": "NEET UG",
    "short": "NEET",
    "subjects": [
     "Physics",
     "… 3 more"
    ],
    "color": "neet-ug",
    "builtin": true,
    "shown": true,
    "order": 1
   }
  ]
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "5133b8bc-d0d6-4b51-9320-11df67585edf"
 }
}
```
### GET `/api/catalog/exams/{slug}` → 200
```json
{
 "data": {
  "slug": "neet-ug",
  "key": "NEET UG",
  "name": "NEET UG",
  "short": "NEET",
  "subjects": [
   "Physics",
   "… 3 more"
  ],
  "color": "neet-ug",
  "builtin": true,
  "shown": true,
  "order": 1,
  "sections": []
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "b267dc1e-f711-49e7-a07b-18da297a5b7b"
 }
}
```
### GET `/api/sets/{id}` → 200
```json
{
 "data": {
  "id": "TEST_S173_p107_bf5d05",
  "exam": "NEET UG",
  "year": null,
  "status": "published",
  "rules": {
   "minutes": 10,
   "correct": 4,
   "wrong": -1,
   "skipped": 0,
   "navigation": "free",
   "numeric_policy": "integer_exact",
   "solution_release": "after_submit"
  },
  "version": 1,
  "attribution": null,
  "created_at": 1797580782.5546572,
  "test_kind": null,
  "full_length": null,
  "mock_number": null,
  "series_id": null,
  "series_date": null,
  "series_window": null,
  "pyq_year": null,
  "chapter_book_id": null,
  "chapter_number": null,
  "chapter_subject": null,
  "solution_kind": null,
  "start_at": null,
  "end_at": null,
  "live_enabled": null,
  "catalog_section_id": null,
  "title": "TEST_p107",
  "source": "NEET UG",
  "…": "6 more fields"
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "ddd78109-8036-4969-a90a-76bfdeead22f"
 }
}
```
### POST `/api/sets/{id}/preflight` → 200
```json
{
 "data": {
  "ok": true,
  "message": "Connection checked. No attempt or timer has started.",
  "server_now": 1797580783.857
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "28a70663-bd26-4d31-ac00-4d5cdbf6f97e"
 }
}
```
### POST `/api/sets/{id}/start` → 200
```json
{
 "data": {
  "id": "48abbbdb-f972-4c75-967c-11949feba3d2",
  "set_id": "TEST_S173_p107_bf5d05",
  "title": "TEST_p107",
  "exam": "NEET UG",
  "mode": "practice",
  "version": 1,
  "rules": {
   "minutes": 10,
   "correct": 4,
   "wrong": -1,
   "skipped": 0,
   "navigation": "free",
   "numeric_policy": "integer_exact",
   "solution_release": "after_submit"
  },
  "started_at": 1797580783.864,
  "deadline": 1797581383.864,
  "status": "active",
  "answers": {},
  "submitted_at": null,
  "receipt": null,
  "reason": null,
  "summary": null,
  "profile": {
   "id": "18564abf61e69ddd4699faee63fe5c5c9920c96e7b8bed235ccafcf7208cad4a",
   "schema_version": 1,
   "exam": "NEET UG",
   "year": "",
   "mode": "practice",
   "release_status": "custom_practice_not_official",
   "sections": [
    {
     "name": "A",
     "count": 3,
     "types": {
      "mcq": 3,
      "integer": 0
     }
    }
   ],
   "duration_minutes": 10,
   "scoring": {
    "correct": 4,
    "wrong": -1,
    "skipped": 0
   },
   "navigation": "free",
   "numeric_policy": "integer_exact",
   "solution_release": "after_submit",
   "question_types": [
    "mcq"
   ],
   "source_evidence": {
    "kind": "owner_supplied",
    "description": "",
    "official_bulletin_url": null,
    "official_retrieved_at": null,
    "official_reviewer": null,
    "official_checksum": null,
    "disputed_fields": [],
    "approval_state": "not_an_official_profile"
   }
  },
  "visited": [],
  "test_kind": "practice",
  "bonus_unlocked_at": null,
  "series_id": null,
  "series_date": null,
  "ready_until": null,
  "competition_end": null,
  "confidence_observations": {},
  "confidence_changed_questions": [],
  "…": "4 more fields"
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "8a7462a6-fe9f-4cd8-9bb1-491cb0fa91f3"
 }
}
```
### GET `/api/attempts/{id}` → 200
```json
{
 "data": {
  "id": "48abbbdb-f972-4c75-967c-11949feba3d2",
  "set_id": "TEST_S173_p107_bf5d05",
  "title": "TEST_p107",
  "exam": "NEET UG",
  "mode": "practice",
  "version": 1,
  "rules": {
   "minutes": 10,
   "correct": 4,
   "wrong": -1,
   "skipped": 0,
   "navigation": "free",
   "numeric_policy": "integer_exact",
   "solution_release": "after_submit"
  },
  "started_at": 1797580783.864,
  "deadline": 1797581383.864,
  "status": "active",
  "answers": {},
  "submitted_at": null,
  "receipt": null,
  "reason": null,
  "summary": null,
  "profile": {
   "id": "18564abf61e69ddd4699faee63fe5c5c9920c96e7b8bed235ccafcf7208cad4a",
   "schema_version": 1,
   "exam": "NEET UG",
   "year": "",
   "mode": "practice",
   "release_status": "custom_practice_not_official",
   "sections": [
    {
     "name": "A",
     "count": 3,
     "types": {
      "mcq": 3,
      "integer": 0
     }
    }
   ],
   "duration_minutes": 10,
   "scoring": {
    "correct": 4,
    "wrong": -1,
    "skipped": 0
   },
   "navigation": "free",
   "numeric_policy": "integer_exact",
   "solution_release": "after_submit",
   "question_types": [
    "mcq"
   ],
   "source_evidence": {
    "kind": "owner_supplied",
    "description": "",
    "official_bulletin_url": null,
    "official_retrieved_at": null,
    "official_reviewer": null,
    "official_checksum": null,
    "disputed_fields": [],
    "approval_state": "not_an_official_profile"
   }
  },
  "visited": [],
  "test_kind": "practice",
  "bonus_unlocked_at": null,
  "series_id": null,
  "series_date": null,
  "ready_until": null,
  "competition_end": null,
  "confidence_observations": {},
  "confidence_changed_questions": [],
  "…": "4 more fields"
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "f33fd905-1d0d-41b7-99c2-d32a93ba05aa"
 }
}
```
### GET `/api/attempts` → 200
```json
{
 "data": {
  "items": [
   {
    "id": "48abbbdb-f972-4c75-967c-11949feba3d2",
    "set_id": "TEST_S173_p107_bf5d05",
    "title": "TEST_p107",
    "exam": "NEET UG",
    "version": 1,
    "rules": {
     "minutes": 10,
     "correct": 4,
     "wrong": -1,
     "skipped": 0,
     "navigation": "free",
     "numeric_policy": "integer_exact",
     "solution_release": "after_submit"
    },
    "profile": {
     "id": "18564abf61e69ddd4699faee63fe5c5c9920c96e7b8bed235ccafcf7208cad4a",
     "schema_version": 1,
     "exam": "NEET UG",
     "year": "",
     "mode": "practice",
     "release_status": "custom_practice_not_official",
     "sections": [
      {
       "name": "A",
       "count": 3,
       "types": {
        "mcq": 3,
        "integer": 0
       }
      }
     ],
     "duration_minutes": 10,
     "scoring": {
      "correct": 4,
      "wrong": -1,
      "skipped": 0
     },
     "navigation": "free",
     "numeric_policy": "integer_exact",
     "solution_release": "after_submit",
     "question_types": [
      "mcq"
     ],
     "source_evidence": {
      "kind": "owner_supplied",
      "description": "",
      "official_bulletin_url": null,
      "official_retrieved_at": null,
      "official_reviewer": null,
      "official_checksum": null,
      "disputed_fields": [],
      "approval_state": "not_an_official_profile"
     }
    },
    "mode": "practice",
    "status": "active",
    "started_at": 1797580783.864,
    "deadline": 1797581383.864,
    "count": 3,
    "server_now": 1797580783.901
   }
  ],
  "page": 1
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "977cd480-ea3f-47ce-9f5f-fb1b00b4ef6a"
 }
}
```
### GET `/api/attempts/{id}/status` → 200
```json
{
 "data": {
  "id": "48abbbdb-f972-4c75-967c-11949feba3d2",
  "status": "active",
  "deadline": 1797581383.864,
  "server_now": 1797580783.904,
  "receipt": null,
  "submitted_at": null,
  "grading_status": null,
  "sealed_seq": null,
  "solution_open": null
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "b17bc286-1a01-43f3-b14c-41f8580bccc1"
 }
}
```
### PUT `/api/attempts/{id}/answers/{qid}` → 200
```json
{
 "data": {
  "accepted": {
   "value": "A",
   "marked": false,
   "confidence": null,
   "revision": 1,
   "request_id": "r107-7dcf26dbe673",
   "normalized_value": "A",
   "accepted_at": 1797580783.911,
   "server_seq": 1
  },
  "server_now": 1797580783.911,
  "current_revision": 1,
  "duplicate": false,
  "command_state": "applied",
  "deadline": 1797581383.864
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "6eda5d54-38bc-456e-905b-8d131ee8b6b0"
 }
}
```
### POST `/api/attempts/{id}/answers/batch` → 404
```json
{
 "data": null,
 "error": {
  "code": "http_404",
  "message": "Not found."
 },
 "meta": {
  "api_version": "1",
  "request_id": "2f1a4957-3072-4f5f-8781-2abe3e05cb63"
 }
}
```
### POST `/api/attempts/{id}/submit` → 202
```json
{
 "data": {
  "id": "48abbbdb-f972-4c75-967c-11949feba3d2",
  "receipt": "48abbbdb-f972-4c75-967c-11949feba3d2",
  "status": "completed",
  "submitted_at": 1797580783.923,
  "sealed_seq": 1,
  "grading_status": "queued",
  "command_state": "applied"
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "65b92ba2-a226-488c-b425-779ee286bcc0"
 }
}
```
### GET `/api/attempts/{id}/results` → 200
```json
{
 "data": {
  "id": "48abbbdb-f972-4c75-967c-11949feba3d2",
  "set_id": "TEST_S173_p107_bf5d05",
  "title": "TEST_p107",
  "exam": "NEET UG",
  "mode": "practice",
  "version": 1,
  "rules": {
   "minutes": 10,
   "correct": 4,
   "wrong": -1,
   "skipped": 0,
   "navigation": "free",
   "numeric_policy": "integer_exact",
   "solution_release": "after_submit"
  },
  "started_at": 1797580783.864,
  "deadline": 1797581383.864,
  "status": "completed",
  "answers": {
   "ee6efc60-7d76-4a91-b9d5-1b9e314e8360": {
    "value": "A",
    "marked": false,
    "revision": 1,
    "request_id": "r107-7dcf26dbe673",
    "normalized_value": "A",
    "accepted_at": 1797580783.911,
    "server_seq": 1
   }
  },
  "submitted_at": 1797580783.923,
  "receipt": "48abbbdb-f972-4c75-967c-11949feba3d2",
  "reason": "submitted",
  "summary": {
   "score": 4,
   "score_exact": "4",
   "maximum": 12,
   "maximum_exact": "12",
   "percentage": 33.33,
   "correct": 1,
   "incorrect": 0,
   "skipped": 2,
   "dropped": 0,
   "bonus": 0,
   "attempted": 1,
   "eligible_count": 3,
   "attempt_rate": 33.3,
   "accuracy": 100.0,
   "penalties": 0,
   "total_seconds": 0,
   "subjects": {
    "Physics": {
     "count": 3,
     "correct": 1,
     "attempted": 1,
     "score": 4,
     "maximum": 12,
     "score_exact": "4",
     "maximum_exact": "12"
    }
   },
   "topics": {
    "Unlabelled": {
     "count": 3,
     "correct": 1,
     "attempted": 1,
     "score": 4,
     "maximum": 12,
     "score_exact": "4",
     "maximum_exact": "12"
    }
   }
  },
  "profile": {
   "id": "18564abf61e69ddd4699faee63fe5c5c9920c96e7b8bed235ccafcf7208cad4a",
   "schema_version": 1,
   "exam": "NEET UG",
   "year": "",
   "mode": "practice",
   "release_status": "custom_practice_not_official",
   "sections": [
    {
     "name": "A",
     "count": 3,
     "types": {
      "mcq": 3,
      "integer": 0
     }
    }
   ],
   "duration_minutes": 10,
   "scoring": {
    "correct": 4,
    "wrong": -1,
    "skipped": 0
   },
   "navigation": "free",
   "numeric_policy": "integer_exact",
   "solution_release": "after_submit",
   "question_types": [
    "mcq"
   ],
   "source_evidence": {
    "kind": "owner_supplied",
    "description": "",
    "official_bulletin_url": null,
    "official_retrieved_at": null,
    "official_reviewer": null,
    "official_checksum": null,
    "disputed_fields": [],
    "approval_state": "not_an_official_profile"
   }
  },
  "visited": [
   "ee6efc60-7d76-4a91-b9d5-1b9e314e8360"
  ],

```
### GET `/api/attempts/{id}/analysis` → 200
```json
{
 "data": {
  "analysis_version": 4,
  "rules_version": 2,
  "attempt_id": "48abbbdb-f972-4c75-967c-11949feba3d2",
  "title": "TEST_p107",
  "exam": "NEET UG",
  "mode": "practice",
  "score_version": "original",
  "submitted_at": 1797580783.923,
  "student": {
   "name": "TEST Aarav"
  },
  "rules": {
   "par": {
    "min_solvers": 30,
    "floor": 30,
    "ceiling_x_average": 2,
    "type_factor": {
     "mcq": 0.85,
     "integer": 1.35
    },
    "share_of_duration": 0.9
   },
   "quality": {
    "perfect_x": 1.25,
    "wasted_x": 0.5,
    "gap_x": 1.5,
    "confused_x": 0.5
   },
   "difficulty": {
    "min_attempted": 50,
    "early_attempted": 10,
    "easy": 65,
    "tough": 35
   },
   "extra": {
    "lucky_x": 0.25,
    "last_share": 0.2,
    "last_min": 5
   },
   "potential": {
    "guard_solved_below": 25
   },
   "compare": {
    "min_finishers": 10
   }
  },
  "paper": {
   "count": 3,
   "minutes": 10,
   "duration": 600,
   "block": 900,
   "not_opened_bonus": 0,
   "marks": {
    "correct": 4,
    "wrong": -1
   }
  },
  "time_data": false,
  "copy": {
   "tags": {
    "perfect": [
     "Perfect",
     "… 1 more"
    ],
    "slow_correct": [
     "Slow-correct",
     "… 1 more"
    ],
    "wasted": [
     "Careless galti",
     "… 1 more"
    ],
    "concept_gap": [
     "Concept gap",
     "… 1 more"
    ],
    "costly_overtime": [
     "Mehnga overtime",
     "… 1 more"
    ],
    "confused": [
     "Confused",
     "… 1 more"
    ],
    "smart_skip": [
     "Smart skip",
     "… 1 more"
    ],
    "not_seen": [
     "Dekha hi nahi",
     "… 1 more"
    ],
    "no_score": [
     "Score se bahar",
     "… 1 more"
    ]
   },
   "levels": {
    "easy": "Easy",
    "moderate": "Moderate",
    "tough": "Tough",
    "unrated": "Not rated"
   },
   "time_label": "Time = sawaal screen par kitni der khula raha (time on screen).",
   "level_sources": {
    "students": "students ke result se",
    "early": "shuruaati result se",
    "paper": "paper ke tag se",
    "none": "abhi Not rated"
   }
  },
  "class": {
   "state": "preparing",
   "min_finishers": 10
  },
  "overview": {
   "score": 4,
   "maximum": 12,
   "percentage": 33.33,
   "attempted": 1,
   "correct": 1,
   "incorrect": 0,
   "skipped": 2,
   "accuracy": 100.0,
   "time_used": 0,
   "time_on_screen": null,
   "subjects": [
    {
     "name": "Physics",
     "count": 3,
     "maximum": 12,
     "score": 4,
     "correct": 1,
     "incorrect": 0,
     "skipped": 2,
     "time": nul
```
### GET `/api/attempts/{id}/analysis/questions` → 200
```json
{
 "data": {
  "filter": "all",
  "total": 3,
  "time_data": false,
  "items": [
   {
    "id": "ee6efc60-7d76-4a91-b9d5-1b9e314e8360",
    "number": 1,
    "subject": "Physics",
    "topic": "",
    "type": "mcq",
    "difficulty": "unrated",
    "difficulty_source": "none",
    "response": "A",
    "answer": "A",
    "outcome": "correct",
    "marks": 4,
    "pos": 4,
    "neg": -1,
    "time": null,
    "par": 180,
    "par_source": "standard",
    "par_n": 0,
    "tag": null,
    "marked": false,
    "seen": true,
    "at": 0,
    "look": null,
    "changed": null,
    "visits": null,
    "class": null
   },
   "… 2 more"
  ]
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "9bbc3979-5890-4114-8a47-e5bfd17ef032"
 }
}
```
### GET `/api/attempts/{id}/solution` → 200
```json
{
 "data": {
  "solution": {
   "offered": true,
   "reason": "",
   "server_now": 1797580784.085,
   "version": 0,
   "per_question_seconds": 600,
   "total_seconds": 17400,
   "total_left": 17400,
   "open": null,
   "questions": {
    "ee6efc60-7d76-4a91-b9d5-1b9e314e8360": {
     "has": true,
     "locked": false,
     "seconds_used": 0,
     "time_over": false
    },
    "db767396-0641-4116-ac3a-25f5c901b423": {
     "has": true,
     "locked": false,
     "seconds_used": 0,
     "time_over": false
    },
    "c3103f16-e276-41d2-9fa4-96faf048b13c": {
     "has": true,
     "locked": false,
     "seconds_used": 0,
     "time_over": false
    }
   }
  },
  "status": "completed",
  "deadline": 1797581383.864,
  "server_now": 1797580784.085
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "2f5aff6b-13dc-4a82-ac0f-6af3dc0b72d4"
 }
}
```
### GET `/api/attempts/{id}/solution/{qid}` → 409
```json
{
 "data": null,
 "error": {
  "code": "submitted",
  "message": "Paper submit ho chuka hai. Solution result mein milega.",
  "deadline": 1797581383.864,
  "server_now": 1797580784.09
 },
 "meta": {
  "api_version": "1",
  "request_id": "ecf92a53-b25c-46f6-b2e1-efa21071e854"
 }
}
```
### GET `/api/attempts/{id}/leaderboard` → 200
```json
{
 "data": {
  "state": "ready",
  "n": 1,
  "title": "TEST_p107",
  "rows": [
   {
    "rank": 1,
    "name": "TEST Aarav",
    "named": true,
    "handle": "cb025813f5d1d67b",
    "score": 4,
    "attempted": 1,
    "accuracy": 100.0,
    "time": 0,
    "is_you": true
   }
  ],
  "around": [
   {
    "rank": 1,
    "name": "TEST Aarav",
    "named": true,
    "handle": "cb025813f5d1d67b",
    "score": 4,
    "attempted": 1,
    "accuracy": 100.0,
    "time": 0,
    "is_you": true
   }
  ],
  "found": [],
  "query": "",
  "you": {
   "rank": 1,
   "name": "TEST Aarav",
   "named": true,
   "handle": "cb025813f5d1d67b",
   "score": 4,
   "attempted": 1,
   "accuracy": 100.0,
   "time": 0,
   "is_you": true
  },
  "min_finishers": 10
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "0e22fa40-bc5f-4e4a-a7a2-23a56c0b7d32"
 }
}
```
### GET `/api/attempts/{id}/series-rank` → 200
```json
{
 "data": {
  "state": "unavailable",
  "release_at": null,
  "rank": null,
  "total": null,
  "top_percent": null,
  "score": null,
  "note": "Rank among every live attempt of this paper on its day. Equal scores share a …"
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "8d9c30e5-366a-46f0-b866-925203d77e66"
 }
}
```
### PUT `/api/attempts/{id}/learnings` → 200
```json
{
 "data": {
  "items": [
   "Easy sawaal pehle"
  ]
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "48b4b9cf-1e67-485f-b255-bad90648ab24"
 }
}
```
### GET `/api/attempts/{id}/analysis/report.pdf` → 200 (application/pdf)
Binary `application/pdf`; the same bytes on repeat (proven).
### GET `/api/attempts/{id}/analysis/share.png` → 200 (image/png)
Binary `image/png`; the same bytes on repeat (proven).
### GET `/api/my/tests` → 200
```json
{
 "data": {
  "items": [],
  "total": 0,
  "page": 1,
  "pages": 1,
  "counts": {
   "progress": 0,
   "completed": 1,
   "saved": 0
  },
  "kind_counts": {
   "all": 0
  },
  "server_now": 1797580784.376
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "3199f830-b45f-49ca-8688-5550dfe2471c"
 }
}
```
### GET `/api/my/chapters` → 200
```json
{
 "data": {
  "papers": 1,
  "waiting": 0,
  "chapters": [],
  "subjects": [
   {
    "subject": "Physics",
    "chapter": "",
    "papers": 1,
    "total": 3,
    "correct": 1,
    "wrong": 0,
    "skipped": 2,
    "lost": 8.0,
    "sahi": 33,
    "accuracy": 100,
    "trend": null
   }
  ],
  "untagged": 3
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "9ee89031-af38-492d-a3ea-c2be1fda40a0"
 }
}
```
### GET `/api/my/misfire` → 200
```json
{
 "data": {
  "items": [
   {
    "attempt_id": "48abbbdb-f972-4c75-967c-11949feba3d2",
    "question_id": "db767396-0641-4116-ac3a-25f5c901b423",
    "title": "TEST_p107",
    "exam": "NEET UG",
    "subject": "Physics",
    "chapter": "",
    "number": 2,
    "outcome": "skipped",
    "lost": 4.0,
    "your_answer": "",
    "type": "mcq",
    "question": {
     "id": "db767396-0641-4116-ac3a-25f5c901b423",
     "number": 2,
     "subject": "Physics",
     "section": "A",
     "type": "mcq",
     "text": "p107 q1",
     "options": {
      "A": "a",
      "B": "b",
      "C": "c",
      "D": "d"
     },
     "topic": null,
     "render_mode": null,
     "solution_kind": null,
     "accessible_text": null,
     "bonus": null,
     "typed_options": null,
     "asset_count": 0
    },
    "solution_count": 0,
    "status": "open",
    "tries": 0,
    "last_correct": null,
    "at": 1797580783.923,
    "kind": "practice",
    "id": "48abbbdb-f972-4c75-967c-11949feba3d2:db767396-0641-4116-ac3a-25f5c901b423"
   },
   "… 1 more"
  ],
  "total": 2,
  "page": 1,
  "pages": 1,
  "waiting": 0,
  "kinds": [
   {
    "kind": "practice",
    "count": 2
   }
  ],
  "chapters": []
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "06972ff7-1f99-4cfc-8413-555b3ee644c9"
 }
}
```
### GET `/api/my/misfire/summary` → 200
```json
{
 "data": {
  "open": 2,
  "fixed": 0,
  "subjects": [
   {
    "name": "Physics",
    "open": 2,
    "fixed": 0
   }
  ],
  "waiting": 0
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "48cf435a-c877-4bec-9b81-b62cce3903df"
 }
}
```
### GET `/api/my/misfire/mocks` → 200
```json
{
 "data": {
  "items": [],
  "page": 1,
  "pages": 1,
  "total": 0
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "726d837a-64e2-42fa-9667-0063cd5466b4"
 }
}
```
### GET `/api/series` → 200
```json
{
 "data": {
  "items": []
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "0f350cbb-9538-4135-b0e6-9586fd6701c1"
 }
}
```
### GET `/api/series/all-india-{exam}` → 200
```json
{
 "data": {
  "id": "all-india-neet-2026-27",
  "title": "All India NEET Test Series",
  "first_date": "2027-02-01",
  "last_date": "2027-03-22",
  "total": 50,
  "timezone": "Asia/Kolkata",
  "server_now": 1797580784.425,
  "words": {
   "days": 50,
   "dates": "1 Feb – 22 Mar 2027 (dates to be confirmed)",
   "start": "1 February 2027",
   "start_short": "1 Feb",
   "dates_short": "1 Feb – 22 Mar",
   "placeholder": true
  },
  "today": "2026-12-18",
  "slots": [
   {
    "day": 1,
    "date": "2027-02-01",
    "opens_at": 1801420260.0,
    "last_start_at": 1801495740.0,
    "closes_at": 1801506540.0,
    "archive_at": 1801506600.0,
    "state": "upcoming",
    "early": false,
    "ready": false,
    "set_id": null,
    "title": "All India NEET · Test 01",
    "can_start": false
   },
   "… 49 more"
  ],
  "today_slot": null,
  "shown": false,
  "coming_soon": true,
  "placeholder_dates": true
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "81e51ac8-b6f9-4576-bc67-9b7047ff4d06"
 }
}
```
### GET `/api/series/all-india-{exam}/history` → 200
```json
{
 "data": {
  "items": [],
  "page": 1,
  "total": 0,
  "latest_result_id": null
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "4b8abe5c-9a1c-4700-99d5-372aca0778a2"
 }
}
```
### GET `/api/series/all-india-{exam}/streak` → 200
```json
{
 "data": {
  "user_id": "a196fd22-7b32-49ff-8392-aa6e7b24f7ed",
  "series_id": "all-india-neet-2026-27",
  "server_now": 1797580784.4364674,
  "timezone": "Asia/Kolkata",
  "first_date": "2027-02-01",
  "last_date": "2027-03-22",
  "today": "2026-12-18",
  "stage": "prelaunch",
  "total_days": 50,
  "completed_count": 0,
  "current_streak": 0,
  "best_streak": 0,
  "today_state": null,
  "days": [
   {
    "day": 1,
    "date": "2027-02-01",
    "state": "upcoming",
    "attempt_id": null
   },
   "… 49 more"
  ],
  "milestones": [
   {
    "days": 7,
    "title": "Bronze",
    "subtitle": "First week",
    "earned": false,
    "earned_date": null
   },
   "… 4 more"
  ],
  "next_milestone": {
   "days": 7,
   "title": "Bronze",
   "subtitle": "First week",
   "earned": false,
   "earned_date": null
  },
  "next_refresh_at": 1797618600.0,
  "policy": "One finalized live test on its scheduled India-time day earns one day, regard…"
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "fde1b340-be2d-4de9-97a3-8c83adebdfcd"
 }
}
```
### GET `/api/series/all-india-{exam}/leaderboard` → 200
```json
{
 "data": {
  "state": "none",
  "n": 0,
  "days_counted": 0,
  "maximum": 0,
  "rows": [],
  "around": [],
  "found": [],
  "query": "",
  "you": null,
  "release_at": null
 },
 "error": null,
 "meta": {
  "api_version": "1",
  "request_id": "d4895a82-a3a2-46cf-acf7-183486746111"
 }
}
```
### GET `/api/meta` → 404
```json
{
 "detail": "Not Found"
}
```
### GET `/api/catalogue` → 404
```json
{
 "detail": "Not Found"
}
```
### GET `/api/ceo/signups` → 200
