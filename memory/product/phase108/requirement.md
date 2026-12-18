# Phase 108 · Witcircle data handover: the shared chapter language + the real Rank API

Phase version: phase-108
Context: on 18 Dec 2026 the Witcircle app team sent `NEETLIVE_Data_Handover.zip`, generated 17 Dec. It is saved at `memory/neetlive/incoming/NEETLIVE_Data_Handover.zip` (sha256 `fade3031…5b5c`), unzipped to `memory/neetlive/incoming/pkg_20261218/`, and all 90 file checksums verified. Its guide is the `README.md` inside. It contains:
- **84 shared NEET chapters** (`chapters.json`). This is the "shared language": after a test, the app opens "practise this weak chapter" by matching chapter names.
- **11,199 checked cards** (optional; licence conditions in `sources.json`), 1,798 held ids and 1,220 pictures.
- **The real Rank / college API on the app server.** It differs from the inbound v1 proposal of Phase 84:
  - `GET /api/rank/neet`, `POST /api/rank/neet/estimate`, `GET /api/rank/x/neet/meta`, and `POST /api/rank/x/neet/{predict, estimate, college, branch, compare}`;
  - headers `X-WC-Build: 1` and `X-WC-Type: neet.12|neet.11`, plus the shared key `APP_SERVER_KEY` sent as `X-JL-Relay`;
  - `423 "SOON"` until the app owner switches the college tools on;
  - "show as served, never store a copy, never recompute".
- No student data and no keys.

NeetLive's 82 chapters follow the official NMC NEET UG syllabus. 53 names match the app's list exactly, including all 32 Botany/Zoology chapters. 29 Physics/Chemistry names differ, some of them as splits (e.g. "Motion in a Plane" → Kinematics + Circular Motion, "Equilibrium" → Chemical + Ionic Equilibrium), and "Experimental Skills" has no app chapter.

**CTO decisions (owner gave full authority):**
1. Keep the official syllabus names on NeetLive. Add the app's chapter key **additively** wherever a chapter is served, through a crosswalk (topic-level for splits), and ask the app team to match on that field. No rename, no removed field.
2. Show **no public card quiz** in this phase (licence conditions; Quiz/Rapid Fire belongs to the app). Keep the package privately as a reference.
3. Point NeetLive's Rank / college tool at the **real** app-server API, shown as served.

Product definition: `../overview.md`.

## Overall goal
After a NEET test on NeetLive, the Witcircle app can open the right weak chapter in its Quiz with no guessing. NeetLive's Rank / college page shows the app server's real NEET answers exactly as served, and keeps calm states while the app server is unset, off, "SOON" or down. Nothing a student sees today changes while the app server address and key are unset.

## Functional requirements
- REQ-696 [always] The handover package shall be kept private, outside every served path:
  - zip + unzip + a checksum record;
  - answer keys and explanations never reachable from any public route or page source.
- REQ-697 [always] A crosswalk file shall map every NeetLive syllabus chapter (82/82) to one primary app chapter key (or `null` with a reason), plus a list of all the app chapter keys it covers. Splits shall be resolved at topic level. Every app chapter (84/84) shall be reachable from at least one NeetLive chapter or topic.
- REQ-698 [event] When NeetLive serves a chapter on a question, solution, analysis chapter row, `/my/chapters` row, chapter-test catalogue row or feed v1 record, the system shall add `app_chapter` (the primary key, e.g. `"Physics|Kinematics"`) and `app_chapters` (the list) next to the unchanged `chapter`.
- REQ-699 [unwanted] If a question's topic resolves a split chapter, then `app_chapter` shall be that topic's app chapter. If it cannot be resolved, `app_chapter` shall be the chapter's primary key.
- REQ-700 [always] App chapter-test rows shall carry `class_level` from the app list's `class` (11 / 12) where the chapter maps one to one.
- REQ-701 [event] When a student opens NeetLive's Rank / college page (or the JeeLive-compatible rank doors), the system shall relay to the app server's real NEET endpoints:
  - headers `X-WC-Build: 1`, `X-WC-Type` (`neet.11` / `neet.12` from the student's class_level, default `neet.12`) and `X-JL-Relay`;
  - the answer passed through as served: no DB copy, no recompute;
  - GET tables may be held in memory ≤ 5 minutes.
- REQ-702 [state] While the app server address or key is unset, or the owner's Rank switch is Off, the Rank / college page shall show today's calm state and send no request.
- REQ-703 [event] When the app server answers `423 SOON`, the system shall show the college tools as "jaldi aa raha hai" while the marks-to-rank estimate keeps working.
- REQ-704 [unwanted] If the app server is slow, down or answers 5xx, then the system shall show the calm "thodi der baad try karein" state, never sign the student out, and retry nothing automatically more than once.
- REQ-705 [always] The page shall show AIR, state merit rank and UT rank exactly as typed in the answer, never swapping or merging them, and shall credit the official sources the answer gives.
- REQ-706 [always] Rank requests shall carry no phone, PIN, name or session of the student, only the inputs the tool needs (marks or percentile, category, home state, state rank, class type).
- REQ-707 [always] The contract docs (NEETLIVE_APP_API_V1.md, the Witcircle docs) shall document `app_chapter` / `app_chapters`, the crosswalk, and the questions for the app team:
  - match on `app_chapter`;
  - where "Experimental Skills" belongs;
  - whether the ≤ 5-minute in-memory cache of the GET tables is acceptable.
- REQ-708 [always] With the app server unset, every existing response shall be unchanged except for the new additive chapter fields, and the student screens shall look identical. JeeLive shall be unchanged (no app_chapter fields).

## Quality requirements
```
Q-103 Tag: Correctness.Crosswalk
     Scale: NeetLive chapters without a primary mapping or reason + app chapters unreachable + questions whose app_chapter disagrees with the topic rule
     Meter: new suite chapter_crosswalk_iso108
     Must: 0
     Plan: 0
Q-104 Tag: Privacy.Package
     Scale: card answers/explanations reachable from any public route, build file or page source
     Meter: scan of the build + route scan
     Must: 0
     Plan: 0
Q-105 Tag: Correctness.RankAsServed
     Scale: differences between the app server's answer bytes and what NeetLive returns (envelope excluded), DB writes of rank data, recomputed numbers
     Meter: new suite rank_relay_iso108 against a stand-in app server with the real paths/headers
     Must: 0
     Plan: 0
Q-106 Tag: Regression.Unchanged
     Scale: failing guards / e1_tests / smoke104 / parity107 / byte-diff (additive fields declared) / JeeLive suites
     Meter: full regression
     Must: 0
     Plan: 0
Q-107 Tag: Performance.Speed
     Scale: p50 change on student paths (A/B)
     Meter: ab93 paired runs
     Must: ≤ +5 %
     Plan: ≤ 0 %
```
