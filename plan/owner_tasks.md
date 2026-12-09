# Two owner tasks, step by step (9 Dec 2026)

Nobody on the app team can do these two tasks. They need the owner's accounts (jeelive.ai website admin, Google Play Console, App Store Connect) and the owner's contact with the website team.

---

## Task A: Contacts policy on the website + the two store privacy forms

### Why it is needed
"Dost dhundo" reads the phone's contacts. Apple and Google both check three things before they approve a build that reads contacts:
1. The public privacy policy (on jeelive.ai) says what happens to contacts.
2. The store's privacy form says the same thing.
3. The app shows a clear explanation before the phone's permission pop-up.

Point 3 is already in the app (the "Dost dhundo" sheet). Points 1 and 2 are the owner's. If they are missing or don't match, the store build can be rejected or later taken down.

### Order
1. Website policy first, because both stores link to it.
2. Then the store forms, when the new build with Contacts is submitted.

### A1. Text for the jeelive.ai privacy policy
The website team can add this as a new section in their own policy's style. The meaning must not change.

> **Contacts in the JEELIVE app ("Dost dhundo").** On Android and iPhone, the Mission tab offers "Dost dhundo" (find friends). Nothing is read until the student taps "Haan, contacts do" on a screen that explains what happens. After that, the phone asks for its own Contacts permission.
>
> - **What is sent.** With that yes and permission, the app reads the address book. It sends only Indian mobile numbers (10 digits) to the JEELIVE app server, each with the name the student saved for it. Numbers go over HTTPS, in parts of up to 500. At most 5,000 are accepted a day. Other numbers and all other contact details stay on the phone.
> - **How it is kept and used.**
>   - Numbers and names are kept encrypted.
>   - They show the student which of their contacts already use JEELIVE, so the student can add them as Rapid Fire friends or challenge them.
>   - The JEELIVE team can see the numbers shared (without the saved names), how many students have each number, and whether a number already belongs to a JEELIVE student.
>   - Contacts are never shown to other students, sold, or shared with advertisers.
> - **Updates.** New or changed contacts are sent again at most once a week, while the app is open.
> - **Stopping.** "Contacts band karo" on the same card stops sending and erases the numbers and names that student shared. Deleting the account does the same. The student can also withdraw the permission in the phone's settings.
> - **Age.** The student's own yes is asked for, at any age.

The app's own privacy page already carries the same section, dated 8 Dec 2026.

### A2. Google Play Console: Data safety
Where: Play Console → the JEELIVE app → **Policy and programs → App content → Data safety → Manage / Edit**.

| Question in the form | Answer |
|---|---|
| Does the app collect or share user data? | Yes (already Yes for account data; add Contacts) |
| Data type | **Personal info → Contacts** (its own category) |
| Collected | **Yes** |
| Shared | **No** (not given to third parties; only our own hosting processes it) |
| Processed ephemerally | **No** (kept until the student stops or deletes the account) |
| Required or optional | **Optional** (the student chooses "Dost dhundo") |
| Purposes | **App functionality** and **Analytics** |
| Encrypted in transit | **Yes** |
| Users can request deletion | **Yes** ("Contacts band karo", account deletion, the public account-deletion page) |

Then **Save → Submit**. Leave everything already filled for other data (account, phone number and so on) as it is.

Notes:
- The app asks only for `READ_CONTACTS` (read only). No extra "sensitive permissions" declaration form is needed for contacts.
- Play's "prominent disclosure" rule is met by the in-app sheet shown before the permission.

### A3. App Store Connect: App Privacy
Where: App Store Connect → the JEELIVE app → **App Privacy → Edit** (next to Data Types).

| Question | Answer |
|---|---|
| Data type | **Contact Info → Contacts** |
| Collected | **Yes** |
| Linked to the user's identity | **Yes** (kept with the student's account) |
| Used for tracking | **No** |
| Purposes | **App Functionality** and **Analytics** |

Then **Publish** the privacy answers. Also check that the Privacy Policy URL points to the jeelive.ai page that now has the Contacts section.

When submitting the new build, paste this in **App Review Information → Notes**:

> "Dost dhundo" (Mission tab) is optional. Before the iOS permission prompt, a full screen explains what is read, where it goes, who sees it and how to stop. Only Indian mobile numbers and their saved names are sent, kept encrypted, used only to show which contacts already use JEELIVE, and never sold or shared. The student can stop at any time with "Contacts band karo", which erases what they shared. Account deletion does the same.

If Apple objects anyway (guideline 5.1.2), the app team can switch "Dost dhundo" off for iPhone only, with no new build. Android is not affected.

---

## Task B: Send the W1–W6 request to the website team

### Why it is needed
The owner wants a **"Continue with JEELIVE.AI"** button on the app's sign-in screen. A student who is already signed in to jeelive.ai in the phone's browser taps it and is inside the app, with no phone number or PIN.
This needs a small piece of work on the website: they issue a one-time code, and our server swaps it for an app sign-in. The app team cannot build its half until the website's half exists. W1–W6 is the list of exactly what the website must provide. Nothing changes for students until the website says "ready" and both sides test with TEST accounts.

### What to do
Send the message below to the website team on their usual channel (email or WhatsApp). Ask them to reply "W1–W6 ready on preview" when done. Then forward the reply to the app team.

### Message to send (copy as it is)

> **Subject: App sign-in with jeelive.ai — "Continue with JEELIVE.AI" (W1–W6)**
>
> Hi team, the app will get a "Continue with JEELIVE.AI" button (Android and iPhone only). A student already signed in on jeelive.ai in the phone's browser gets into the app without phone or PIN. If not signed in, your normal sign-in/sign-up opens in the same sheet. Phone + PIN stays as it is. Please build these six points:
>
> **W1 — Return address and secret.**
> - Live return address: `https://jeelive-mobile.emergent.host/api/app/website-return`. We will send a separate preview address for TEST accounts only.
> - Accept only these registered addresses.
> - Shared secret: the existing `APP_SERVER_KEY`, sent in header `X-JL-Relay`.
>
> **W2 — `GET https://jeelive.ai/api/app-signin/connect`**
> - Parameters: `return_to`, `state`, `challenge` (PKCE S256), `prompt` = `login` (default) or `signup`.
> - Student already signed in: redirect to `return_to?code=…&state=…`.
> - Not signed in: your normal sign-in/sign-up, then the same redirect.
> - Student cancels: `return_to?error=cancelled&state=…`. Staff/owner account: `error=not_student`.
> - Wrong `return_to`, `state` or `challenge`: HTTP 400 and **never** a redirect.
> - Rate-limit per network.
>
> **W3 — `POST https://jeelive.ai/api/app-signin/exchange`**
> - Server to server only, with header `X-JL-Relay`.
> - Body: `{code, verifier, return_to, platform}`.
> - Reply: a new app sign-in session (the same kind as phone + PIN gives) plus `student: {id, name, mobile}`.
> - The code is single-use, valid 60 seconds, and spent on the first attempt.
> - Wrong secret: 403, and the code is **not** spent.
>
> **W4 — The new session behaves exactly like a phone + PIN session.**
> - Same lifetime.
> - Ended by app sign-out, PIN change, Forgot PIN, owner PIN reset, block and account delete.
> - Shown in the student's sign-ins list.
> - Separate from the browser session: ending one never ends the other.
>
> **W5 — Switch.** A website switch "App: Continue with JEELIVE.AI", kept **Off** until the app team says LIVE.
>
> **W6 — Privacy of the code.** Nothing in the URL except `code` and `state`. Neither `code` nor `state` written to logs.
>
> When ready on preview, please reply "W1–W6 ready on preview" with the preview base URL. We will test every path with TEST accounts first, then real iPhone and Android builds, and send you a LIVE note with IST times and screenshots before you switch W5 On.

### What happens after their reply
1. The app team builds its half: three server steps, the button on Android/iPhone only, and its own switches starting Off.
2. Testing goes in three stages: a fake website, then the real website with TEST accounts, then real phone builds.
3. The LIVE note goes to the website with IST times and screenshots.
4. The website switches W5 On, and the app switches go On.
5. The owner makes the store build that includes the button.
