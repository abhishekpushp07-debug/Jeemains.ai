# Part 8 — The finish list, the messages and the privacy paragraph

## 8.1 Done when (the new app)

- [ ] Every screen of Part 1, with every text of Appendix A word for word (brand texts changed only).
- [ ] Every number of Part 2 and Part 3; every table read from the feed.
- [ ] Guests play without signing in; the guest door on what needs an account.
- [ ] Every screen at 390 × 844 and at 340 × 720 with nothing cut, in JEELIVE's colours, fonts, pictures, sounds and motion; reduced motion rests.
- [ ] The package checked with `sha256sum -c SHA256SUMS`, loaded, and the feed continued from its `feed_version`.
- [ ] The feed client of Part 5: messages checked and answered 2xx, `/versions` every 15 minutes, versions applied all or nothing, `/applied` and `/failed` sent; retired items kept.
- [ ] The sharing door of Part 6.3 and the call of Part 6.2; the 5-try limit; no PIN in any log or store.
- [ ] Every shared test of Part 6.7 passes against JEELIVE's preview, with TEST accounts.
- [ ] NEET Rank of Part 4, if built, with every number sourced.
- [ ] Keys only on the new app's server.
- [ ] Stories of Part 9, with its own list (9.8).

## 8.2 Phase 2, step by step

1. The new team builds the new app and its server against JEELIVE's **preview**, and loads the package: Rank and Rapid Fire first, then Stories (Part 9), whose top button opens Rapid Fire.
2. They give JEELIVE's owner: their staging feed-message address, their sharing door's address and their sharing key.
3. The owner, on the "Partner app" page of JEELIVE's preview: under "Live data feed" puts in the message address, presses "Make a new partner key" and "Make a new signing secret" (each shown once: they go to the new team's server) and switches the feed on; under "Shared students" puts in their check address and key and presses "Make a new sharing key (for their server)".
4. Both teams run the shared tests of Part 6.7. The owner switches each sharing direction on only when they pass.
5. The owner compares the two apps side by side on a real Android phone and a real iPhone.
6. The owner publishes JEELIVE (so its production server has the feed and the doors) and does step 3 again on production. The new app goes to the stores.

## 8.3 The message for the website team (jeelive.ai)

> JEELIVE's app is getting a partner app with Rank, Rapid Fire and Stories. A student of either app will sign in to the other with the same phone and PIN, only at their own first sign-in. Never in bulk. For JEELIVE's half we need two small things from the website, both called only by JEELIVE's app server with its relay key:
>
> 1. **`GET /api/app-relay/phone-status?phone=<10 digits>`** → `{"data": {"known": true | false}, "meta": {"api_version": "1"}}`: does this number have a jeelive.ai account. Relay key only, never answered to a browser. JEELIVE calls it only after your `/auth/phone` has answered 401, so that a JEELIVE student's wrong PIN is never sent to the partner app.
> 2. **`X-JL-Channel: partner`** on `POST /api/auth/phone/signup` from JEELIVE's server (with the relay key): make the account as usual and record its sign-up channel as **"partner app"**. JEELIVE's server then sets the name with your usual `PUT /api/profile/display-name`.
>
> Nothing else changes: your sign-in, wrong-PIN counting and messages stay as they are. Until both exist, JEELIVE asks nobody. Your own sign-in page joining the sharing is for later (Phase 3), after your team builds the same check.

## 8.4 The message for the new app's team

> Welcome. Start with the mission (`JEELIVE_Partner_App_Mission.pdf`, short). Everything you need to rebuild Rank, Rapid Fire and Stories exactly is in the book (PDF, or `BOOK.md` with the same text), the data package and the code pack (JEELIVE's own code for the three features, and nothing else); each comes by a link that works for 7 days. Then the book's Part 0. The rules that matter most: the same words (Appendix A) and numbers (Part 2), your own Rapid Fire world, keys only on your server, nothing deleted (retired instead), NEET Rank only from official data (Part 4).
>
> Stories keep our mechanism exactly, with your own fixed content: the top 200 formulae and concepts of Class 11 and Class 12, checked by two teachers each (Part 9; the content file's shape and 13 checked items are in `examples/stories_examples.json`).
>
> To stay up to date, build the feed client of Part 5 and give JEELIVE's owner your message address. For shared students, build the door of Part 6.3 and give the owner its address and your key. Both stay off until we pass the shared tests of Part 6.7 together, on JEELIVE's preview and your staging, with TEST accounts only.
>
> Questions about anything in the book go to JEELIVE's owner, who passes them to JEELIVE's app side.

## 8.5 For JEELIVE's owner: the 7-day links

On the "Partner app" page (`/api/owner/partner`): under "Build guide", the buttons "Mission (PDF) link", "Book (PDF) link", "Book text (.md) link", "Pictures + example data (ZIP) link" and "Code pack (ZIP) link"; under "Data package", "Build the package now" (a minute or two, from the live data at that moment), then "Make a 7-day download link". Each link works for **7 days** and is shown once; a new one can be made at any time. Send the links to the new team; they are not passwords, but anybody with a link can download until it ends. Give them the code pack, **not JEELIVE's GitHub**: the repo and its history hold JEELIVE's tests and notes with the sign-in details of real accounts.

## 8.6 The privacy paragraph (both apps)

JEELIVE's privacy policy (version {{PRIVACY_VERSION}}, section "Account and sign-in") says, and the new app's policy says the same with the names swapped:

> {{PRIVACY_PARAGRAPH}}
