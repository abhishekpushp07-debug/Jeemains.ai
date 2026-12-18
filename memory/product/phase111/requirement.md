# Phase 111 · Launch switches On (production), with no automatic AI

Phase version: phase-111
Context (19 Dec 2026): the owner said "Sara switch on kro, pehle live ka. Switch on all. Just make sure AI doesn't run automatically." Agents have no access to production's database, so switches can only reach production through code that runs there after a redeploy, or by the owner pressing them. `WITCIRCLE_APP_API` is set (shared value = the live host, verified 19 Dec), and NTA tables and marks→AIR work there. HANDOVER.md §3 lists every switch.

**CTO rules for "all On":**
- Turn On every switch that is safe to be On today.
- Keep Off only the ones where "On" would hurt students, waste money or show false information. Say why in plain words.
- No AI may start by itself.

## Overall goal
After the owner's next redeploy, production has every safe switch On with no clicks needed:
- Rank, the Witcircle / Wit Card / Rapid Fire relays (idle until their keys or addresses exist);
- the public pages that have real content;
- the harmless student features.

No AI call can start without a person pressing a button. Each switch stays under the owner's control afterwards.

## Functional requirements
- REQ-737 [event] When NeetLive starts and the one-time marker `launch_switches_v1` is absent, the system shall turn On the switches in the "On" list below, write the marker, and audit each change.
- REQ-738 [unwanted] If the marker exists, then the system shall change nothing, so a switch the owner later turns Off stays Off.
- REQ-739 [always] The "On" list shall contain every owner switch that is safe today, each with its reason:
  - Rank;
  - Rapid Fire relay (idle while its address is empty, so the Quiz button stays hidden);
  - Witcircle feed and Wit Card feed (still refusing while their keys are unset);
  - Google pages / PYQ pages / Guides, only for pages that have real published content; pages with no content stay unlisted and noindex;
  - One solution, Yaad and App first, only if each needs no AI, no missing address and no missing content to work (prove each);
  - Student Choice opening (owner, 19 Dec: "on kr do, mai de dunga sara data"). With an empty or too-small pool, the student sees a calm "Sawaal jaldi aa rahe hain" state and can never start an empty test. It works by itself once enough questions are published.
- REQ-740 [always] The "stays Off" list, with a plain reason for each:
  - Live-day pauses (On means pausing starts, PDFs, boards…);
  - the NEET series hub (its dates are placeholders until the owner sets real ones);
  - card AI for students and any other student-triggered AI;
  - `auto_reread`;
  - the Play Store badge (no link yet);
  - Redis / CDN / queue (no accounts yet).
- REQ-741 [always] An AI audit shall list every code path that calls an AI model, with its trigger: owner button / owner upload / student action / background, schedule or startup.
- REQ-742 [always] After the audit, 0 AI calls shall be reachable from background, schedule or startup paths, and 0 from student actions, while their switches stay Off.
- REQ-743 [always] AI that starts on an owner upload shall be listed with its daily cap.
- REQ-744 [unwanted] If an AI path could start by itself, then the system shall gate it behind an Off switch (default Off), without changing any other behaviour.
- REQ-745 [event] When the owner opens Super Admin home, the system shall show one "Switches" summary: each switch with On/Off, the reason and its link. The page shall carry a plain line, "AI sirf aapke button dabane par chalta hai".
- REQ-746 [always] JeeLive shall be unchanged: no marker, no switch changes.
- REQ-747 [always] The preview shall get the same one-time apply. The TEST data and suites shall stay green; suites that need a switch Off shall set it inside their own disposable DB.

## Quality requirements
```
Q-117 Tag: Cost.NoAutoAI
     Scale: AI calls made with no human press during a 30-minute idle run + a full student journey + a startup (LLM call counter)
     Meter: AI call counter in the AI-audit suite (stand-in LLM, no paid calls)
     Must: 0
     Plan: 0
Q-118 Tag: Correctness.SwitchesOnce
     Scale: switches changed by a second start, or owner-Off switches turned back On by a restart
     Meter: launch_switches_iso111 on disposable DBs
     Must: 0
     Plan: 0
Q-119 Tag: Regression.Unchanged
     Scale: failing guards / e1_tests / smoke104 / site_flags_real / rank_relay / JeeLive suites
     Meter: full regression
     Must: 0
     Plan: 0
```
