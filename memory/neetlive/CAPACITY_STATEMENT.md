# NeetLive capacity statement for the owner (Phase 101, 13 Dec 2026)

**In one line:** on this one small test machine, NeetLive ran a full NEET paper for **2,000 students at once** (and **1,000 with crashes on purpose**). It **never lost an answer and never got a score wrong**. **10 million is a design target, not something we have shown.** Getting there needs the owner's own servers (INFRA_PLAN.md).

**Hinglish mein:** is chhoti test machine par 2,000 bachchon ka poora NEET paper ek saath chala: ek bhi answer nahi khoya, ek bhi score galat nahi aaya. 1,000 bachchon wale run mein jaan-boojhkar server band kiya, cache band kiya, database dheema kiya, phir bhi kuch nahi khoya. 1 crore (10M) abhi sirf design ka target hai, dikhaya nahi gaya; uske liye apne servers chahiye (INFRA_PLAN.md).

## What was measured on this machine [measured]
The machine is one pod: **4 CPUs and 8 GB of memory**, shared with the preview app and its MongoDB. The load generator runs on the same 4 CPUs.

Each run used a throw-away database. Preview data was never touched.

The paper was squeezed: 180 minutes ran in 6–10 minutes, so answers arrive 18–30× faster than on a real day. Phones checked in every 15 s, like the real player.

| Run | Students | Answers lost | Scores wrong | Errors students would see | Slowest 5 % (p95) |
|---|---|---|---|---|---|
| Full paper (after the fixes) | 1,000 | **0** of 162,088 | **0** of 1,000 | 0 | start 42 ms · save 14 ms · submit 69 ms · result 104 ms · board 34 ms |
| Full paper with a server killed, the cache killed, the database slowed | 1,000 | **0** of 162,015 | **0** of 1,000 | 0 | save 90 ms while the database was slow; the phones moved to another server by themselves |
| Full paper, the machine's limit | 2,000 | **0** of 204,791 | **0** of 1,263 scored | 0 | normal until the last-minute submit wave; then submit 6.3 s, result 5.8 s; the run was stopped at 88 % memory before the machine would restart |
| Everyone submits in the same 20 s (storm) | 2,000 | **0** of 324,040 | **0** of 2,000 | 0 | calm waits only: up to ~36 s p95. The machine's 4 CPUs were full (58 % of the time throttled) |
| Storm, before the fixes | 3,000 | **0** of 486,036 | **0** of 3,000 | 0 | calm waits only: up to ~70 s p95 |
| Boards: 10,000 board views a minute | 1,000 | – | – | 0 | board 22.6 ms (was 28.6 ms before the fixes) |
| Sign-in checks as fast as the generator can go | 2,000 | – | – | 0 | 604 a second. The generator itself was the limit: it used most of the 4 CPUs while the servers used about 0.4 |

"Calm" means the student sees "wait a moment" and the phone retries by itself; no answer is lost.

- **The Witcircle stand-in** pulled the feed every 5 s during the runs, and its copy matched the server with 0 differences.
- **Public pages** were read by a crawler during the runs with 0 errors.

## What we fixed in Phase 101 (each measured before and after)
1. **Boards:** the database work per board view went from about 11.5 operations to about 8.6. p95 went from 28.6 to 22.6 ms. Places and ties are unchanged; the board suites prove it.
2. **Sign-in checks:** each server now keeps a checked sign-in for 20 s instead of 10 s. A blocked student is still rejected within 30 s everywhere. This cut database work per student by 19 % (236 → 192 operations) and server CPU by 12 %.
3. **"Server busy" (503) on public pages:** a short burst of reads used to be refused at once. Now it waits up to 1 s in line: in a 900-read burst test, 97 refusals before the fix, 0 after.
4. **Opening the paper** reads the database once. The extra reads in the old figure (3.01) came from the sign-in check on a server the student had not used yet. They are not part of opening the paper.

## What this means for 10 million [estimate]
- A real NEET day spreads the 180 minutes out, so per minute there are far fewer saves than in these squeezed runs. The two hard moments are **the first 2 minutes (everyone starts)** and **the last 5 minutes (everyone submits)**. On this machine, both of those are where the 4 CPUs fill up.
- Scaled up from the measured cost per student (assumptions in CAPACITY_10M.md › Phase 101):
  - about **4,000–5,000 server cores** at the peak minutes (the start minutes). The phones' 15-second check-ins alone are about 2,300 cores for the whole 3 hours;
  - a **sharded MongoDB cluster** taking roughly 2–2.5 million operations a second at peak;
  - a **CDN** for pictures and the paper pack;
  - optionally **Redis** for the shared cache and job wake-ups.
- These are arithmetic, not a test. **10M has not been demonstrated.** The next honest step is a rehearsal on the owner's own servers with, say, 50,000 and then 500,000 students, using the same tool:

```
cd /app/backend
bash /root/p2/solo.sh python -u ../scripts/neetlive/load101.py --students 1000
```

## What we need from the owner to go further
See CAPACITY_10M.md › Phase 101 gap list and INFRA_PLAN.md §3 (shopping list):
- the CDN;
- managed Redis;
- managed sharded MongoDB;
- autoscaling servers with a load balancer that keeps a student on one server ("sticky");
- a separate machine to generate load, so the generator no longer competes with the app.

## Final statement (Phase 104, 14 Dec 2026 · REQ-661)
**Measured** on one 4-CPU / 8 GB pod, on throwaway databases, Phase 101:
- About **2,000 students taking the full NEET paper at once** is this pod's ceiling. At 2,000 the run went normally until the last-minute submit wave, then waited calmly and was stopped at 88 % memory.
- **0 answers lost** in every run: 162,088 / 162,015 / 204,791 / 324,040 / 486,036 saves.
- **0 score differences**: every scored student matched the hand-worked score.
- 0 errors students would see. Busy moments show "thoda ruko" and retry by themselves.
- Since then no phase has made the student path slower: Phase 103b speed A/B against the start-of-G11 baseline has a worst paired change of +2.9 % (limit +5 %), and page weight is inside the P92 budget.

**Estimate, not measured:**
- **10,000,000 students on one live paper is a design target**, built from the measured cost of each request (CAPACITY_10M.md §4–5).
- It needs the infrastructure this pod doesn't have. The gap list is CAPACITY_10M.md › F7 and INFRA_PLAN.md §3:
  1. a CDN for the static files and question pictures;
  2. a MongoDB cluster (replica set, then shards for saves and attempts);
  3. Redis for sessions, boards and the admission lanes;
  4. a queue + workers for submit and grading;
  5. many app servers behind the load balancer;
  6. the platform's long cache and a real 301 / 404.
- The code already has the switch-over paths for all of these (Phase 100: env REDIS_URL / UPSTASH_*, MEDIA_CDN_URL, QUEUE_URL). Until they are set it runs on today's single-server path.
- Each step has to be measured again on the real infrastructure before it is called measured.
