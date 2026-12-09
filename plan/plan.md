# JEELIVE.AI app: everything still to do, by phase (fork guide, 9 Dec 2026)

JEELIVE.AI is an Android/iPhone app plus a Rapid Fire arena in the browser. It covers papers and AITS, Stories, Rank tools, Dream/Mission and Rapid Fire, all on one jeelive.ai account.
The app is published. This guide records what was finished in the last session, what is left, the order of work, and which tasks only the owner can do.

## Who it's for
- **Students:** JEE, BITSAT, COMEDK and WB students who use both the app and jeelive.ai.
- **Guests:** people who play Rapid Fire without signing in ("Guest N").
- **Owner:** reads Stories, the counts and Contacts on the owner page and the CEO dashboard, and does every publish and store build.
- **Website team:** the jeelive.ai team, who build their own half of "Continue with JEELIVE.AI".
- **CEO dashboard team:** a separate project that shows the app's numbers.

## Golden ("diamond") rules for every pocket
- Work in small, complete, separate pockets. Work on one pocket never touches another.
- Be very careful with what is already built. No rushing; every pocket has to be perfect.
- **Nothing is deleted from the database.** "Remove" means switch off or blank the number/name; the record stays.
- Use TEST accounts only. The QA learner account is used read-only. No real student or owner record changes.
- After every pocket, run the full check at 390 and 340 width. **If even one test fails, work stops there:** find the real cause, fix it, then run the full check again.
- Only the owner publishes or makes store builds. The app team never touches website switches; they stay Off until the app team says LIVE.
- Work never waits. If a pocket needs something only the owner can give, the next pocket goes ahead, and the question waits until the owner is back.
- Platform goal: the lightest, fastest and most capable platform.

## Core features and experience

### Done in the last session (in preview, and in the publish that followed)
- **Preview fixed after the fork:** the preview still pointed at the old preview address, so every sign-in failed. The cause was an old saved app bundle. It was moved aside (not deleted) and the preview restarted. No app code changed.
- **AITS "Analysis" button:** now a small pill of ruby glass: see-through ruby, a white-and-rose rim, a high gloss and the moving glint. A height limit keeps it a button whatever the screen does, even at the largest phone font size. The real fix for the endless bar on Android (the shine layer growing itself) was already in. Checked at 390, 340 and foldable width (884).
- **Sign-in Quiz card:** a frosted glass pane over a soft rose-to-royal-blue wash with three faint colour circles (ruby, royal blue, teal), so the glass now shows on the white screen. The dark dock, rotating diamond, "QUIZ" and teal tab are unchanged.
- **Get Ready Solution card (papers that offer Solution):** teal card, royal-blue choice row, baby-pink switch. This is the owner's choice, confirmed again.
- **Options two to a row while taking a test:**
  - Typed options now pair (A B / C D) when every option is short: 24 characters or fewer, and no word longer than 9 letters. Longer ones stay one per row, so nothing spills at 340.
  - Cut-picture options already paired.
  - Question text is not shrunk; review screens are unchanged.
- **Contacts ("Dost dhundo"), now in the app:**
  - The card on the Mission tab.
  - The CEO view of the numbers.
  - The new Contacts section on the privacy page (9 sections, dated 8 Dec 2026).
  - Phones may only read contacts; the write permission is blocked.
  - Account deletion already wipes the student's contacts.
- **Two Contacts fixes after the independent tester:**
  - After "Contacts band karo" on one phone, a second phone now sends everything again instead of thinking it was already sent.
  - On return from the phone's Settings, the card checks the permission again, so "Settings kholo" goes away once access is given.
- **CEO numbers:** the app's server answers all four CEO data requests: Rapid Fire guests, Rapid Fire daily, Stories daily and Contacts. A short note for the dashboard team lists them (`/app/plan/ceo_dashboard_note.md`).
- **Checks:**
  - Full check: 127/127, then 130/130 with the Contacts checks added.
  - Independent tester: iteration 196 (the four 9 Dec asks) and iteration 197 (Contacts), all passed.
  - New checks were added to the full check: glass and option pairs, the Contacts card at 390/340, Contacts extras, and the server-side Contacts, CEO and privacy checks.

### Left to do (Phase 1, in this order)
1. **Finish the interrupted full check.** The last full run, after the two Contacts fixes, had 2 failures. Both happened while the preview was being restarted for the owner's publish: "Stories buttons" at 340 could not reach Home after "Gang kholo", and "late data hero" at 390 could not reach the sign-in page.
   - The full check runs again from the start.
   - If the Stories failure comes back with the preview steady, its real cause (the story's close racing the next page) is found and fixed in the test or the app, wherever it lies.
   - Nothing new starts until the run is fully clean.
2. **Home 2x2 grid as glass (owner's ask; nothing else on Home):**
   - Only the four cards in the 2x2 grid on Home change: each becomes a beautiful frosted glass card.
   - A very light baby-pink haze starts in the top-left corner, like fog forming, barely there.
   - Card content, sizes, order, taps and everything else on Home stay exactly as they are. Checked at 390, 340 and foldable width.
3. **Small Contacts leftovers from the independent tester:**
   - The 5,000-a-day limit holds even if two sends arrive at the same moment.
   - The CEO view counts "stopped" correctly.
   - Friend names in the Contacts list are not cut at 340.
   - Each is its own pocket, followed by the full check.
4. **Separate tester for Stories, at 390 and 340:**
   - Covers the Stories row, viewer, slides, owner cards, pictures, mocks, counts and "seen".
   - Every issue found is fixed in its own pocket.
5. **Final deep check:** an independent audit of the whole platform. Every issue is fixed in its own pocket, ending with a clean full check.

### Owner-only tasks
- On an Android phone, open the published app and look at the AITS Today card, AITS Analysis, the sign-in Quiz card and the Get Ready Solution card. Send a screenshot of anything that still looks wrong.
- Make the new store build (Android and iPhone) with Contacts. Contacts can only be fully tested on a real installed build, not in Expo Go or the browser preview.
- Put the Contacts policy text on the website, and fill in Play Data Safety and App Store privacy from the prepared answers.
- Send the W1–W6 request to the website team.
- Pass the CEO dashboard note to the dashboard team.

## User flow
- **Student, AITS:**
  - Takes a test from the AITS card and comes back.
  - The Today card and AITS Analysis show a small glass "Analysis" button that never grows.
  - Inside a test, "Previous" sits next to the star; short options appear as A B / C D.
- **Student, other papers:** on Get Ready, the teal Solution card with the royal-blue row and the baby-pink switch decides whether solutions show.
- **Student, Home:** the same Home as today, with the four 2x2 cards now glass with a faint pink haze in one corner.
- **Student, Mission:**
  - Taps "Dost dhundo" and reads the full sheet, then taps "Haan, contacts do".
  - Gives the phone's permission. If refused, the card asks once more, then offers "Settings kholo".
  - Sees friends already on JEELIVE (Add friend / Challenge) and can invite others through WhatsApp/SMS.
  - Can stop any time with "Contacts band karo".
- **Guest:** taps the glass Quiz card on the sign-in screen to play Rapid Fire without an account.
- **Owner:** owner page and CEO dashboard for counts, Stories and Contacts; publishes and builds.

## UI/UX feel
- The app's look stays as it is today: Stories smooth, Rapid Fire bright and game-like, AITS clean and trustworthy.
- Glass is used only where the owner asked for it:
  - the AITS "Analysis" button
  - the sign-in Quiz card
  - the four Home 2x2 cards
- The glass is light and fast: soft colour behind a frosted, see-through pane, a white rim, gloss and a soft shadow, with no heavy blur.
- Nothing on the test screen is forced smaller. Thumb-sized buttons everywhere; nothing spills at 340 width.
- Student text is Hinglish, like the rest of the app. The owner page and website messages are in English.

## Implementation phases
- **Phase 1 (now, in the fork):** the five items under "Left to do", in that order, each followed by the full check. Nothing else.
- **Phase 2 (alongside the owner's publish/build and the website's reply):**
  - **Live browser arena on TEST accounts,** on a real laptop (Chrome) and a real iPhone (Safari): points 1, 4, 7, 8, 9, 12, 13, 14, 17, bookmark, and Guest N coming back. A LIVE note goes to the website with IST times and screenshots. Only then does the website switch theirs On.
  - **Native Contacts check** on the new Android and iPhone builds: sheet, permission, asking again, Settings, sending in parts, friends, stopping.
  - **"Continue with JEELIVE.AI"**, after the website team delivers W1–W6:
    - **Goal:** a student signed in to jeelive.ai in the phone's browser taps "Continue with JEELIVE.AI" on the app's sign-in screen and is signed in with no phone number or PIN. If not signed in there, the website's sign-in opens in the same sheet. Phone + PIN and guest play stay as today.
    - **Website side, W1–W6:**
      - **W1:** return address `https://jeelive-mobile.emergent.host/api/app/website-return` (a separate one for preview, TEST only). The shared secret stays the existing `APP_SERVER_KEY`, sent as header `X-JL-Relay`.
      - **W2:** `GET https://jeelive.ai/api/app-signin/connect`, with `return_to`, `state`, `challenge` (PKCE S256) and `prompt` (`login` by default, or `signup`).
        - Signed-in student: sent back to `return_to?code=…&state=…`.
        - Not signed in: normal sign-in or sign-up, then the same.
        - The student cancels: `error=cancelled`. Staff or owner: `error=not_student`.
        - Bad address, state or challenge: 400, never a redirect; a limit on attempts per network.
      - **W3:** `POST https://jeelive.ai/api/app-signin/exchange`, server to server only, with `X-JL-Relay`.
        - Body: `{code, verifier, return_to, platform}`.
        - Reply: a new app sign-in (like phone + PIN) and `student: {id, name, mobile}`.
        - The code works once, for 60 seconds, and is used up on the first try. A wrong secret gives 403 and does not use up the code.
      - **W4:** the new sign-in behaves like phone + PIN:
        - It lasts as long.
        - It ends on app sign-out, PIN change, Forgot PIN, owner PIN reset, block or delete.
        - It shows in the website's sign-ins list.
        - It is separate from the browser sign-in; ending one never ends the other.
      - **W5:** the "App: Continue with JEELIVE.AI" switch stays Off until the app team says LIVE.
      - **W6:** only the code and state appear in the URL, and neither appears in logs.
    - **App side, A1–A4:**
      - **A1:** three server steps:
        - start: keeps state, challenge and the app address for 10 minutes
        - return: state usable once
        - sign-in: takes the new sign-in from the website and stores it like phone + PIN
      - **A2:** the button appears only on Android and iPhone, never on the web or the browser arena.
        - Cancelling changes nothing.
        - Staff get a clear message.
        - If the website can't be reached, a message shows and the PIN route stays open.
        - Only one attempt at a time.
      - **A3:** separate Android and iPhone switches (off / TEST / everyone), starting Off.
      - **A4:** testing in three stages, then a LIVE note with IST times and screenshots:
        - every route against a fake website
        - the real website with TEST accounts
        - real iPhone and Android builds
    - **On iPhone:** the first time, the system asks "JEELIVE wants to use jeelive.ai to sign in", which is normal. A student who uses Chrome on iPhone has to sign in to the website separately inside the Safari sheet.
- **Phase 3 (backlog, unchanged):**
  - a permanent sign-out rule for the arena
  - the Solo Sprint final card
  - the owner's Android check
  - TEST checks for Dream/Mission
  - large-scale targets
  - the shared Chip telling screen readers it is "selected"
  - the Friend Code cut off on the Gang tab at 340
  - the real cause of the occasional Auto-Begin failure
  - newcomer onboarding for Rapid Fire contests
  - giving Contacts its own secret lock key instead of sharing the CEO key

## Assumptions (decisions taken without asking)
- **The publish:** it contains everything that was in preview at that moment: the four 9 Dec changes in their glass form, Contacts with the privacy text, and the two Contacts fixes. The full check after the last Contacts fix was interrupted by that publish's restart, so item 1 above reruns it.
- **"2x2 grid":** the four cards in the 2x2 block on Home. The haze is baby pink, top-left corner only, very faint. Nothing else on Home changes, including colours elsewhere, text, icons, sizes and taps.
- **Solution card:** teal card, royal-blue row, baby-pink switch, on every paper where the website offers Solution. The website does not offer it on AITS, so AITS never shows it.
- **Option pairing:** only while taking a test. Shortness is decided by the option's own text, so long words are never squeezed.
- **AITS button height limit:** a safety net only. The real fix stays in the shine layer. The limit leaves room for the largest phone font size.
- **Quiz card glass:** made with soft colour and see-through layers, without real blur, to stay light and fast.
- **Old online picture links:** the old /brand links stay switched off. The app never calls them and uses its own built-in pictures. The two old server checks that still expect them are left out of the full check rather than switching the links back on.
- **Contacts:**
  - On for everyone on both phones.
  - Read-only permission.
  - Switchable off without a new build.
  - The owner accepted the Apple 5.1.2, DPDP and Play "prominent disclosure" risk ("if Apple rejects, we remove it").
  - The secret lock key is shared with the CEO key for now. Changing it would lock existing stored numbers, so it moves to Phase 3.
  - The ask counter belongs to the phone (the permission is the phone's), not to each account.
- **CEO dashboard:** the app's data is ready. Any missing panel is the dashboard team's work, handed over through the note.
- **Phase 2 sign-in:** nothing is built before the website delivers W1–W6. The existing `APP_SERVER_KEY` is the shared secret.
- **Website switches:** all stay Off until the app team says LIVE.
