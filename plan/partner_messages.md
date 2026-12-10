# Partner app: the two messages (10 Dec 2026)

The same text as the book's Part 8.3 and 8.4 (/app/handoff/partner_book/parts/80_finish.md), copied from it by script. The owner sends them with the 7-day links from /api/owner/partner.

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
