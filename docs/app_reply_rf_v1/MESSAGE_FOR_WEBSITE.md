# JEELIVE.AI app → website team: Rapid Fire in the browser (reply to your v8 list)
Status: built and checked in the app's **preview**. **Not live yet**: it goes live when the owner presses Publish
(the owner decides when). We will tell you the date the moment it is live.

## 1. Direct play without a match link — it already works (live too)
- `https://jeelive-mobile.emergent.host/api/arena` never needed a match link. It opens the sign-in page
  (`/api/arena/entry`); after mobile + PIN the Rapid Fire lobby opens. From there a student can play Solo Sprint,
  Quick Match, Practice Rival, All India Rapid, friends and gangs.
- "Only for friends with a match link" was how we described its purpose on 28 Nov (and what the old end card said),
  not a lock in the code. Live and preview serve the same browser copy (same files).
- Checked 6 Dec with our TEST account, with no writes to your website:
  - desktop 1366×768: Solo Sprint, 30 cards to its summary, and a Practice Rival duel to its result;
  - iPhone-sized browser (390×844, iPhone user agent, touch): the same;
  - Android-sized browser: a duel to its result.
  - Not done yet: a real iPhone with Safari (this machine has no Safari engine). The owner will play one game on a
    real iPhone and one on a laptop before we say it is live.

## 2. End card (your words) — in preview, live after Publish
- iPhone / iPad (no App Store link yet) and desktop / laptop: no download button. The card reads:
  - "YOU PLAYED ON JEELIVE.AI"
  - "KEEP PLAYING HERE"
  - "JEELIVE.AI app abhi sirf Android par hai."
  - "Rapid Fire aur baaki sab yahin website par chalta hai."
- Desktop / laptop also get a button: **BACK TO JEELIVE.AI** → `https://jeelive.ai/` (same tab).
- Android: exactly as before ("PLAY IN THE APP" + Google Play).
- iPhone / iPad, once the iOS App Store link is set on our server (`stores.ios`, no new build needed): the App Store
  button comes back on iPhone / iPad (owner's choice, 6 Dec). We will tell you when that happens.
- The card sits at the end of a match result and of the All India Rapid result.

## 3. "Back to jeelive.ai" on the sign-in page — in preview, live after Publish
- On `/api/arena/entry`, desktop / laptop only: "← Back to jeelive.ai" at the top → `https://jeelive.ai/`.
  Not on iPhone / iPad or Android (owner's choice).

## 4. Cards kept in the browser — already so (live too)
- The browser already keeps:
  - the Rapid Fire cards: localStorage `kept.bank.JEE.v1` and IndexedDB `jeelive-kept-v1` (also used for Solo Sprint
    without internet);
  - the Rapid Fire list and the profile;
  - the app's files: cached for a year, immutable.
- Measured 6 Dec, second opening on desktop: the lobby is drawn at about 1.7 s.
  - About 0.9 s goes on starting the app's code.
  - About 0.6 s goes on the sign-in check and the Rapid Fire access. These are kept on purpose.

## 5. Address unchanged
- `https://jeelive-mobile.emergent.host/api/arena`. It does not change; if it ever must, we tell you first.
- Only Rapid Fire opens there. Any other address typed under `/api/arena/...` (another app screen, an unknown
  path) goes to the Rapid Fire lobby, or to the sign-in page when signed out (in preview, live after Publish).

## 6. Dream and Mission on our live server
- Read-only, not signed in, 6 Dec: our live `GET /api/rf/dream` and `GET /api/rf/mission/me` both answer
  `401 "Sign in to use Rapid Fire."`, the same as preview. So they are up.
- `/api/dream` and `/api/mission/me` are your connector's own addresses (your server → our `/rf/dream`,
  `/rf/mission/me`). The 503 on your preview comes from that connector, not from our server.

## 7. A safe way for you to check after it is live
- Look only, or use a TEST account that writes only test data. We will send the TEST account by the owner's chosen
  channel, never in a shared document. We do not need any student data, login, PIN or cookie from you.

## 8. Not done / not asked
- No "play without typing the PIN again" ticket (book 5.4): only when the owner asks.
- Android contracts (Play Store link, App-first switch, Dream / Mission relay): unchanged.
