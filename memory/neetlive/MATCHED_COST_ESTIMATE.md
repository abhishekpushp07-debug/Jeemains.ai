# Matched on NeetLive — cost per real NEET paper (estimate, Phase 78c)

Nothing is spent until the owner presses (all automatic switches Off on NeetLive). What one real paper costs:

| Step | Calls per question | NEET paper (180 questions) |
|---|---|---|
| Read the real question (gpt-6-astra) | 1 | 180 |
| Shortlist the series cards that may match | 1 | 180 |
| Check the shortlisted cards field by field (the server grades; the AI never gives a grade) | 1 | 180 |
| **Total** | **3** | **540 calls** |

- A second NTA version of the same day is read again only for its own questions (its own 540 calls); the memory-based paper keeps its reads and pairs.
- "Doosra AI checker (Claude)" and "Kam wale mock ki extra jaanch" are Off; each, if the owner turns it on, adds calls only for the questions it covers (shown on Settings before it runs).
- Price: the trial screen ("Ek paper padho") shows "Daam pehle: N sawaal × 3 AI calls" before any press, and after the first trial the measured price per real question (trial cost ÷ questions read) × the paper's questions. The first real NEET paper's trial gives the real number; until then no money figure is claimed.
- The 50 series mocks' own cards (50 × 180 = 9,000) are read once each by "AI apne aap padhe" or the Yaad padhai, priced the same way (Yaad shows its measured per-card price; see Phase 75).
- Measured in tests (script AI, no money): the pipeline takes ~0.013 s per question of server work (`matched_paper_neet_iso78`); the real AI's own time is added on top.
