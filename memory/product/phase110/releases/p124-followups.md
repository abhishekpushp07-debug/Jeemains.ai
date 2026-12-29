# Content release p124-followups

Built 2026-12-29T00:03:16Z. Revert in one command: `cd /app/backend && python3 -m content_build.quality revert p124-followups`

## What students will see change

- Quarantined (hidden, never deleted): **0 Wit Cards**, **1 Rapid Fire questions**.
- Held back (kept serving, chapter would fall below its minimum, flagged for P114/P115): **0**.
- Safe text fixes (spaces, invisible characters, doubled LaTeX escapes): **19** - no visible wording change.

| Content | Chapter | Items hidden |
|---|---|---|
| Rapid Fire | `bitsat-lr-verbal-reasoning` | 1 |

## Bundle diff against the previous deploy bundle (every id a student could notice)

- **witcards**: 0 added, 19 changed, 0 removed (changed: wc-phy11-soparm-v3-069, wc-phy11-soparm-v3-070, wc-phy11-soparm-v3-071, wc-phy11-soparm-v3-072, wc-phy11-soparm-v3-073, wc-phy11-soparm-v3-074, wc-phy11-soparm-v3-076, wc-phy11-soparm-v3-077, wc-phy11-soparm-v3-078, wc-phy11-soparm-v3-079, wc-phy11-t-v3-067, wc-phy11-t-v3-068, wc-phy11-t-v3-069, wc-phy11-t-v3-070, wc-phy11-t-v3-071, wc-phy11-t-v3-073, wc-phy11-t-v3-074, wc-phy11-t-v3-075, wc-phy11-t-v3-076)
- **content_cards**: 0 added, 1 changed, 0 removed (changed: c3bf200d-c1ca-4f4b-a2cd-d20819fa7378)

## Items

- content_cards `c3bf200d-c1ca-4f4b-a2cd-d20819fa7378`: wrong chapter: an arithmetic-progression (Maths) question under BITSAT LR Verbal Reasoning; no BITSAT Maths chapter is served
