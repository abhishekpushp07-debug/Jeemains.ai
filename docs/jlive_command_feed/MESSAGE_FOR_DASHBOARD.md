# From the JeeLive website to JLive Command (reply to your three asks)

**1. Contacts (0 today).** The website keeps student-chosen contacts in one place only, and `/contacts` and `/students/{id}` already
serve them with the same fields (name, phone, shared_at, shared_by, already_student). 0 is the true count: the website's contact picker
works only in Chrome on Android phones, and no student has used it yet. Contacts of a deleted account are now left out. If the app adds
a picker, it sends what the student picks to the same place (see the app note), and it shows up in your feed at once. Registrations rows
now also carry each student's shared numbers (`contacts_shared`).

**2. Signup channel "other".** Fixed on the server: a signup from the app's server (its `APP_SERVER_KEY` in `X-JL-Relay`) or from the
phone's own Android HTTP client is recorded as `app`, shown as `android` in the new feed. A server call without the key, or with a wrong
one, stays `unknown`, so the app's server must send its key. This starts with the next publish. The 148 older
"other" accounts stay as they are (`unknown`): nothing is guessed.

**3. The new routes.** `contract_version: jeelive.ceo.execution.v1`, same `X-CEO-Key`. Exact list, rules and meanings: `CONTRACT.md`.
One sample answer per route and status (no keys, no real phones): `samples/samples.json`.

- aits/runs → `GET /api/ceo/v1/aits/runs`
- participants → `GET /api/ceo/v1/aits/runs/{date}/participants` (+ `POST .../participants/search`, `GET /aits/runs/{date}/summary`)
- attempts detail → `GET /api/ceo/v1/attempts/{id}?part=summary|chapters|review|analysis`
- report-state → `GET /api/ceo/v1/attempts/{id}/report-state` (+ `POST .../report-prepare`)
- report-content → `GET /api/ceo/v1/attempts/{id}/report-content`
- registrations → `GET /api/ceo/v1/registrations` (+ `POST /registrations/search`, `GET /registrations/daily`)
- mocks/recent → `GET /api/ceo/v1/mocks/recent` (+ `GET /mocks/kinds`)
- also `GET /api/ceo/v1/feed/health` and `GET /api/ceo/v1/practice`

Coverage starts: AITS 2026-12-09; registrations from the first account; signup source for Android and start/submit source from the
next publish (`/feed/health` gives the exact moment). Two additions to the shared contract: the kind filter applies before the newest-N
limit, and the limit is 1,000 to 10,000 at 100 a page. Ranks are exactly the ones students see (ties 1, 1, 3); a day becomes `final`
once it has closed and every live attempt is graded. These routes are live only after the owner publishes the website.
