# Part 6 — Shared students: one phone and PIN in both apps

Contract: `{{SHARE_CONTRACT}}`. **Both directions are switched off** on JEELIVE's side until both sides pass the shared tests (6.7). The owner switches each direction on separately on the "Partner app" page.

## 6.1 What the student sees

- A **JEELIVE student** installs the new app and signs in with their JEELIVE phone and PIN. The new app has no account for that phone yet, so its server asks JEELIVE (6.2). On JEELIVE's yes, the new app makes the account at once with the same phone and PIN, and JEELIVE's name, exam and class (whichever of them jeelive.ai has). **The student is in, with no sign-up form.** The new app's sign-in screen says: **"Aapka JEELIVE.AI account yahan bhi chalega"**.
- A **new app student** opens JEELIVE and signs in with their phone and PIN. jeelive.ai has no account for that phone, so JEELIVE's server asks the new app (6.3). On its yes, JEELIVE makes a normal jeelive.ai account with the same phone and PIN (its sign-up channel marked **"partner app"**) and the new app's name, and the student is in.
- **After that first sign-in the two accounts are independent:** a PIN change, a forgotten PIN or a deletion in one app does not touch the other. Rapid Fire progress, coins, friends and gangs are each app's own.
- **Nobody is ever copied in bulk.** A student reaches the other app only by signing in there themselves.

## 6.2 The new app asks JEELIVE (JEELIVE's door)

`POST https://<JEELIVE's server>/api/partner/v1/students/verify`, from the new app's **server** only:

- Headers: `Authorization: Bearer <the key of this direction>`, `X-Request-Id: <new for every request: 8–128 of A–Z a–z 0–9 ->`, `Content-Type: application/json`.
- Body: `{"phone": "<10 digits, or with 91 in front>", "pin": "<the 4 digits the student typed>", "timestamp": <unix seconds now>}`.
- **Answers:**
  - `200 {"contract_version", "valid": true, "student": {"name", "exam", "class"}}`: right phone and PIN. `class` is text ("11", "12", …) or null; `exam` as the student chose it on jeelive.ai.
  - `200 {"contract_version", "valid": false}`: no such account, or a wrong PIN (the two are never told apart), or an account that asked to be deleted.
  - `429 {"valid": false, "error": "too_many_tries", "retry_after_seconds": N}` with `Retry-After`: too many wrong PINs for this number (6.4).
  - `401`: wrong or missing key. `400`: no `X-Request-Id`, or `timestamp` more than 2 minutes from JEELIVE's clock. `409`: this `X-Request-Id` was used already. `422`: a body or header that does not fit (an unknown or missing field, a PIN over 8 characters, an `X-Request-Id` over 128). `503`: sharing switched off, or JEELIVE could not check right now (try again after `Retry-After`).
- **How JEELIVE checks:** the jeelive.ai website checks the PIN itself. JEELIVE's server signs in with a throwaway session and ends it at once. The answer is only yes or no, plus name, exam and class on a yes.

## 6.3 JEELIVE asks the new app (the new app's door)

The new app builds **the same door with the same answers**, for example `POST https://<the new app's server>/…/students/verify`, and gives its address to JEELIVE's owner.

- JEELIVE's server sends the same headers and body as 6.2 (its own key of this direction, a new `X-Request-Id`, `User-Agent: JEELIVE-Partner-Students/1`) and waits **6 seconds** at most.
- It reads only `200` with `"valid": true` as a yes, and takes `student.name` (2–20 letters, digits and spaces; another name is left out and the student sets one later). **The jeelive.ai website keeps only the name today:** it has no door for exam or class, so the student picks those in JEELIVE as every new student does (the website team may add one later; the new app still sends `exam` and `class`). Anything else is no.
- **When JEELIVE asks:** only after jeelive.ai has refused a sign-in, and only when the website says it has **no account for that number** (6.6). A JEELIVE student who mistyped their PIN is never sent to the new app: **their PIN never leaves JEELIVE.**

## 6.4 Wrong PINs count on both sides

- A verify that fails counts toward the number's limit on the side that holds the account, **and** toward JEELIVE's own sign-in limit for that number.
- **After 5 wrong tries in 15 minutes for one number, verifying it waits** (429, until the oldest of the five is 15 minutes old). The new app's own door keeps the same limit. Checks of the same number sent at the same moment are counted in the order they arrive, each still out as if wrong, so that no burst can get past 5: a check that would make it more than 5 answers 429 with `retry_after_seconds` 10, and can be sent again once the earlier ones have their answers. Send one check per number at a time.
- A right PIN starts the count again.

## 6.5 What is kept, and what never is

- **The PIN is never stored in plain form, never logged and never shown** on either side. Each app keeps only its own hashed PIN, as it does for its own students.
- JEELIVE keeps, for the limits: the number under a **keyed hash** (HMAC-SHA256 with a secret only JEELIVE's server holds) and the time of a wrong try; JEELIVE's own sign-in guard keeps its count the way it always has. A verify takes its place in the count before the website is asked, so requests sent at the same moment can never pass 5 together. For replays: each `X-Request-Id`. For the owner's page: **counts only** a day and a direction (yes, no, wrong, waits, errors, accounts made), never a number.
- The new app keeps the same, and nothing more.

## 6.6 The keys and the switches

- **Two keys, one per direction,** separate from the feed key and from every other key of JEELIVE. JEELIVE makes its own one on the owner's page (shown once, so it is copied into the new app's server then; the old one keeps working 24 hours after a new one is made). The new app makes its own and the owner pastes it onto the same page with the new app's door address.
- Every call is https, server to server. A key is never in an app, a browser, a link or a log.
- The jeelive.ai website's part (the website team, Part 8.3): a relay check "does this number have an account" (`GET app-relay/phone-status`, JEELIVE's server only), and the sign-up channel **"partner app"** for an account JEELIVE's server makes with `X-JL-Channel: partner`. Until the website has both, JEELIVE's server asks nobody: the direction stays effectively off.
- The jeelive.ai website's own sign-in page does not ask the new app yet. That joins in Phase 3, after the website team builds the same check.

## 6.7 The shared tests (both sides pass all before switching on)

Run on JEELIVE's preview and the new app's staging, with TEST accounts only (numbers the two teams agree, never a real student).

| # | Test | Must happen |
| --- | --- | --- |
| S1 | JEELIVE TEST student signs in to the new app | New account made with the same phone and PIN, JEELIVE's name, exam and class; no form |
| S2 | Same, wrong PIN | No account; "wrong PIN" as for any wrong PIN; counted on JEELIVE |
| S3 | 5 wrong PINs for one number in 15 minutes | The 6th waits (429 and Retry-After) on both sides |
| S4 | A request sent twice with the same `X-Request-Id` | The second gets 409 |
| S5 | `timestamp` 3 minutes off | 400 |
| S6 | Wrong key, no key, the old key 25 hours after a new one | 401 |
| S7 | Sharing switched off on the answering side | 503; the asking side shows its usual wrong-PIN message |
| S8 | A JEELIVE TEST student mistypes their PIN in JEELIVE | The new app is **not** asked (its log shows no call) |
| S9 | A new app TEST student signs in to JEELIVE | jeelive.ai account made, sign-up channel "partner app", the name set (exam and class picked in JEELIVE); signed in |
| S10 | S9's student changes their PIN in one app | The other app still takes the old PIN |
| S11 | S1's student deletes their account in the new app | Their JEELIVE account stays as it was |
| S12 | The other side is down or slow (over 6 s) | The sign-in answers as for an unknown number, at once after the wait; nothing is made |
| S13 | Any log, any page, any database of either side | No PIN, in any form other than each app's own hashed PIN |
