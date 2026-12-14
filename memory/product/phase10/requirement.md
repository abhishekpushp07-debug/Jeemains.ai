# Phase 10 · Proof of the cut · G1 closed (G1 part 6 of 6)

Phase version: phase-10
Context: `../overview.md`; pockets: `../plan/G00_G01.md` › Phase 10; fixed A / Y / Z: `../plan/README.md`; guide `07_GATES.md` §G1 (the proof list). Phases 5–9 delivered: CONFIG_MAP (61 names), fail-closed configuration, HOST_LEDGER 0 open, relays 503 ≤ 1.54 s, Rapid Fire hidden, SWITCH_LEDGER 0 On, PAID_AI_AUDIT 10 paths, STORAGE_MAP, `nl:` cache, own bucket rule, crons single-flight with Machine / Final check lines, own IndexNow key, old key archived.

## Overall goal
Prove once, end to end and with fresh evidence, that NeetLive has no live tie to JeeLive: no code, configuration or built file names a JeeLive host; no screen or server job sends a request to JeeLive; storage, cache, crons, sessions, outside connections and paid AI are all NeetLive's own or Off. Fix anything the proof finds, then close G1. No new features.

Decisions:
- `/root/p2/old_secrets`: run the old-secret refusal checks one last time (old JWT session, old staff password, old media key), then delete the folder securely (`shred -u` where possible) and record "deleted" in the gate. Live-slot re-entry stays pending for the owner.
- The deploy-only gaps (old IndexNow key 404 and `/downloads` 404 behaving differently on a production build) can't be proven on the preview. Build the production frontend locally (`yarn build`) and check what a static host would serve from `build/` (are the files absent?). Record that result, and keep the live re-check pending for after the first deploy.
- The brand words (JEELIVE.AI logo and text) are expected to remain. They're G2's work and not a failure here.

## Functional requirements
- REQ-115 [always] A fresh rg ledger run over backend/, frontend/src, frontend/public, scripts/, tests/ shall show 0 JeeLive hosts in live code, public files or served data (only rows classed harmless remain).
- REQ-116 [always] A configuration scan (backend/.env, frontend/.env, crons.yml) shall show 0 JeeLive values.
- REQ-117 [always] The production build output shall contain 0 JeeLive hosts, and no JeeLive IndexNow key file or app packet.
- REQ-118 [always] Browser walks with the network log shall see 0 JeeLive requests on: way in, Home, hub, sections, instructions, player, result, analysis (bridge TEST paper), series, practice products, Rank, Mission, My Tests, Profile, every Super Admin tab and the 12 Matched tabs.
- REQ-119 [always] The backend outbound recorder shall see 0 JeeLive requests during those walks and during one maintenance and one IndexNow cron run.
- REQ-120 [event] When a TEST picture is stored, it shall land in NeetLive's own store (re-proof).
- REQ-121 [event] When the old JWT session, the old staff password or an old-key media link is presented, the system shall refuse it (final re-proof), after which `/root/p2/old_secrets` shall be deleted.
- REQ-122 [always] Every outside connection (app server, Rapid Fire, App-first, collector, CEO, IndexNow) shall be "not available" / Off (re-proof), and every student-exposure switch Off (SWITCH_LEDGER re-read).
- REQ-123 [always] Defects found by REQ-115..122 shall be fixed as small pockets, red-then-green, and re-walked.
- REQ-124 [always] The G1 gate record shall be closed in NEETLIVE_GATES.md with the 07_GATES.md template and the full proof list.
- REQ-125 [always] An owner summary in plain words (≤ 15 lines) shall be written at `/app/memory/neetlive/G1_OWNER_SUMMARY.md`.

## Quality requirements
Q-7, Q-9, Q-11, Q-13, Q-17–Q-20, Q-23 apply unchanged.
```
Q-27 Tag: Safety.ZeroJeeLiveTraffic
     Scale: requests to any JeeLive host (browser + backend) across the full REQ-118 walk set
     Meter: network log + outbound recorder, 1 full run
     Must: 0
     Plan: 0
```
