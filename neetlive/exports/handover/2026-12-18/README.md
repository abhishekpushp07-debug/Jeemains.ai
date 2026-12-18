# Data the Witcircle app gives neetlive.ai: the guide

*Written 17 Dec 2026 by the Witcircle app team. This guide travels as `README.md` in `NEETLIVE_Data_Handover.zip`.
Exact counts are in `manifest.json` (made fresh with each export).*

## In one line
neetlive.ai builds NEET accounts and tests. The app gives you the **shared NEET chapter list**, its **checked NEET
question cards** with pictures (optional, for a website quiz or question practice), and **live access to Rank and
colleges**. It gives no student data and no keys inside files.

## 1. What is in the zip

| File | What it is | Needed? |
|---|---|---|
| `chapters.json` | The 84 NEET chapters: subject (Physics, Chemistry, Biology shown as Botany / Zoology), NCERT order, class 11 / 12, key | **Yes: use these names everywhere** |
| `cards/<subject>__<chapter>.json` | Every NEET card a student can play today, with answer key, explanation, picture or diagram, source and credit | Only if you show a quiz or practice |
| `held_cards.json` | Cards held back (ids and reasons only). Never show them until a person checks them | Read it, don't show them |
| `pictures.json` | Each card picture: id, size, credit, licence, and the path on the app server | With the cards |
| `fetch_pictures.py` | Fetches the pictures once into `pictures/` from the app server | With the cards |
| `sources.json` | Cards per source, each cleared for public use (17 Dec 2026) | Read once |
| `APP_TEAM_REPLY_P108.md` | The app team's answers to Phase 108: server address, headers, `/meta`, Experimental Skills | Read once |
| `manifest.json` | Counts, plus a SHA-256 for every file | Check it after unzipping |

## 2. The chapter list: the shared language (most important)
- **Use exactly these chapter names and subjects on every test, question, result and analysis you serve.** Biology chapters
  carry `subject: "Biology"` and `shown_as: "Botany"` or `"Zoology"`. Your tests may show Botany and Zoology as subjects;
  keep the chapter name the same.
- Why: after a test, the app opens "practise this weak chapter" in its Quiz by matching your chapter name to this list. A
  different spelling (say "Units and Measurement" instead of "Units & Measurements") breaks that link.
- Questions that cover more than one chapter may name a list of chapters. Use `class` (11 / 12) for `class_level` on your
  chapter tests.
- New chapter, or a renamed one? Write to the app team first. This list changes only in writing (the contract rule).

## 3. The question cards (optional)
- **What:** short NEET recall questions (four options, one answer, about 20 seconds each), checked by automatic checks and
  one AI check. Held cards are already left out. Fields: `id`, `subject`, `part`, `chapter`, `class`, `topic`, `prompt`,
  `options`, `answer` (index of the right option), `explain`, `formula`, `diagram` (Biology vector drawing or `picture`),
  `reveal`, `year` (past-paper year), `source` (id, tier, credit, url), `provenance` and `review_status`.
- **Keep private:** answer keys and explanations never go into a public list or page source. Show the answer only after
  the student answers.
- **Same id everywhere:** keep the card `id` as your own id, so a report on a card can be traced back.
- **Public use: all cleared (the owner, 17 Dec 2026).** Every card in `cards/` may be shown publicly on neetlive.ai:
  - **Witcircle's own cards:** cleared.
  - **NTA past-paper questions (`neet-pyq-examside`):** cleared, under the owner's agreement with examside.
  - **NCERT exemplar questions and NCERT figures:** cleared, under the owner's agreement with NCERT.
  - **Wikimedia Commons pictures:** cleared, shown clean with no credit text on the card. Pictures with
    `credit_needed: true` in `pictures.json` (their authors' licence is CC BY or CC BY-SA) are listed on one "Picture
    credits" page, linked from the quiz footer; a linked page satisfies those licences. Public-domain and CC0 pictures need
    none. When an author gives the owner permission, the next package marks their pictures `credit_needed: false`.
- **Pictures:** run `python fetch_pictures.py https://<app server address>` once. The owner gives you the address. Then serve the pictures
  from your own storage; never hot-link the app server from student pages.
- **Biology diagrams** (heart, nephron, flower) are vector definitions inside the card (`diagram.kind` heart / nephron /
  flower). Draw them as SVG; the 25 Oct `neetlive-content.zip` has the reference drawing code.

## 4. Rank, colleges and cutoffs: read live, never copy
The app owns Rank. Show it as served, never store a copy, and never recompute it. All of these are on the app server,
answer JSON, and need two headers: `X-WC-Build: 1` and `X-WC-Type: neet.12` (or `neet.11`).

| Request | Gives |
|---|---|
| `GET /api/rank/neet` | NTA's official marks-to-rank tables 2024–2026, with source pages |
| `POST /api/rank/neet/estimate` | Marks or percentile to an All India Rank range |
| `GET /api/rank/x/neet/meta` | Colleges, home states, categories, quotas and sources for the college tools |
| `POST /api/rank/x/neet/predict` | The college list for a student's marks or AIR, category, home state and state rank |
| `POST /api/rank/x/neet/estimate`, `/college`, `/branch`, `/compare` | Rank range, one college's seats round by round, the cut-off by course, and the side-by-side compare |

- The college tools answer `423 "SOON"` until the owner turns the college tools switch on.
- AIR, state merit rank and UT rank are different numbers. Show the rank type the answer gives; never swap one for another.

## 5. Students: what is not in the zip
- **No student data:** no names, phone numbers, sessions or progress. Accounts are yours (the prompt's part on accounts).
- **Quiz progress stays on the app server.** When a NEET student signs in through neetlive.ai, the app links its Quiz
  progress to your account id itself. You need to do nothing except keep each account's `uid` stable for ever.
- Moving earlier NEET learner records needs the owner's written permission and goes through a separate private path. It
  never travels in this zip.

## 6. Keys and addresses
- The shared server key (APP_SERVER_KEY, sent as `X-JL-Relay`) and the app server's address come from the owner
  privately: never in a file, a chat or a repository.
- Your staging and live keys go back the same way and are entered on the app server's secure settings.

## 7. Refreshing the data
The app team makes a new export with `python neetlive/tools/export_handover.py` (read-only; nothing in the database
changes). Replace your copy from the new zip by card `id`. A card missing from a newer export has been held or retired:
stop showing it. Never delete your own history of it.
