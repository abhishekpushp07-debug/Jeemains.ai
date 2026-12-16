# Phase 60: Figure + content engine, pilot on 1 chapter (Laws of Motion)

Version: phase-60. Goal: prove that one automated, cached, per-chapter run gives a chapter about 120 beautiful, correct Wit Cards, each with a figure, at a cost that keeps all ~15,000 cards inside the **$100 figure budget**. Pilot chapter: `jee-phy-11-laws-of-motion` (today 10 v1 cards). Other chapters wait for the owner's go after this pilot. Owner direction + CTO legal rule: [overview.md](../overview.md) ("Owner direction, Wit Cards (16 Dec 2026)"). Card look and viewer: [Phase 59](../phase59/requirement.md), unchanged.

## Decisions (binding)
- **Figure order per card:** (1) the chapter's harvest cache → (2) Wikimedia Commons → (3) OpenStax (University Physics / College Physics, CC BY 4.0) → (4) NROER (NCERT's open repository, CC BY-SA) → (5) PhET / NASA / NIH / other public-domain or CC BY sources → (6) Google only as a *finder* with the Creative-Commons usage filter, licence re-checked on the source page → (7) AI (Gemini Nano Banana, Emergent LLM key) **only if 1–6 give nothing suitable**.
- **Allowed licences only:** Public domain, CC0, CC BY, CC BY-SA. Never NC, ND, "all rights reserved", unknown. Never Pinterest, Reddit, Quora, general Google Images, or figures scanned from NCERT books. A site that refuses (robots.txt, 403, TLS) is recorded and skipped, never bypassed.
- **AI figures are drawn with no text.** All labels (F, mg, N, θ, arrows' names) are overlaid by code in the app, so spelling is always right.
- **One figure may serve several cards** on the same idea (e.g. one inclined-plane figure for 4 cards). Each card still shows a figure.
- **Pick by vision check:** a cheap vision model only chooses/rejects candidates (relevant? clean? no watermark? no foreign-language text? readable at phone size?). It never writes card text.
- **Storage:** chosen figures are resized (≤ 1080 px long side), WebP, ≤ 80 KB, stored in Emergent Object Storage, served with long cache headers. No base64 in Mongo. The card's v2 `figure` = `{key, kind, credit, licence, source_url}` (Phase 59 format).
- **Credits:** a small credit line on the figure ("Wikimedia Commons · CC BY-SA") and a "Figure credits" screen per chapter listing author, licence and source link.
- **Card text:** drafted by **Claude Haiku 5.5** (Emergent LLM key) from the NCERT Class 11 syllabus outline for the chapter and OpenStax text, in our own words, never copied. Each card carries its NCERT reference (Class 11, Ch 4/5, section). A second model, **GPT 5.5** (Emergent LLM key), checks every card's physics, numbers and units; a card it flags is fixed once or dropped. Fields: title, core, shortcut, insight, example, trap (when real), formula (pre-rendered SVG as today).
- **Existing 10 cards** keep their ids, text and every student's ⭐ marks; they get figures like the rest.
- **One harvest per chapter:** every search result, candidate and decision is saved; a re-run of the chapter makes 0 new network calls to sources and 0 new AI calls for unchanged cards.
- **Spend guard:** a ledger records every AI $ (text, vision, images). The run stops at the pilot cap and the global $100 figure cap is enforced across all future chapters.

## Functional requirements
- REQ-1252 [event] When the chapter run starts for Laws of Motion, the system shall produce at least 120 published Wit Cards for that chapter.
- REQ-1253 [always] Every published card in the pilot chapter shall show a figure in its figure area.
- REQ-1254 [always] The engine shall try the harvest cache and free sources in the decided order before AI for each figure.
- REQ-1255 [unwanted] If a candidate's licence is not Public domain, CC0, CC BY or CC BY-SA, then the engine shall reject it.
- REQ-1256 [unwanted] If a source site refuses access, then the engine shall record the reason and skip that site.
- REQ-1257 [unwanted] If no free candidate passes the vision check, then the engine shall generate a text-free AI figure.
- REQ-1258 [always] Every figure label shall be drawn by app code, not baked into an AI image.
- REQ-1259 [always] Every free figure shall show its credit line and appear on the chapter's "Figure credits" screen.
- REQ-1260 [always] Every card shall carry an NCERT reference.
- REQ-1261 [unwanted] If the checker model flags a card's physics, number or unit, then the engine shall fix it once or drop the card.
- REQ-1262 [always] The 10 existing Laws of Motion cards shall keep their ids and students' ⭐ marks.
- REQ-1263 [event] When the same chapter run is repeated, the engine shall reuse the harvest cache with 0 new source fetches.
- REQ-1264 [unwanted] If AI spend reaches the pilot cap, then the engine shall stop and report.
- REQ-1265 [always] Figures shall be stored in object storage as WebP of at most 80 KB.
- REQ-1266 [always] Other chapters, Rank, Rapid Fire, Colleges, Stories and the JEELIVE / Witcircle sync shall stay unchanged.

## Quality requirements
```
Q-565  Tag: Cost.Projected
       Scale: AI $ per card in the pilot × 15,000 cards (figures + vision)
       Meter: spend ledger, one clean run
       Must: <= $100 projected
       Plan: <= $60 projected
Q-566  Tag: Cost.Pilot
       Scale: total AI $ for the pilot chapter (text + checker + vision + images)
       Meter: spend ledger
       Must: <= $3
       Plan: <= $1.50
Q-567  Tag: Figures.FreeShare
       Scale: % of pilot cards whose figure is from a free source (not AI)
       Meter: ledger
       Must: >= 50 % (estimate)
       Plan: >= 70 %
Q-568  Tag: Looks.FigureFit
       Scale: figures judged irrelevant, blurry, watermarked, foreign-text or misspelled on 30 random cards
       Meter: independent tester, visual check at 390×844
       Must: <= 2 of 30
       Plan: 0 of 30
Q-569  Tag: Trust.Physics
       Scale: cards with a wrong fact, number, unit or sign on 30 random cards
       Meter: independent tester review against NCERT / OpenStax
       Must: 0
       Plan: 0
Q-570  Tag: Trust.Licence
       Scale: free figures with a missing or disallowed licence, or a dead source link
       Meter: script over every figure + 10 links opened by tester
       Must: 0
       Plan: 0
Q-571  Tag: Speed.Figure
       Scale: ms from swipe to the next card's figure fully shown (figures prefetched 2 ahead)
       Meter: browser, production export, 30 swipes, p95
       Must: <= 400 ms
       Plan: <= 150 ms
Q-572  Tag: Trust.Fit
       Scale: pilot cards whose text overflows or clips
       Meter: fit harness, all pilot cards × 340/390 × light/navy
       Must: 0
       Plan: 0
Q-573  Tag: Data.NoLoss
       Scale: students' ⭐ marks lost on the 10 existing cards, or changes outside the pilot chapter
       Meter: API diff before / after
       Must: 0
       Plan: 0
Q-574  Tag: Looks.Owner
       Scale: owner's score for the pilot chapter (figures + content) on his phone
       Meter: human
       Must: >= 85 / 100
       Plan: >= 95 / 100
```
