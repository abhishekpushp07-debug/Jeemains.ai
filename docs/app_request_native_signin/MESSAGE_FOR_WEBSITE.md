# JEELIVE.AI app → website: "Continue with JEELIVE.AI" in the Android/iPhone app (Rapid Fire Phase 2)

Written 8 Dec 2026, IST. **This is a request. Nothing is built on either side yet, and nothing is live.**
The app part is built only after you say "ready" for W1–W6 below. Please keep your new switch (W5) **Off** until we send a
LIVE note with IST times and screenshots.

## What we want

A student who is already signed in to jeelive.ai in their phone's browser taps **"Continue with JEELIVE.AI"** on the app's
sign-in screen and is signed in to the whole app (papers, Dream, Mission, Rapid Fire) without typing a phone number or PIN.

- Not signed in to the browser: your own sign-in (or sign-up) page opens in the same sheet, then the student comes back signed in.
- Phone + PIN sign-in in the app stays exactly as it is today.
- The browser arena's play-without-signing-in (Phase 1) stays exactly as it is today.

## The flow (once per sign-in): authorization code with PKCE (S256)

1. The app makes a new random `state` and a secret `verifier`. The verifier stays in the app's memory and never travels until step 6.
2. The app opens the phone's system sign-in sheet. On iPhone it uses Safari's sign-in; on Android the default browser's (usually Chrome).
3. The sheet goes through our server to your **W2** `connect`.
4. You send a one-time `code` back to our registered address (**W1**).
5. Our server hands `code` and `state` to the app.
6. The app gives our server `code` and `verifier`.
7. Our server calls your **W3** `exchange` with the server key and gets a new app sign-in, which it keeps exactly as it keeps the
   sign-in from phone + PIN today.

## What we ask you to build

### W1 — Registration

- **Return address (live):** `https://jeelive-mobile.emergent.host/api/app/website-return`. Please accept only this exact address.
- **Preview:** we will send one more address for preview testing, for TEST accounts only, when testing starts (our preview address can change).
- **Server key:** the same `APP_SERVER_KEY` you already gave us, sent by our server in the header `X-JL-Relay`.

### W2 — `GET https://jeelive.ai/api/app-signin/connect`

- **Query:**
  - `return_to`: the registered address.
  - `state`: random, 32–128 URL-safe characters.
  - `challenge`: base64url SHA-256 of the verifier (PKCE S256, 43 characters).
  - `prompt`: `login` (the default) or `signup`.
- **A student is signed in:** `302` to `return_to?code=…&state=…`.
- **Nobody is signed in:** your normal sign-in page (or sign-up for `prompt=signup`), then the same `302` with a code.
- **The student cancels:** `302` to `return_to?error=cancelled&state=…`.
- **A staff member or owner is signed in:** `302` to `return_to?error=not_student&state=…`. No code for them.
- **Wrong address, missing or malformed `state` or `challenge`:** `400` on your page, and **never** a redirect.
- **A limit per network** on how many codes can be asked for in a minute.

### W3 — `POST https://jeelive.ai/api/app-signin/exchange`

- **Server to server only,** with `X-JL-Relay: <APP_SERVER_KEY>`.
- **Body:** `{"code", "verifier", "return_to", "platform": "ios" | "android"}`.
- **Success (200):** please answer **exactly like a successful `POST /api/auth/phone`** (phone + PIN) answers today: the same
  `{data, error, meta}` envelope with the same `data`, and the same session cookie(s) in `Set-Cookie`. Then our server keeps the new
  sign-in in the same place and the same way as after phone + PIN, with no second kind of sign-in on our side.
- **The code:**
  - It works once, for 60 seconds, and only with the `challenge` it was made for.
  - It is used up on the **first** try, right or wrong.
  - A wrong `X-JL-Relay` gets `403` and does **not** use the code up.
- **Errors:** please use the usual envelope, with these codes in `error.code`:
  `invalid_code` (unknown, used or older than 60 s), `bad_verifier`, `bad_return_to` and `not_student`.

### W4 — The new sign-in behaves like the phone + PIN one

- It lives exactly as long.
- It ends on the app's sign-out, a PIN change, Forgot PIN, the owner's PIN reset, block and delete.
- It shows in your list of sign-ins, wherever you have one.
- Signing out of the website in the browser does **not** end it, and signing out of the app does not end the browser's.

### W5 — Switch

A switch **"App: Continue with JEELIVE.AI"**. When it is Off, `connect` and `exchange` answer `503` with `error.code` `switched_off`.
Please keep it Off until we send LIVE.

### W6 — Clean addresses and logs

- Addresses carry only `code`, `state` and `error`: never a phone number, PIN, name or session.
- Please keep `code`, `state`, `challenge` and `verifier` out of your logs, too. We keep them out of ours.

## What we build after your "ready" (for your information)

- **A1 — Three doors on our server:**
  - **Start:** keeps `state`, `challenge` and the app's own return address for 10 minutes, then sends the sheet to your `connect`.
    The app's address must be the store build's (`frontend://…`), and in preview also Expo Go's.
  - **Return** (`/api/app/website-return`): takes a `state` only once and hands the code to the app. The address is never logged.
  - **Sign-in:** takes `code`, `verifier` and `state`, calls your `exchange`, and keeps the answer exactly like phone + PIN.
- **A2 — Sign-in screen:**
  - A "Continue with JEELIVE.AI" button, on Android and iPhone only (not the web preview, not the browser arena).
  - A cancel goes back to the sign-in screen with nothing changed. Staff get a clear message. If you cannot be reached, a message, and the PIN way stays open.
  - Only one try at a time.
- **A3 — Our switch:** Android and iPhone separately, off / TEST / everyone. It starts Off.
- **A4 — Tests:**
  - In preview, against a stand-in for your doors: success, cancel, the same code twice, a wrong verifier, staff, an old code, and you being down.
  - Then against your real doors with TEST accounts.
  - Phone + PIN and the browser's play-without-signing-in must still pass all their old tests.
  - Then real iPhone and Android builds (Expo Go cannot do all of it, because the app's own address exists only in a build).
  - Then a LIVE note to you, with IST times and screenshots.

## Two things students will see (normal, and not something we can change)

- **iPhone, first time:** iOS asks "“JEELIVE” Wants to Use “jeelive.ai” to Sign In". That is the system's own question.
- **iPhone with Chrome:** the system sheet uses Safari. A student signed in only in Chrome will see your sign-in page there; they are not let in without signing in.

## Questions for you

1. Are the paths `/api/app-signin/connect` and `/api/app-signin/exchange` fine for you, or do you want other names?
2. Can W3 answer exactly like `POST /api/auth/phone` (envelope and session cookies)? If not, please tell us what it will send instead.
3. When do you expect "ready" on your side?
