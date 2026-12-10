### Owner ke liye (short)

- Yeh **naye app ki team ke liye poori kitaab** hai: naya app jisme **Rank**, **Rapid Fire** aur **Stories** honge, JEELIVE jaise hi screen, wahi shabd, wahi number. Sirf naam, logo aur brand alag.
- **Stories** ka mechanism bilkul JEELIVE jaisa (ring, full screen, tap, hold, swipe), par content naya aur fixed: Class 11 aur 12 ke top 200 formulae aur top 200 concepts. Roz nahi badalta (Part 9).
- Kitaab ke saath **data package** hai (saare sawaal, Rank ki files, pictures, sounds, fonts) aur ek **live feed**, jisse naye app ka data JEELIVE ke saath apne aap update hota rahega.
- **Students ka sharing** (ek hi phone + PIN dono apps mein) bana hua hai par **dono taraf se band** hai, jab tak dono teams shared tests pass nahi kar letin. Feed bhi band hai. Dono aap "Partner app" page (`/api/owner/partner`) se on karenge.
- Kisi student ka data kabhi bulk mein nahi jaata. Student sirf apne pehle sign-in par doosre app mein aata hai. PIN kabhi save, log ya dikhaya nahi jaata.
- Database se kuch delete nahi hota: koi card hata to woh "retired" ban kar rehta hai.
- **GitHub poora mat dena.** Usme aur uski history mein JEELIVE ke tests aur notes hain, jinme asli jeelive.ai accounts ke phone + PIN hain (aapka apna QA account bhi). Naye team ko **code pack** do: usme sirf teen features ka saaf code hai, har file ke saath TAKE / CHANGE, aur woh check kiya hua hai ki koi key, PIN ya phone number na ho.
- Aapka kaam: (1) mission, kitaab, code pack aur package ke 7 din wale link naye team ko dena (Part 8.5), (2) unka staging address aur keys "Partner app" page par daalna, (3) shared tests pass hone ke baad switches on karna, (4) Publish karna.

### Who this book is for

The team that builds **the new app**: an app with JEELIVE's **Rank**, **Rapid Fire** and **Stories**, with the same screens, words, numbers, pictures, sounds and motion, and its own name, logo and brand. Stories keep JEELIVE's mechanism exactly, with the new app's own fixed content (Part 9). Also JEELIVE's owner, who switches the shared parts on.

It was written on {{TODAY}} by JEELIVE's app side. A large part of it is **copied out of JEELIVE's code and live data by programs**, not retyped. That covers every text on screen, every rule's own note, every fixed number, every table and every file. If this book and JEELIVE's app ever disagree, the app is right and the book has a mistake: tell JEELIVE.

## 0.1 What you get

| What | Where | What is in it |
| --- | --- | --- |
| The mission | `JEELIVE_Partner_App_Mission.pdf`, and `MISSION.md` | The work in short: what to build, what "done" means, where everything is, what to take from JEELIVE's code. Read it first |
| This book | `{{BOOK}}.pdf`, and the same text in one plain file `BOOK.md` | How every screen works, every rule and number, the contracts, the NEET brief, the finish list. Appendices A–E: everything on screen and in the data, copied from the code |
| Pictures | `shots/` in the book's ZIP | JEELIVE's screens at 390 × 844 (a normal phone) and 340 × 720 (a small phone), taken from JEELIVE's web preview with a guest and a TEST account |
| Examples | `examples/` in the book's ZIP | JSON of real cards, a day of All India Rapid, every Rapid Fire table, the Rank files' index, the feed's and the sharing door's requests and answers, the Stories content file with 13 checked items |
| Data package | `JEELIVE_Partner_Package.zip` | Every dataset as JSON and CSV, every Rank file, every picture, sound and font, with `manifest.json` and `SHA256SUMS` (Part 5.9). Built from the live data when the owner asks |
| Code pack | `JEELIVE_Partner_Code.zip` | JEELIVE's own code for the three features, and nothing else: every file marked TAKE or CHANGE (`FILES.md`), and the seams to write yourself (`SEAMS.md`: sign-in, API client, analytics, the owner's sign-in) |
| Live data feed | `/api/partner/v1/feed/…` on JEELIVE's server | The same data, kept up to date: versions, changes, signed messages (Part 5) |
| Shared students | `/api/partner/v1/students/verify`, and the same door on the new app's server | One phone and PIN in both apps, at a student's first sign-in (Part 6) |

The book and the package reach the new team by a **link that works for 7 days**, made by the owner on the "Partner app" page (Part 8.5). Nothing here is a password, a key or a student's data.

**JEELIVE's code comes as the code pack**: only the three features' code, at JEELIVE's paths. Take a file as it is where its `FILES.md` says TAKE; change it where it says CHANGE; write the seams of `SEAMS.md` yourself. The book stays the measure: whatever the new app is built from, it must match the book. Paths, file names and route names of JEELIVE are given so that anything can be checked; the new app may name its own files freely. If you also have JEELIVE's GitHub, take from it only the files in the code pack's `FILES.md` (the mission says why).

## 0.2 The rules for the new app

1. **The same words.** Every text a student reads is in Appendix A, word for word, Hinglish as it is ({{SCREEN_TEXTS}} texts on {{SCREEN_FILES}} screen files). Only the {{BRAND_TEXTS}} texts that name JEELIVE change to the new app's name (listed at the start of Appendix A).
2. **The same numbers.** Card counts, timers, rewards, levels, limits and seats are those of Part 2 and Appendix B. Tables (store, avatars, quests, badges, cups…) come from the feed, never retyped.
3. **The same look.** Colours, fonts, pictures, sounds and motion of Part 7. When a phone asks for reduced motion, the motion rests as in JEELIVE.
4. **Both phone sizes.** Every screen fits at 390 × 844 and at 340 × 720, with nothing cut and nothing overlapping. The pictures show both.
5. **Its own world.** The new app keeps its own Rapid Fire progress, coins, diamonds, friends, gangs and boards. They are never mixed with JEELIVE's. A shared world is Phase 3, only if the owner decides.
6. **Students only one at a time.** A student comes from one app to the other only through Part 6, only at their own first sign-in. There is never a list of students, never an export. The PIN is never stored in plain form, never logged and never shown. It goes only from the student's phone to the app they are signing in to, and from that app's server to the server of the app that holds the account, for one check.
7. **Keys only on servers.** The feed key, the message secret and the sharing keys live on the new app's server. Never in the app, a browser or a log.
8. **Nothing is deleted.** A card, a table row or a file that goes away is **retired**. It stays, marked, because old results point to it (Part 5.4).
9. **NEET Rank is built only from official data** (Part 4). JEELIVE has no NEET Rank tool to copy.
10. **Rapid Fire never asks anyone to sign in to play** (guests, Part 2.1).
11. **Stories are fixed.** The same slides in the same order for every student, every day. Only the teachers' corrections and additions change them (Part 9).

## 0.3 How the book is laid out

- **Part 1:** the new app at a glance, every route and screen.
- **Part 2:** Rapid Fire: every mode and every rule with its numbers.
- **Part 3:** Rank: every tool, every exam and where its data comes from.
- **Part 4:** NEET Rank: what to build, and where every field must come from.
- **Part 5:** the live data feed and the data package.
- **Part 6:** shared students: the two doors, the limits, the tests both sides pass.
- **Part 7:** the look: colours, fonts, pictures, sounds, motion.
- **Part 8:** the finish list, Phase 2, the messages for the new team and the website team, and the privacy paragraph.
- **Part 9:** Stories: JEELIVE's mechanism number by number, the new content, its file, reading and resuming, and the owner's page.
- **Appendix A:** every screen file's notes and texts, word for word. **B:** every server module's notes, fixed values and messages. **C:** every route of JEELIVE's server for the three features. **D:** the datasets in full. **E:** every picture, sound and font.

## 0.4 The three phases

| Phase | Who | What | State on {{TODAY}} |
| --- | --- | --- | --- |
| 1 | JEELIVE's app side | This book, the package, the live feed, JEELIVE's half of shared students, the privacy paragraph | **Done.** The feed and both sharing directions are **off** until switched on |
| 2 | The new team, then the owner | Build the new app; run against JEELIVE's preview; pass the shared tests (Part 6.7); the owner switches the feed and sharing on; the owner publishes JEELIVE so its production server has them | Waits for the new team |
| 3 | Only if the owner decides | One shared Rapid Fire world; the jeelive.ai website's own sign-in joining the sharing; a NEET Rank tool in JEELIVE too | Not started |
