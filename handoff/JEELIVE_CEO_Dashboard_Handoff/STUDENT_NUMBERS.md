# JEELIVE.AI app server — students' mobile numbers for the CEO dashboard

Written by the app-side agent, 30 Nov 2026. This adds to `CEO_DASHBOARD.md` (the full hand-off). Where the two
disagree about phone numbers, **this note is newer and wins**.

## What changed

Since 30 Nov 2026 the app server keeps one row per student whose website session goes through it:

- a sign-up through the app (the account is marked as made through the app),
- a sign-in through the app,
- every app open (and the browser copy of Rapid Fire).

Students who signed up before then join the next time they open the app. Students who never open the app are known
to the website only. Friends join only when they use JEELIVE themselves: nothing is ever read from anybody's contacts.

The number is the website's own (`phone` in its sign-in answer), **not OTP verified**: students sign in with mobile
number + 4-digit PIN only. It is kept encrypted on the app server and only these two endpoints open it.

## Auth

The same as every app CEO endpoint: `Authorization: Bearer <CEO_API_TOKEN>`, server to server only. No token set:
`503`; wrong or missing: `401`. Every answer has `Cache-Control: no-store`. Never put the token or a number in the
dashboard's browser code, logs or analytics.

## `GET /api/ceo/signups`

One row per student, newest first (by first time seen in the app; the same moment: by `uid`, so a page never repeats
or skips one).

Query: `page` (default 1), `limit` (default 100, max 500), `since` (an IST date `2026-11-30` or an ISO time: only rows
new or changed since then; use the time of your last sync), `include_test=1` (TEST accounts too; they are left out
by default).

```json
{
  "total": 1, "page": 1, "pages": 1, "limit": 100,
  "items": [{
    "uid": "<website account id>",
    "is_test": false,
    "mobile": "+91XXXXXXXXXX",
    "mobile_state": "kept",
    "number_verified": false,
    "name": "<the name the student chose, or null>",
    "exam": "JEE Main",
    "first_seen_at": "2026-11-30T09:12:04+00:00",
    "app_created": true,
    "app_created_at": "2026-11-30T09:12:04+00:00",
    "changed_at": "2026-11-30T09:12:04+00:00",
    "erased_at": null,
    "first_friend": { "uid": "<website account id>", "at": "2026-12-01T16:40:11+00:00", "via": "friend_code" }
  }],
  "numbers": "…not verified…",
  "first_friend": "…the likely inviter, not a confirmed one."
}
```

| Field | Meaning |
|---|---|
| `uid` | The website account id: the join key with every other app and website number |
| `mobile` | The number as the website keeps it (`+91…`), or `null` (see `mobile_state`) |
| `mobile_state` | `kept`; `next_open` = kept under an older CEO token, kept again at the student's next app open; `none` = never given, or wiped by an account deletion |
| `number_verified` | Always `false`: no OTP |
| `name` | The name the student chose (`null` = none yet) |
| `exam` | The exam the student has now, as the website says it |
| `first_seen_at` | The first time the app server saw this student (UTC) |
| `app_created`, `app_created_at` | The account was made through the app's sign-up, and when |
| `changed_at` | Last time anything in the row changed (what `since` reads) |
| `erased_at` | The student asked to delete their account: the number and name are wiped; the row stays only for the counts |
| `first_friend` | The first Rapid Fire friend made within 7 days of first opening the app, with a Friend Code (`friend_code`) or by joining a match link (`match_link`), who was already using the app. **Show it as "first friend", never as "invited by"** |

## `GET /api/ceo/signups/daily`

Per IST day: students the app saw for the first time, and accounts made through the app, in all and by exam.

Query: `from`, `to` (IST dates, at most 92 days; default the last 30), `include_test=1`.

```json
{ "from": "2026-11-30", "to": "2026-11-30", "rows": [
  { "date": "2026-11-30", "first_seen": 12, "app_created": 9,
    "by_exam": { "JEE Main": { "first_seen": 10, "app_created": 8 }, "BITSAT": { "first_seen": 2, "app_created": 1 } } } ] }
```

Note: in the first days, `first_seen` also counts students who signed up long ago and opened the app again for
the first time since 30 Nov. Use `app_created` for real new sign-ups through the app.

## Rules the dashboard keeps

- Join on `uid`. The existing endpoints (`/overview`, `/users`, `/rapid/daily`, …) are unchanged.
- TEST accounts (a name starting with TEST, or an id that is not a website id) are left out of every number unless
  `include_test=1`. The three store review logins are TEST accounts.
- Numbers are for the JEELIVE team only: student counts and helping a student with their account. This is what
  the app's privacy policy tells students. No messages to students from this list unless the owner decides so and
  the privacy policy says so first.
- A deleted account: its number and name are gone (`erased_at`). Never keep a copy of a number the app server has wiped:
  on every sync, a row with `erased_at` means delete your copy of that number too.
- If the owner changes `CEO_API_TOKEN`, numbers show `next_open` until each student opens the app again.
