# Witcircle V8 — card factory pilot report (Parts 4–6), batch `pilot-1`

Made 11 Dec 2026. **Waiting for the owner's approval.** Until then every pilot card is held: no student sees one
(control room → *Card factory (V8)* → *Approve*). Nothing was deleted; the 8,083 older NEET cards are all kept and stay
as gap-fillers behind the sourced cards.

## What was built
- `plan/witcircle/v8/factory/` — the ten steps (collect → read → clean → dedupe → tag → key check → explanation →
  source credit → owner sample → release). Every step's result is saved per item (`wc_factory_items`), so a stopped run
  continues and nothing is paid twice. Every model call's real token counts and cost are saved (`wc_factory_cost`).
- **The AI writes no question.** It only repairs PDF damage (checked against the original), solves blind / checks the
  source key, tags the NCERT topic, and writes or checks a 1–3 sentence explanation from NCERT's own lines.
- `backend/wc_factory.py` + `backend/wc_cards_sourced.json` — the released cards, loaded at every server start; their
  pictures in Emergent object storage, fetched only when a card is shown (`/api/rf/pictures/…`, 377 KB for all 12).
  The app stays small. Picture cards are left out of the offline bank (they need the network).
- Sourced cards are dealt **before** the older cards of the same chapter (unseen first, as before).
- Control room: batch approve / hold again, a one-switch **off for each source**, a sample viewer that shows every key,
  the lettered picture and the source; *Hold this card* on any card. Every action is in the change history.
- App: lettered NCERT figures on the card; after answering, the book's own figure (labels on) and **"Source: …"** line.

## Chapters and counts
| Chapter (app name) | NCERT Exemplar | NCERT figures (label cards) | Past NEET/AIPMT papers | Ready | Held |
|---|---|---|---|---|---|
| Morphology of Flowering Plants (Botany) | 9 ready · 1 held | 16 | 138 ready · 24 held | 163 | 25 |
| Breathing and Exchange of Gases (Zoology) | 14 · 1 | 6 | 67 · 5 | 87 | 6 |
| Kinematics (Physics: Motion in a Straight Line) | 3 · 3 | – | 39 · 27 | 42 | 30 |
| Chemical Bonding (Chemistry) | 19 · 3 | – | 150 · 14 | 169 | 17 |
| **Total** | 45 · 8 | 22 | 394 · 70 | **461** | **78** |

Past papers by decade (ready): 1980s 12 · 1990s 79 · 2000s 78 · 2010s 133 · 2020s 92. Each card shows its year.
Numerical, multiple-answer, dropped and bonus questions are never made into cards.

## Why cards were held (78; none is lost — each keeps its reason)
| Reason | Cards |
|---|---|
| Needs the source site's picture (not copied) | 32 |
| Has a fraction or root the reader cannot write yet | 22 |
| Key disputed (the checks did not agree; strong model did not confirm) | 18 |
| Options are not four lines of text | 16 |
| Same question as one from a better source | 5 |
| The options are pictures | 2 |
| Sample review: more than one option fits (AIPMT 1999 "pollution related disorder") | 1 |

## Key checks
- 322 cards: the cheap checks agreed with the source key. 117: the strong model confirmed after a disagreement.
  22 label cards: the answer is the book's own printed label.
- Past-paper cards (tier C) need **two** cheap models from different makers to agree with the key, else the strong
  model; unresolved ones are held.
- **Sample review (CTO, before you):** all 50 text cards of the sample solved by hand → **0 wrong keys**. One card held
  (two options fit), one explanation rewritten from the book's matches (Exemplar Ch 5 Q 10). Reading bugs found and
  fixed in the sample: maths symbols "<" ">" lost in a few options, page line-breaks inside sentences, flattened
  fractions in some source explanations (those explanations were written again from NCERT).
- **Every picture letter checked by eye** on all 4 lettered figures (5.1, 5.10, 5.15, 14.1): all correct.

## Explanations
Source explanation kept 241 · cheap model from NCERT 165 · strong model 33 · book labels 22 · 6 cards show only
the chapter (no explanation passed its check). Every explanation is checked by a second, different cheap model.

## Pictures (Biology)
- 250 ready Biology cards: **23 show an NCERT figure on the card** (lettered), **59 show the book figure after
  answering** → **82 (33%)**, below the ~50% target.
- Only figures whose labels are printed as text can be lettered automatically (6 of 17 figures in Morphology, 2 of 5
  in Breathing). The other figures have their labels inside the picture; an automatic crop of those was tried and was
  not good enough, so none was used.
- **To reach ~50% in the full run:** one hand-checked crop box per such figure (about 8–12 per Biology chapter, a few
  minutes each, no model cost), then the same letter/reveal steps. Only figures that really match a card are shown
  (an earlier, looser match that showed the whole-plant figure for unrelated cards was dropped).

## Cost (real, from the saved token counts)
| Step | Calls | US$ |
|---|---|---|
| Key check (cheap ×2 for papers, strong on disagreement) | 229 | 1.91 |
| Explanations (write + second check, strong on failure) | 254 | 2.46 |
| PDF repair | 10 | 0.03 |
| **Total (including the re-runs after the reading fixes)** | 493 | **4.40** |

**≈ US$0.95 per 100 ready cards.** No cost per student: every check is done once and saved.

**Projection for all 84 NEET chapters:** about 115 ready cards per chapter → **≈ 9,700 sourced cards for ≈ US$90**
(less without re-runs), plus the hand crop boxes for Biology figures. Physics and Chemistry chapters with much maths
hold more cards until the reader writes fractions and roots (22 held in this pilot).

## Sources and credit
- **A — NCERT Exemplar** (official PDFs, the book's own answer key) and **NCERT textbook figures** (book labels).
- **C — past NEET/AIPMT papers**, text via questions.examside.com (public pages; the answer key from its free chapter
  PDF, matched question by question). Not an open licence: shown with credit, key double-checked, and the owner can
  switch the whole source off at once. NTA's own final-key PDFs are the planned tier-A replacement for recent years.
- No other brand's logo or watermark is copied (NCERT page watermarks are removed from crops; the site's pictures are
  not used).

## Pass criteria
| Criterion | Result |
|---|---|
| No wrong key in the sample | **Pass** (0 of 50 in my review; your review in the control room decides) |
| Every picture letter correct | **Pass** (4 figures, every letter checked) |
| Every card shows its source | **Pass** (every card carries a source line) |
| Biology ~50% with pictures | **Not yet: 33%** (plan above) |

## What the owner does now
Control room → **Card factory (V8)** → **Sample** (78 cards) → *Hold this card* on any wrong one → **Approve** the batch.
After approval the full 84-chapter run starts (not before).
