# Phase 107 · Witcircle app-server API mirror: parity proof, small gaps, handover pack

Phase version: phase-107
Context (18 Dec 2026): the Witcircle app team sent a brief, "Prompt for the neetlive.ai builder". It says the Witcircle mobile app's own server gets JEE accounts, tests, results and the All India series from jeelive.ai's API. It will get the same for NEET from neetlive.ai with only an address and a key, so neetlive.ai must answer the same requests in the same shape as jeelive.ai.

NeetLive is built on the JeeLive codebase, keeps every route, and already has:
- the app-server relay door (`tejas/phone.py`: `X-JL-Relay` / `X-JeeLive-App-Key` with `APP_SERVER_KEY`, and `X-JeeLive-Student-IP`);
- the `{data, error, meta: {api_version: "1"}}` envelope;
- cookie sessions;
- `/series/all-india-neet`;
- the CEO signups doors.

A read-only check on 18 Dec found that `/api/meta` and `/api/catalogue` are 404 on jeelive.ai as well. So this phase **proves** the mirror, fills only real gaps, and hands over the pack the app team asked for. It does not rebuild anything.

Production (https://neetlive.ai) passed the read-only check 15/15 after the 18 Dec redeploy. The Witcircle feed v1 and inbound relays (Phases 83/84/99/105) stay as they are; this is the other road, where the app's server acts for a signed-in student.

## Overall goal
The Witcircle app's server can switch its NEET source to neetlive.ai with only an address and a key:
- every path the brief lists answers as jeelive.ai does (same paths, envelope, field names, status codes and cookies), with NEET values;
- the owner can make a staging key and a live key without touching code;
- the app team gets a contract document, three TEST accounts on staging, and a go-live checklist.

## Functional requirements
- REQ-677 [always] A parity table (`memory/neetlive/APP_API_PARITY_P107.md`) shall list every path in the app team's brief, with:
  - its NeetLive path;
  - its status (same / NEET values / not on jeelive.ai either);
  - evidence from paired requests on disposable DBs under the JeeLive profile and the NeetLive profile of this codebase.
- REQ-678 [always] For every path in the parity table, the NeetLive response shall have the same envelope, field names, types and HTTP status as the JeeLive profile. Only values may differ (NEET UG, 4 subjects, 180 questions, 720 marks), and new fields shall be additive only.
- REQ-679 [unwanted] If the brief names a path that jeelive.ai does not serve (e.g. `/meta`, `/catalogue`), then the system shall not invent it. The contract shall name the real equivalent path, with a question for the app team.
- REQ-680 [event] When a request from the app's server carries a valid relay key in `X-JL-Relay` (or `X-JeeLive-App-Key`), the system shall:
  - treat `X-JeeLive-Student-IP` as the student's address for rate limits;
  - otherwise behave exactly as for that student's own request.
- REQ-681 [unwanted] If the relay header is missing or wrong, then the system shall treat the request as an ordinary public request, exactly as today.
- REQ-682 [event] When `X-JL-Surface` (android / ios / web) arrives on sign-up, test start or submit, the system shall record it additively on that record. A missing or unknown value shall never change or refuse the request.
- REQ-683 [event] When the owner presses "Naya app key banao" in Super Admin › App connection, the system shall:
  - make a random key of at least 32 characters;
  - show it once, with a copy button;
  - store only its hash;
  - accept it as the relay key alongside `APP_SERVER_KEY`.
- REQ-684 [event] When the owner makes a second key, both keys shall work until the owner retires the older one.
- REQ-685 [unwanted] If the owner tries to retire the last working key, then the system shall refuse.
- REQ-686 [always] The key shall never appear again after it is first shown: not in any later screen, log, API response or file. Super Admin shall show only a fingerprint, the creation time and the last-used time.
- REQ-687 [always] The env `APP_SERVER_KEY` door shall keep working exactly as today. JeeLive (profile flag off) shall have no App connection screen and no stored keys.
- REQ-688 [always] Repeated submits of the same attempt shall return the same result and never create a second attempt or a second grade, and this shall be re-proven through the relay.
- REQ-689 [always] Student records shall expose `class_level` (11 / 12 / dropper) and exam "NEET UG" in `/auth/me` and `/profile`, in the same field names as JeeLive.
- REQ-690 [always] Three TEST accounts shall exist on staging (the preview), each with its phone, PIN and state written in `memory/test_credentials.md`:
  - new, with no attempts;
  - one paper partway;
  - finished tests with results.
- REQ-691 [always] A contract document (`memory/neetlive/NEETLIVE_APP_API_V1.md`) shall give every request and answer in the parity table with a real example captured on a disposable DB. It shall also give the api_version, the headers, the cookies, the error codes and the NEET specifics.
- REQ-692 [always] The contract shall state the data boundary: NeetLive owns accounts, papers, attempts, grading, results, solutions, analysis, PDFs and the series; the app owns Rank, colleges, cutoffs, Quiz / Rapid Fire, Mission and Dream.
- REQ-693 [always] The contract shall also state that a student-requested account delete (30-day window, owner restore) is the only deletion path.
- REQ-694 [always] A go-live checklist shall cover:
  - the staging address (preview) and the live address (https://neetlive.ai);
  - how the owner makes each key;
  - key rotation;
  - rate limits;
  - the CEO token (`WEBSITE_CEO_TOKEN`) as an owner setting;
  - uptime contact = the owner;
  - the note that the preview is not an always-on server.
- REQ-695 [always] No student response body, score, route, testid or Hinglish word shall change, except the additive fields and the new owner screen in this phase. Witcircle feed v1, Wit Card and JeeLive shall be unchanged.

## Quality requirements
```
Q-98 Tag: Parity.AppAPI
     Scale: brief paths whose NeetLive envelope/field names/types/status differ from the JeeLive profile (values excluded)
     Meter: new suite app_api_parity_iso107 (paired requests, disposable DBs)
     Must: 0
     Plan: 0
Q-99 Tag: Security.RelayKey
     Scale: relay-only behaviour granted without a valid key, a retired key accepted, or a key value visible after first show (screen/log/API/file)
     Meter: app_key_iso107 suite + log/file scan
     Must: 0
     Plan: 0
Q-100 Tag: Correctness.IdempotentSubmit
     Scale: extra attempts or grades from 5 repeated submits through the relay
     Meter: app_api_parity_iso107
     Must: 0
     Plan: 0
Q-101 Tag: Regression.Unchanged
     Scale: failing guards / e1_tests / smoke104 / Witcircle byte-diff / JeeLive suites
     Meter: full regression
     Must: 0
     Plan: 0
Q-102 Tag: Performance.Speed
     Scale: p50 change on student paths (A/B)
     Meter: ab93 paired runs
     Must: ≤ +5 %
     Plan: ≤ 0 %
```
