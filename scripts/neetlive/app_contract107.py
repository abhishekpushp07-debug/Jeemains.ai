"""LOCAL Phase 107 G: writes memory/neetlive/NEETLIVE_APP_API_V1.md from the examples captured by tests/app_api_parity_iso107.py
(/tmp/p107/neet.json, a disposable NeetLive DB; values are TEST). Run the parity suite first, then: python scripts/neetlive/app_contract107.py"""
import json
from pathlib import Path

N = json.loads(Path('/tmp/p107/neet.json').read_text())
OUT = Path('/app/memory/neetlive/NEETLIVE_APP_API_V1.md')
HEAD = '''# NeetLive app-server API v1 (for the Witcircle app's server) · Phase 107 G (REQ-691…693)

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
| `X-JL-Surface: android \\| ios \\| web` | Optional. Recorded on sign-up, test start and submit. Any other value is ignored, and it never refuses a request. |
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
'''


def main():
    parts = [HEAD]
    for name, rec in N['rec'].items():
        ex = N['examples'].get(name)
        parts.append(f"### {rec['method']} `{rec['path']}` → {rec['status']}" + (f" ({rec.get('content_type')})" if rec.get('content_type') else ''))
        if ex is not None:
            parts.append('```json\n' + json.dumps(ex, indent=1, ensure_ascii=False, default=str)[:2500] + '\n```')
        elif rec.get('content_type'):
            parts.append(f"Binary `{rec['content_type']}`; the same bytes on repeat (proven).")
    OUT.write_text('\n'.join(parts) + '\n')
    # Phase 109 D: the owner-only download copies (Super Admin › App connection) ship inside the backend assets
    team = Path('/app/backend/assets/app_team'); team.mkdir(exist_ok=True)
    (team / OUT.name).write_text(OUT.read_text())
    (team / 'APP_TEAM_HANDOVER.md').write_text((OUT.parent / 'APP_TEAM_HANDOVER.md').read_text())
    print('CONTRACT107 written', len(N['rec']), 'paths')


if __name__ == '__main__':
    main()
