# NeetLive: what Phases 91–105 did, in plain words (Phase 104 V · REQ-662)

| Phase | What it did, for the owner and the students |
|---|---|
| 91 | Measured what every student action costs the server and wrote the plan for 10 million students (CAPACITY_10M.md). |
| 92 | Made pages lighter and faster on the first load (CSS −13 %), with a weight budget that guards every route. |
| 93 | A NEET paper opens faster for thousands of students at once: questions are sent in packs and pictures are cached. |
| 94 | Answer saves at scale: answers are saved in small batches, and a save is never lost, even on a weak network. |
| 95 | Submit and results: the last-minute submit rush is queued calmly, grading is checked twice, and results open in parts. |
| 96 | Leaderboard and rank stay quick and correct with many students, and ties are handled the same everywhere. |
| 97 | Sign-in, sessions and public pages hold up under load. Busy moments show a calm "thoda ruko" instead of an error. |
| 98 | Live-day control room for the owner: how many students are in, saves, submits, and pause switches for the heavy parts. |
| 99 | Witcircle connection readiness: the feed, keys and relays were built and tested with a stand-in. It stays Off until the keys come. |
| 100 | Switch-over paths for real scale (Redis, CDN, queue). They do nothing until the owner sets them. |
| 101 | A full load rehearsal: 2,000 students on one small machine with 0 answers lost and 0 wrong scores, and the slow spots fixed. |
| 103e | Launch safety before the first deploy: TEST cleanup, a backup drill, cleanup of throwaway databases, log and console checks, and the switch list. |
| — | **14 Dec 2026: the owner deployed. neetlive.ai is live.** |
| 105 | Wit Card as a second partner app on the same feed, with its own key and switch, Off by default. Witcircle is byte-for-byte unchanged. |
| 102 | Content readiness: a NEET paper can go Live only when the content check is green (180 questions, 45 per subject, full key, +4 / −1, 720). The owner got a Hinglish handbook, "Ab kya karna hai", search and a chapter-pool view. |
| 103b | The final quality sweep: accessibility fixes, words, brand, error pages with a way home, a full walk of every screen, speed and weight finals, JeeLive same, and one owner list. The 404 page now speaks Hinglish. |
| 104 | Launch and handover: the read-only production check, the launch checklist, the redeploy guide and owner checklist, the handover and this summary. |

Phases 105, 102 and 103b reach production at the owner's next redeploy (DEPLOY_GUIDE_OWNER.md › Redeploy addendum).
