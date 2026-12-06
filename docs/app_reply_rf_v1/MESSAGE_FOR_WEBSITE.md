# JEELIVE.AI app → website team: Rapid Fire in the browser (reply to your v8 list)

## Status
- Built and tested in the app's preview on 6 Dec 2026.
- The owner started Publish on 6 Dec 2026, around 19:20 UTC. It goes live when publishing finishes. We will send
  you a one-line "LIVE" message with the time. Until then, treat sections 2, 3 and 4 as "coming".
- The address does not change: `https://jeelive-mobile.emergent.host/api/arena`.

## Part A — What the student gets, feature by feature

### 1. Play without a match link (already live before this Publish)
- Opening `/api/arena` shows the sign-in page (`/api/arena/entry`).
- The student signs in with their JEELIVE.AI mobile number and PIN (the same account as the website). The Rapid
  Fire lobby opens.
- From the lobby: Solo Sprint, Quick Match, Practice Rival, All India Rapid, friends and gangs.
- No match link is needed. A match link (friend challenge) still works as before.

### 2. End card after a game, by device (new)
- **Desktop / laptop:**
  - "YOU PLAYED ON JEELIVE.AI"
  - "KEEP PLAYING HERE"
  - "JEELIVE.AI app abhi sirf Android par hai."
  - "Rapid Fire aur baaki sab yahin website par chalta hai."
  - Button **BACK TO JEELIVE.AI** → `https://jeelive.ai/` (same tab).
- **iPhone / iPad:** the same four lines, with no button and no download words.
- **Android:** unchanged ("PLAY IN THE APP" + Google Play button).
- **Later, iPhone / iPad:** once the owner puts the App Store link on our server, the iPhone / iPad card shows the
  App Store button. This needs no new build and no website change.
- **Where the card shows:** at the end of a match result (Quick Match, Practice Rival, friend match) and of the All
  India Rapid result. The Solo Sprint summary has no card yet; the owner is deciding.

### 3. "Back to jeelive.ai" on the sign-in page (new)
- On desktop / laptop only: "← Back to jeelive.ai" at the top of the sign-in page → `https://jeelive.ai/`.
- iPhone, iPad and Android do not get it (owner's choice).

### 4. Only Rapid Fire opens at /api/arena (new)
- If someone types another address under `/api/arena/...` (another app screen or a wrong path), they land in the
  Rapid Fire lobby, or on the sign-in page if signed out.
- No other app screen opens and nothing else is read from your website.

### 5. Cards kept in the browser (already live)
- The browser already keeps:
  - the Rapid Fire cards: localStorage `kept.bank.JEE.v1` and IndexedDB `jeelive-kept-v1`;
  - the Rapid Fire list and the profile;
  - the app's files, cached for one year.
- Second opening on desktop, measured 6 Dec: the lobby shows in about 1.7 s. About 0.6 s of that is the sign-in check
  and the Rapid Fire access, which we keep on purpose.
- Nothing is needed from you for this.

### 6. Dream and Mission on our live server
- Our live `GET /api/rf/dream` and `GET /api/rf/mission/me` are up. Called without sign-in, both answer
  `401 "Sign in to use Rapid Fire."` (checked 6 Dec, read-only, same as preview).
- `/api/dream` and `/api/mission/me` are your connector's addresses. Your connector should call our `/api/rf/dream`
  and `/api/rf/mission/me`. The 503 you saw on your preview came from your connector, not from our server.

### 7. Tested by us (preview, TEST account only, nothing written to your website)
- Full games, signed in to the end card:
  - desktop 1366×768: 10/10 checks;
  - iPhone-sized browser, 390 and 340 wide: 7/7 and 11/11;
  - Android-sized browser: 8/8.
- Typed addresses (item 4): 42/42 checks at 390 and 340. The normal app is unchanged: 13/13.
- Full app regression: 56 test suites, 0 failed.
- **Not done yet:** a real iPhone with Safari and a real laptop. Our machine has no Safari engine; we used Chrome
  pretending to be an iPhone. See request R5.

## Part B — What we need from you (requirements)

- **R1. Keep the link as it is.**
  - Desktop, laptop, iPhone and iPad → `https://jeelive-mobile.emergent.host/api/arena`, same tab.
  - Android → Google Play, as today.
  - Pass nothing with the link: no session, cookie, PIN, phone number or student data.
- **R2. Update the words next to your link.** Say it is for everyone, not "only with a match link". Suggested words:
  "Rapid Fire khelo — apne JEELIVE.AI mobile number aur PIN se sign in karo."
- **R3. Confirm where "Back to jeelive.ai" should go.** Today it goes to `https://jeelive.ai/` (your home page). If
  you want another page (for example your Rapid Fire page), send us the exact path.
- **R4. Check your Dream / Mission connector on live.**
  - Confirm that `/api/dream` → our `/api/rf/dream` and `/api/mission/me` → our `/api/rf/mission/me` with the
    student's signed-in session.
  - Send us only the status code of each (200 / 401 / 503), from a TEST account. No reply bodies and no student data.
- **R5. After we say LIVE, test on real devices with a TEST account:**
  - one full game on a real iPhone (Safari), from sign-in to the end card;
  - one full game on a real laptop (Chrome, Edge or Safari).
  - Send device, browser, time and a screenshot of the end card. We will send the TEST account through the owner's
    chosen channel, never in a shared document.
- **R6. Reporting a problem:** send the page address, device, browser, time (IST) and a screenshot. Never send a
  student's data, PIN or cookie.
- **R7. App Store link (later):** when the owner adds the iPhone App Store link on our side, we tell you. Whether your
  iPhone / iPad links should then point to the App Store is the owner's call.

## Not done / not asked
- No "play without typing the PIN again" ticket (book 5.4). We build it only when the owner asks.
- No load test, unless the hosting team answers and the owner gives a written yes.
- Android contracts are unchanged: the Play Store link, the App-first switch and the Dream / Mission relay.
