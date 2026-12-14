# Phase 100 · Scale-infrastructure switch-over paths (owner accounts later)

Phase version: phase-100
Context: `../plan/FINAL_12_PHASES.md` › Phase 100 (pockets A–Y); `CAPACITY_10M.md` (ADRs and bottleneck rows); Phases 93–99 are closed (independent iterations 18–25). Already built: `MEDIA_CDN_URL` (Phase 93), a shared-cache adapter with Mongo fallback (Phase 93), the Mongo grading queue + sweeper (95), the live board in Mongo (96). The platform forces no-store on static files and rewrites `/api` cache headers (Phases 89 / 98 notes). Real CDN, Redis, Mongo cluster and queue accounts are owner-pending. This phase builds and proves the switch-over paths with stand-ins; nothing real is bought or connected.

## Overall goal
For each infrastructure piece, have a ready, tested switch-over path where "not configured" means exactly today's behaviour:
- **CDN** (cache rules, a stand-in proof, runbook). The scraper / bot edge rule is included here as a written CDN rule set.
- **Shared cache (Redis-type):** the adapter proven against a local Redis stand-in if one is installable in the pod, otherwise a protocol stand-in.
- **MongoDB:**
  - an index review for every hot path
  - read-preference plan
  - a sharding / partition ADR for attempts, answers, results and board (not applied)
  - connection-pool sizing measured per worker
- **Worker / process-model ADR.**
- **Queue backend adapter:** Mongo today, managed later.
- **Storage:** object-storage picture throughput measured.
- **Env names list** (names only).
- **Owner "Infra" health card:** connected / fallback per piece.
- **Cost:** a cost-per-live-day estimate per piece.
- **Owner shopping list** in plain words.
- **Runbooks:** switch-over and roll-back per piece.
- **Proofs:**
  - all pieces in fallback = today's numbers
  - stand-ins on = the intended numbers
  - no secret in code or logs
- **Carry-over (small):** handover JS signer sort uses code-point order (`a < b ? -1 : 1`), matching Python.

Standard rules (FINAL_12_PHASES.md header).

## Functional requirements
- REQ-576 [state] While no infrastructure env is set, the platform shall behave byte-identically to before this phase.
- REQ-577 [optional] Where `REDIS_URL` (or the chosen name) is set, the shared-cache adapter shall use it; on any error it shall fall back to the current path with no student-visible error.
- REQ-578 [optional] Where a managed queue env is set, grading / regrade / PDF jobs shall use it through the adapter; otherwise the Mongo queue.
- REQ-579 [always] Every hot-path query shall be covered by an index (index review with explain output recorded).
- REQ-580 [always] Owner Super Admin shall show an "Infra" card with each piece's state (connected / fallback / not set) and never a secret value.
- REQ-581 [unwanted] If a configured piece fails at runtime, then the system shall switch to fallback, show it on the Infra card, and raise an in-app alert.
- REQ-582 [always] `INFRA_PLAN.md` shall contain, per piece: what it is, the env names, the switch-over and roll-back runbook, the cost estimate (labelled) and the plain-word shopping line.
- REQ-583 [always] A CDN rule set (cache rules for hashed static and media, pack and status; bot / scraper limits for public pages) shall be written for the owner to apply.
- REQ-584 [always] No secret shall appear in code, logs or audit rows (scan).

## Quality requirements
```
Q-59 Tag: Stability.Fallback
     Scale: differences vs before with no infra env set (responses, numbers, journey)
     Meter: journey + suites + speed A/B
     Must: 0 / ≤ +5%
     Plan: 0
Q-60 Tag: Reliability.FailOver
     Scale: student-visible errors when a configured stand-in dies mid-load
     Meter: stand-in kill during 1,000-student run
     Must: 0
     Plan: 0
Q-61 Tag: Performance.StandIn
     Scale: measured change in start / save / board with stand-in Redis on
     Meter: capacity tool
     Must: recorded
     Plan: improvement on board + save buffer (estimate)
```
