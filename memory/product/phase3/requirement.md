# Phase 3: Accounts (phone + 4-digit PIN), guest mode, sign-in pop-up

**Version:** phase-3
**Goal:** Students can use everything as guests. They can create an account with a mobile number and a 4-digit PIN, sign in on any phone, change the PIN, recover a forgotten PIN **safely without SMS**, sign out and delete their account. A guest's progress carries into the account once. UX and words follow JEELIVE's entry, change-pin, forgot-pin and delete-account screens (`/app/jeelive_reference/frontend/app/`), in Home's theme. Context: [overview](../overview.md) (F-8, F-9, F-10).

**CTO decision, forgot PIN without SMS:** JEELIVE resets a PIN with just the phone number, which lets anyone take over any account. Wit Cards uses a **recovery code** instead. It's shown once at sign-up, it's the only way to reset the PIN, and a new one can be made from Me.

## Pockets (a–z)
- a. Accounts data model (phone, PIN hash, recovery-code hash, name, exam, created) + indexes
- b. Sessions (token, list, revoke)
- c. Wrong-PIN limits (atomic, per phone and per device / IP)
- d. Create account API
- e. Sign in API
- f. Change PIN API
- g. Forgot PIN API (recovery code)
- h. New recovery code API
- i. Sign out API
- j. Delete account API (erase personal data)
- k. Guest identity
- l. Guest → account merge (exactly once)
- m. Entry screen (Sign in / Create account tabs)
- n. Recovery code screen
- o. Forgot PIN screen
- p. Change PIN screen
- q. Delete account screen
- r. Me for a guest
- s. Me when signed in
- t. Home greeting with the name
- u. Sign-in pop-up component + hook (wired into games from Phase 13)
- v. Privacy page (short, honest)
- w. TEST- accounts + test_credentials.md
- x. Secure token storage on the device
- y. Fit 390 / 340, both themes
- z. Phase 1–2 regression

## Functional requirements
- REQ-141 [always] Every feature shall work for a guest with no sign-in.
- REQ-142 [event] When the app first opens on a device, the system shall create a guest identity for that device.
- REQ-143 [event] When a guest taps "Sign in / Create account" in Me, the system shall open the entry screen with the tabs "Sign in" and "Create account".
- REQ-144 [event] When the student submits "Create account" with a name of 2–30 letters, a 10-digit Indian mobile number starting with 6, 7, 8 or 9, and a 4-digit PIN entered twice the same, the system shall create the account and sign the student in.
- REQ-145 [unwanted] If the mobile number is not 10 digits starting with 6–9, then the system shall show "Enter a valid 10-digit mobile number" and keep the form.
- REQ-146 [unwanted] If the two PINs differ, then the system shall show "PINs don't match".
- REQ-147 [unwanted] If the PIN is not exactly 4 digits, then the system shall show "PIN must be 4 digits".
- REQ-148 [unwanted] If the mobile number already has an account, then the system shall show "This number already has an account. Sign in instead." with a button to the "Sign in" tab.
- REQ-149 [event] When an account is created, the system shall show its recovery code once (8 characters as XXXX-XXXX), with "Copy" and the note "Save this code. It is the only way to reset your PIN."
- REQ-150 [event] When the student taps "I have saved it" on the recovery code screen, the system shall go to Home.
- REQ-151 [event] When the student submits "Sign in" with a registered number and its right PIN, the system shall sign the student in and go back to where they came from.
- REQ-152 [unwanted] If the number or PIN is wrong, then the system shall show "Wrong mobile number or PIN" without saying which one.
- REQ-153 [unwanted] If a number gets 5 wrong PINs within 15 minutes, then the system shall refuse sign-in for that number for 15 minutes and show "Please wait 15 min before trying again — or use Forgot PIN."
- REQ-154 [always] Wrong PINs sent at the same moment shall never count more than 5 for a number. (JEELIVE's fix)
- REQ-155 [always] The server shall store only salted hashes of PINs and recovery codes, and shall never log or return a PIN or a recovery code after it is first shown.
- REQ-156 [event] When the student submits "Forgot PIN?" with their number, their recovery code and a new 4-digit PIN entered twice, the system shall set the new PIN and show a fresh recovery code once.
- REQ-157 [unwanted] If the recovery code is wrong, then the system shall show "Wrong mobile number or recovery code". Five wrong tries within 15 minutes lock it for 15 minutes.
- REQ-158 [event] When the PIN is reset or changed, the system shall sign out every other session of that account.
- REQ-159 [event] When the signed-in student submits Change PIN with the current PIN and a new PIN entered twice, the system shall set the new PIN and show "PIN changed".
- REQ-160 [unwanted] If the current PIN is wrong on Change PIN, then the system shall show "Current PIN is wrong", using the same 5-try limit.
- REQ-161 [event] When the signed-in student taps "New recovery code" in Me and enters their PIN, the system shall show a new code once and make the old one stop working.
- REQ-162 [event] When the student taps "Sign out" in Me, the system shall end this session and show Me as a guest.
- REQ-163 [event] When the student confirms Delete account with their PIN and by typing "DELETE", the system shall erase their name, number, PIN and recovery code, end every session, and show "Your account is deleted".
- REQ-164 [always] A deleted account's number shall be free to create a new account.
- REQ-165 [event] When a guest creates an account or signs in, the system shall move that device's guest progress (exam choice, and later favourites and battles) into the account exactly once.
- REQ-166 [unwanted] If the same guest identity is merged again (a retry or a second sign-in), then the system shall add nothing a second time.
- REQ-167 [state] While signed in, Home's greeting second line shall show the student's name.
- REQ-168 [state] While signed in, Me shall show the name, the number masked as "98•••••210", "Change PIN", "New recovery code", "Sign out", "Delete account", plus Look and Exam.
- REQ-169 [state] While signed in, the exam choice shall be saved to the account and restored on any phone after sign-in.
- REQ-170 [event] When a guest finishes a game, the system shall show the sign-in pop-up "Save your progress" with "Create account", "Sign in" and "Not now". (Observable from Phase 13, when the first game lands.)
- REQ-171 [event] When the guest taps "Not now", the system shall close the pop-up and not show it again for the next 3 finished games. (interpreted: it never nags)
- REQ-172 [always] The entry screen shall show the note "Your PIN protects sign-in. No OTP is sent." and a link "Privacy policy & account deletion" to the privacy page.
- REQ-173 [always] The privacy page shall state what Wit Cards stores (name, mobile number, a hash of the PIN, progress), that no SMS or OTP is used, and how to delete the account.
- REQ-174 [always] The session token shall be kept in the phone's secure storage (web: local storage).
- REQ-175 [unwanted] If the server says a session is no longer valid, then the system shall sign the student out quietly and keep the guest identity.
- REQ-176 [always] The entry, recovery code, forgot PIN, change PIN, delete account and privacy screens shall use Home's theme, the glass kit and the royal red / royal blue text.

## Quality requirements
```
Q-24 Tag: Security.PinLimit
     Scale: wrong PINs counted for one number when 20 wrong tries arrive at once
     Meter: 20 parallel requests
     Must: 5
     Plan: 5
```
```
Q-25 Tag: Security.NoSecrets
     Scale: count of PINs or recovery codes found in plain text in the DB, logs or API answers
     Meter: grep of the DB dump, server logs and every account answer after a full journey run
     Must: 0
     Plan: 0
```
```
Q-26 Tag: Integrity.MergeOnce
     Scale: duplicate items after merging the same guest 3 times
     Meter: API script
     Must: 0
     Plan: 0
```
```
Q-27 Tag: Server.AuthSpeed
     Scale: ms p95 of sign in (excluding the deliberate hash cost) and of /api/me
     Meter: 30 calls each
     Must: 600 sign in / 300 me
     Plan: 400 / 120
```
```
Q-28 Tag: Layout.Fit
     Scale: cut or overlapping texts and controls on the Phase 3 screens at 390×844 and 340×720, both themes, with the keyboard open
     Meter: screenshots + DOM overflow check
     Must: 0
     Plan: 0
```

---

## Revision 2 (owner, 10 Dec 2026): forgot PIN is simple, like JEELIVE. No recovery code
Owner: "Recovery is simple, like the JEELIVE app: forgot PIN, create new PIN. Anyone can change anyone's PIN, and it's okay. Afterwards I'll put the OTP system. It's just to study, so do not complicate things."

**Superseded:** REQ-149, REQ-150 (recovery code screen), REQ-156, REQ-157 (forgot PIN by recovery code), REQ-161 (new recovery code), and the "New recovery code" item in REQ-168. Any recovery-code code stays in the project switched off (never delete).
- REQ-204 [event] When the student submits "Create account" successfully, the system shall sign them in and go straight back to where they came from, with no recovery code step.
- REQ-205 [event] When the student submits "Forgot PIN?" with a registered mobile number and a new 4-digit PIN entered twice, the system shall set the new PIN and show "Your new PIN is set." with "Go to sign in". (JEELIVE's flow and words)
- REQ-206 [unwanted] If the number has no account, then Forgot PIN shall show "No account with this number. Create one instead."
- REQ-207 [state] While signed in, Me shall show the name, the masked number, "Change PIN", "Sign out", "Delete account", Look and Exam.
- REQ-208 [always] The PIN shall still be stored only as a salted hash. The 5-wrong-PIN sign-in limit stays. (cheap and harmless; OTP comes after launch)
