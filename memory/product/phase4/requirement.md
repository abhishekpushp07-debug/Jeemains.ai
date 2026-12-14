# Phase 4: The subject feature and the Wit Card (design, viewer, format, checker, a small sample)

**Version:** phase-4
**Goal:** Physics, Chemistry and Mathematics / Biology all open one shared subject feature:
- Class 11 / Class 12 tabs → chapters → subtopics listed → that chapter's **Wit Cards**
- favourites, and a seen count
- each Wit Card beautifully presented with a **diagram**, the **exam shortcut / trick** and the **exam insight** (the hook)

This phase also fixes the **Wit Card content format** and builds its **automatic checker** and **ChatGPT prompt kit**, so the content stage at the end can fill every chapter. It ships only a **small hand-written sample: no Universal Key**. Context: [overview](../overview.md) (F-40, F-44).

## Pockets (a–z)
- a. Phase 3 carry-over fix: the per-IP limit trusts only the ingress-added hop (not a client X-Forwarded-For)
- b. Wit Card format `witcard.v1` (JSON schema)
- c. Diagram format (a small vector spec drawn by the app, theme-aware)
- d. Formula rendering (LaTeX → SVG at import, coloured by theme)
- e. Content checker (schema, ids, LaTeX, diagram bounds, duplicates, length limits)
- f. Import command (idempotent, by card id)
- g. ChatGPT prompt kit: one prompt per chapter + file format + 3 examples
- h. Cards API: chapter cards (one gzip payload, ETag)
- i. Favourites API (cards and chapters), guest + account, merge-registry plug-in
- j. Seen API (per card), merge-registry plug-in
- k. Subject page: header + Class 11 / Class 12 tabs
- l. Chapter list (Biology grouped Botany / Zoology)
- m. Chapter page: subtopics listed
- n. Chapter page: cards entry + seen count + "Soon" state
- o. Card viewer: deck, swipe, position "n / N"
- p. Card layout: title, subtopic, concept, diagram, formula
- q. Card layout: "Exam shortcut" and "Exam insight" sections
- r. Favourite star on cards and chapters
- s. Subject favourites view
- t. Subtopic filter in the viewer
- u. Hand-written sample, Physics (Class 11 "Laws of Motion"): 10 cards
- v. Sample, Chemistry (Class 11 "Some Basic Concepts of Chemistry"): 10 cards
- w. Sample, Mathematics (Class 12 "Integrals"): 10 cards
- x. Sample, Biology (Class 11 "Cell: The Unit of Life"): 10 cards
- y. Speed + offline cache of opened chapters
- z. Fit 390 / 340, both themes + Phases 1–3 regression

## Functional requirements
- REQ-177 [event] When the student taps the Physics, Chemistry, Mathematics or Biology tile on Home, the system shall open that subject's page with two tabs, "Class 11" and "Class 12". (REQ-59's "Jald aa raha hai" is superseded)
- REQ-178 [event] When the subject page opens, the system shall show the Class 11 tab first, or the tab the student used last for that subject.
- REQ-179 [always] Each tab shall list that subject's chapters for that class and exam, in backbone (NCERT) order, each with its name, subtopic count and Wit Card count (or "Soon").
- REQ-180 [state] While the subject is Biology, each tab shall group chapters under "Botany" and "Zoology".
- REQ-181 [event] When the student taps a chapter, the system shall open the chapter page listing all of its subtopics.
- REQ-182 [state] While a chapter has Wit Cards, the chapter page shall show "Start Wit Cards" with "seen X / N".
- REQ-183 [state] While a chapter has no Wit Cards yet, the chapter page shall show the subtopics and the note "Wit Cards jald aa rahe hain".
- REQ-184 [event] When the student taps "Start Wit Cards", the system shall open the card viewer at the first unseen card.
- REQ-185 [event] When the student taps a subtopic that has cards, the system shall open the viewer filtered to that subtopic.
- REQ-186 [event] When the student swipes left or right in the viewer, the system shall move to the next or previous card and update "n / N".
- REQ-187 [always] Every Wit Card shall show its title, its subtopic, the core idea, the "Exam shortcut" section and the "Exam insight" section.
- REQ-188 [state] While a card has a diagram, the viewer shall draw it as crisp, theme-coloured vector art on a glass plate.
- REQ-189 [state] While a card has a formula, the viewer shall show it typeset (fraction bars, powers, Greek letters), coloured royal red (dark) or royal blue (light).
- REQ-190 [event] When a card has been on screen for 2 seconds, the system shall mark it seen.
- REQ-191 [event] When the student taps the star on a card or a chapter, the system shall add it to favourites, or remove it if already there.
- REQ-192 [event] When the student taps "Favourites" on the subject page, the system shall show that subject's favourite chapters and cards.
- REQ-193 [state] While the student has no favourites in that subject, the favourites view shall show "Star a card or chapter to keep it here".
- REQ-194 [event] When a guest signs up or signs in, the system shall merge their favourites and seen cards into the account exactly once.
- REQ-195 [always] The subject pages, chapter page and viewer shall use Home's theme, the lucid glass kit and royal red / royal blue text. (Theme families rule)
- REQ-196 [always] A Wit Card file shall be accepted only if every card passes the checker: schema `witcard.v1`, known chapter and subtopic ids, LaTeX that compiles, diagrams within bounds using allowed shapes, length limits, and no duplicate within or across chapters.
- REQ-197 [unwanted] If a card fails the checker, then the import shall skip that card, keep the others, and list each failure with its card id and reason.
- REQ-198 [event] When the same file is imported again, the system shall add zero duplicate cards.
- REQ-199 [always] The prompt kit shall hold one ready prompt per chapter (both exams), the file format and three example cards, so the owner can produce cards with his own ChatGPT.
- REQ-200 [always] The sample shall be 10 hand-written, checked cards in each of: Physics 11 "Laws of Motion", Chemistry 11 "Some Basic Concepts of Chemistry", Mathematics 12 "Integrals", Biology 11 "Cell: The Unit of Life". Each shall have a diagram, an exam shortcut and an exam insight, and claim no PYQ counts or statistics. (interpreted: owner's "Universal Key at the end")
- REQ-201 [unwanted] If the student opens a chapter they already opened while offline, then the system shall show its subtopics and cards from the device cache.
- REQ-202 [unwanted] If the student opens an unopened chapter while offline, then the system shall show "Connect once to load this chapter".
- REQ-203 [always] The per-IP wrong-try limit shall use only the client address set by the ingress, never a value the client can forge. (Phase 3 audit fix)

## Quality requirements
```
Q-29 Tag: Performance.ChapterOpen
     Scale: ms from tapping a chapter to its subtopics drawn (warm server)
     Meter: browser timing, 10 trials
     Must: 600
     Plan: 250
```
```
Q-30 Tag: Performance.Swipe
     Scale: long tasks (>50 ms) while swiping 10 cards with diagrams and formulas
     Meter: browser performance observer, 3 trials
     Must: 3
     Plan: 0
```
```
Q-31 Tag: Lightness.ChapterPayload
     Scale: KB (gzip) of a 120-card chapter payload (projected from the sample's average)
     Meter: curl gzip size of a sample chapter × (120 / sample size)
     Must: 250 (estimate)
     Plan: 120 (estimate)
```
```
Q-32 Tag: Content.Accuracy
     Scale: factual, formula or diagram-label errors across the 40 sample cards
     Meter: tester review against NCERT
     Must: 0
     Plan: 0
```
```
Q-33 Tag: Look.CardBeauty
     Scale: owner-level verdict that a card feels "okay, this was very helpful" and beautiful
     Meter: tester's design judgement now (owner sees it at the end)
     Must: no layout, legibility or clutter faults
     Plan: each card reads in about 15 s with one clear hook
```
```
Q-34 Tag: Layout.Fit
     Scale: cut or overlapping texts, diagrams or controls on all Phase 4 screens at 390×844 and 340×720, both themes
     Meter: screenshots + DOM overflow check
     Must: 0
     Plan: 0
```
