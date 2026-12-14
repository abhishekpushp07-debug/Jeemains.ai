# G9 in plain words: NeetLive and Witcircle

**What it is.** NeetLive does not build its own app. Witcircle is one app for JEE and NEET, and it gets NEET from NeetLive. Witcircle also hosts Rank and Rapid Fire, which NeetLive shows to its students.

**NeetLive → Witcircle (the feed, Phase 83)**
- Witcircle's server asks NeetLive for NEET content. NeetLive never pushes it.
- What it gets: papers, Series days, Score 650, High Chance, Matched, results and the data Rank needs.
- Only what students can already see goes out. Drafts, Library papers, TEST material and anything owner-only never leave.
- Answers and solutions never leave early. A Series day's key goes only after its result is released. For every other paper, the key reaches Witcircle only inside a student's own submitted result. NeetLive's server does all the grading. (This is a provisional decision for you to confirm.)
- Students are never named: no phone, PIN or name, only a random-looking code.
- Pictures get permanent addresses, so Witcircle can cache them.
- Every request must carry a secret signature. Wrong, old or repeated requests are refused.

**Witcircle → NeetLive (Rank and Rapid Fire, Phase 84)**
- The Rank screen ("NEET rank & college predictor": the rank band and colleges, the Dream meter out of 720, Mission counts) and Rapid Fire come from Witcircle.
- If Witcircle is slow or down, students see "Abhi jud nahi paaya. Thodi der baad try karein." with Try again. They are never signed out.
- Anything unsafe in Witcircle's answers is removed before a student sees it: phones, other students' names, JEE rows.

**Your switches (Super Admin › Witcircle feed)**
- Witcircle feed, Rank and Rapid Fire: all Off now.
- None of them can be turned On until two things are set: Witcircle's server address and the shared key.
- The card shows "Key: set / not set", "Server: set / not set", the last pull, errors, and whether calls to Witcircle are paused.

**What we need from you (Phase 86)**
1. Witcircle's server address.
2. The new shared key, entered on the secret screen. Never a JeeLive key.
3. Witcircle's contract for Rank and Rapid Fire. The handover pack for their team is `WITCIRCLE_HANDOVER.md`.
4. Confirm the key decision: Witcircle students take tests through NeetLive and NeetLive grades them.

**Proof.** Both directions were tested against a stand-in Witcircle: 42 and 31 checks, all passing. Your independent tests passed as iterations 13 and 14.
