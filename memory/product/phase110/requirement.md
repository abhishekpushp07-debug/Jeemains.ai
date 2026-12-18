# Phase 110 · NeetLive Quiz (the Witcircle Quiz cards as public practice)

> **PARKED, 19 Dec 2026 (owner: "Quiz hi Rapid Fire hai").** The Quiz is the app's Rapid Fire. NeetLive keeps JeeLive's model: the existing Quiz / Rapid Fire button opens the app's own NEET Rapid Fire, in the browser via `REACT_APP_RAPID_FIRE_ARENA_URL` or on Android via `REACT_APP_PLAY_STORE_URL`. Both are empty today, so the button stays hidden. Nothing in this file is built unless the owner asks for an on-site Quiz later. The v2 card package stays private and unused.

Phase version: phase-110
Context (18–19 Dec 2026): the owner cleared all four card sources for public use on neetlive.ai (`manifest.json` › `public_use`, 17 Dec 2026). The app team's v2 package replaces v1 and was checksum-verified (91/91). It contains:
- 11,199 cards across 84 open chapters: Botany 3,529, Physics 2,675, Zoology 2,625, Chemistry 2,370;
- 1,220 pictures, of which 919 carry `credit_needed: true` (CC BY / BY-SA, one-line credit under the picture);
- 1,798 cards that stay held on quality (not in the package).

The package is at `memory/neetlive/incoming/pkg_v2/` (gitignored: it holds answer keys). Card fields are `id, subject, chapter, topic, prompt, options[4], answer (index), explain, formula, provenance, review_status, class`.

Pictures are served by the app server at `/api/rf/pictures/<id>?v=<sha>`. On 19 Dec a read-only check got 200 image/webp from both the live host `https://jeelive-mobile.emergent.host` and the testing host.

The owner's word for these cards is **Quiz**: they are the Witcircle Quiz feature's cards (owner, 19 Dec 2026). The name "Witcards" is NOT used anywhere, because it is easy to confuse with the separate Wit Card partner app (Phase 105). NeetLive already has a hidden "Quiz" entry, the header Quiz orb and the bottom tab "Quiz" (`RapidFireMark`, `lib/rapidFire.js`); today it points to the external Rapid Fire and stays hidden while that is Off. This phase makes that same Quiz entry open NeetLive's own Quiz when the Quiz switch is On. The app's own cards are not expert-reviewed yet (`pilot_review_pending`).

**CTO decisions:**
- The cards reach a database only through an **owner upload** of the package in Super Admin. The keys never sit in git, and production gets its data the same way the preview does.
- Pictures are copied once into NeetLive's own media storage, after a checksum check.
- The answer and explanation come from the server **only after** the student answers.
- Practice is open without sign-in. Signed-in students also keep a light per-chapter count.
- The section is Off until the owner has imported and switched it On.

Product definition: `../overview.md`.

## Overall goal
A student on neetlive.ai can open Quiz, pick a subject and chapter, and practise one card at a time:
1. tap an option;
2. instantly see right or wrong with the explanation and formula;
3. see each picture with its credit where required;
4. report a card that looks wrong.

After a test, each weak chapter in the result offers "Is chapter ka Quiz". The owner imports new packages safely, sees counts and reports, and controls the switch. Nothing else on the site changes while the switch is Off.

## Functional requirements
- REQ-716 [event] When the owner uploads a Witcircle package zip in Super Admin › Quiz, the system shall first verify:
  - every manifest checksum;
  - `public_use` present;
  - `includes_student_data: false` and `includes_keys: false`;
  - the card schema (4 options, a valid answer index, a known chapter key).
- REQ-717 [unwanted] If any check in REQ-716 fails, then the system shall refuse the whole package with a plain Hinglish reason and change nothing.
- REQ-718 [event] When a verified package is imported, the system shall upsert the cards by `id` (idempotent):
  - cards absent from the new package are marked hidden, never deleted;
  - held card ids are recorded and not shown;
  - the import is recorded with counts, package checksum and time.
- REQ-719 [event] When the import fetches pictures, the system shall get each one once from the app server address (the owner-set `WITCIRCLE_APP_API`, or the live host by default), check it against the package's `sha`, and store it in NeetLive's own media storage.
- REQ-720 [unwanted] If a picture fetch fails or its check differs, then the system shall hide only the cards using that picture and list them for the owner. A re-import retries only the missing pictures.
- REQ-721 [state] While the Quiz switch is Off (the default) or no package has been imported, the system shall show no Quiz tile, link or page of its own, the existing Quiz orb / tab shall behave exactly as today (hidden while Rapid Fire is Off), and every NeetLive Quiz student route shall answer the calm off state.
- REQ-721b [state] While the Quiz switch is On with cards imported, the existing header Quiz orb and bottom tab "Quiz" shall open NeetLive's own `/quiz`, with their testids unchanged.
- REQ-722 [event] When a visitor opens Quiz, the system shall list the 4 subjects and their chapters (the 84 app chapters with card counts, in the package's NCERT order, with class 11/12).
- REQ-723 [event] When a visitor opens a chapter, the system shall serve cards one at a time with prompt, options, formula hidden and picture only. The list and card APIs and the page source shall never contain `answer` or `explain`.
- REQ-724 [event] When the visitor taps an option, the system shall check it on the server and return right/wrong, the correct option, the explanation and the formula.
- REQ-725 [always] Answer checks shall be rate-limited per IP / student, and there shall be no bulk endpoint that returns answers.
- REQ-726 [always] A picture with `credit_needed: true` shall show its one-line `credit` in small text directly under the picture, wherever the card appears. Pictures without that flag shall show no credit line.
- REQ-727 [state] While a student is signed in, the system shall keep a per-chapter count of cards attempted and correct, shown on the chapter list.
- REQ-728 [always] Practice without sign-in shall work fully, with no prompt to sign in on every card. A single quiet "sign in to save progress" line is allowed.
- REQ-729 [event] When a visitor presses "Galti batao" on a card, the system shall save a report (card id, a reason from a short list, optional ≤ 300-character note, no personal data). The owner shall see it in Super Admin › Quiz › Reports, and can mark it seen or hide that card.
- REQ-730 [event] When a NEET result's chapter analysis shows a weak chapter whose `app_chapter` has Quiz, the system shall show "Is chapter ka Quiz" linking to that chapter.
- REQ-731 [unwanted] If a weak chapter's `app_chapter` is null or has no cards, then the system shall show no Quiz link for it.
- REQ-732 [always] Quiz screens shall:
  - use NeetLive's design in Hinglish, with a small credit "Quiz cards: Witcircle";
  - work at 340 / 390 / 1440, light and dark, with 0 console errors;
  - meet the accessibility rules of Phase 103b;
  - load light: the cards page JS within the weight budget, cards fetched in small pages, pictures lazy-loaded, sized and cached.
- REQ-733 [always] The Quiz hub (not every card) shall be in the sitemap only while the switch is On. No answer or explanation text shall ever appear in a crawlable page.
- REQ-734 [always] The owner Quiz screen shall be owner-only (student 403, signed-out 401). It shows the upload, the last import, counts by subject / source / chapter, the held count, the picture status, the reports and the switch.
- REQ-735 [event] When the owner presses "Credit list (Excel)", the system shall download an .xlsx of the 919 pictures that need a credit (picture id, title, credit, licence, source page, the cards using it).
- REQ-736 [always] Student Choice, the paper player, results, scores, response bodies (outside the new routes and the additive weak-chapter link) and testids shall stay unchanged. JeeLive shall have no Quiz.

## Quality requirements
```
Q-112 Tag: Security.AnswerLeak
     Scale: answer / explain values reachable before an answer (list/card APIs, page source, build files, sitemap, logs)
     Meter: new suite quiz_iso110 + build/source scan
     Must: 0
     Plan: 0
Q-113 Tag: Correctness.Import
     Scale: cards whose stored prompt/options/answer/explain/picture differ from the package, plus non-idempotent re-imports
     Meter: quiz_iso110 on disposable DBs (import twice, compare)
     Must: 0
     Plan: 0
Q-114 Tag: Compliance.Credits
     Scale: credit_needed pictures shown without their credit line, or credit lines on pictures that do not need one
     Meter: walk + DOM check over every picture card in a TEST import
     Must: 0
     Plan: 0
Q-115 Tag: Performance.CardSpeed
     Scale: p95 of the card answer check and of the next-card fetch on the preview
     Meter: small paired load (≤ 200 virtual students)
     Must: ≤ 300 ms
     Plan: ≤ 150 ms
Q-116 Tag: Regression.Unchanged
     Scale: failing guards / e1_tests / smoke104 / parity107 / site_flags_real / crosswalk / JeeLive suites; speed of existing student paths > +5 %
     Meter: full regression + A/B
     Must: 0
     Plan: 0
```
