# Phase 109 · Witcircle app team's answers applied (Rank with no key, Experimental Skills, files for the app team)

Phase version: phase-109
Context: on 18 Dec 2026 the owner forwarded the app team's reply (their `/app/memory/NEETLIVE_REPLY_P108.md`). Production was redeployed and the read-only check gave 15/15.

The reply says:
- **App server addresses:**
  - live: `https://jeelive-mobile.emergent.host`. Checked read-only 18 Dec: `GET /api/rank/neet` gives 200 with the NTA tables; `GET /api/rank/x/neet/meta` gives 422 "Input should be 'adv' or 'wb'", because the NEET college tools are not published there yet.
  - testing only: `https://witcircle-rank--4cbieztq.preview.emergentagent.com`. Checked 18 Dec: `/api/rank/neet` 200 and `/api/rank/x/neet/meta` 200. This address is temporary and must never be used for students.
- **No key for Rank / college:** the data is public. Each call needs only `X-WC-Build: 1` and `X-WC-Type: neet.12|neet.11`.
- **The accounts/tests key** is NeetLive's own (Phase 107 App connection). The app team builds their side once they have our staging API (the preview), its key (given via secure card) and the contract.
- **`/meta`:** for NEET the app uses its own three rank endpoints, so it needs no `/api/meta` from NeetLive.
- **"Experimental Skills":** map per question by experiment:
  - Vernier callipers / screw gauge → Units & Measurements;
  - pendulum → Oscillations;
  - meter bridge → Current Electricity;
  - lens → Ray Optics;
  - every chemistry practical → Practical Chemistry;
  - not sure → leave `app_chapter` empty, so that no Quiz opens rather than a wrong one.
- **Still open** (the questions below go to the app team as a written message):
  - P107 Q2 `/api/catalogue`;
  - P107 Q3 `/profile`;
  - P107 Q4 the class field name;
  - P108 Q1 match on `app_chapter`;
  - P108 Q3 the 5-minute cache.

## Overall goal
Rank and the college tools work on NeetLive with only the app server address set. With the live address, NTA tables and marks→AIR work now, and the college tools show "jaldi aa raha hai" until the app publishes them. Experimental Skills questions open the right Quiz chapter or none. The owner can download, in one click, every file the app team needs.

## Functional requirements
- REQ-709 [state] While `WITCIRCLE_APP_API` is set and the owner's Rank switch is On, the Rank relay shall work without `APP_SERVER_KEY`, sending `X-JL-Relay` only when a key is set.
- REQ-710 [unwanted] If the app server answers a college tool with any non-2xx status other than 5xx (e.g. 422, 404, 423), then the system shall show that tool as "jaldi aa raha hai" with no raw error text, while the NTA tables and marks→AIR keep working.
- REQ-711 [always] The Experimental Skills crosswalk shall resolve per question, by its experiment, following the app team's full table in `memory/neetlive/incoming/pkg_v2/*/APP_TEAM_REPLY_P108.md` §3:
  - Vernier callipers / screw gauge / metre scale → Units & Measurements;
  - simple pendulum → Oscillations;
  - Young's modulus → Elasticity;
  - surface tension / viscosity / terminal velocity → Fluid Mechanics;
  - resonance tube / speed of sound → Waves;
  - specific heat / method of mixtures → Thermal Properties;
  - resistivity / Ohm's law / metre bridge / potentiometer → Current Electricity;
  - galvanometer resistance / figure of merit → Magnetic Effects of Current;
  - focal length of a mirror or lens / refractive index / prism → Ray Optics;
  - p-n junction / Zener diode → Semiconductors;
  - every chemistry practical → Practical Chemistry;
  - anything not matched → `app_chapter: null`, `app_chapters: []`.

  The rules shall be listed in `chapter_crosswalk_v1.json` (version bumped to 1.1), using the app's exact keys from `app_chapters_v1.json`.
- REQ-712 [event] When the owner opens Super Admin › App connection, the system shall offer owner-only downloads of the files the app team needs. The files shall be shipped inside the backend assets and never served publicly. They are:
  - NEETLIVE_APP_API_V1.md;
  - an updated APP_TEAM_HANDOVER (P107 + P108 merged, with the app team's answers marked "answered" and only the still-open questions asked);
  - chapter_crosswalk_v1.json;
  - app_chapters_v1.json.
- REQ-713 [always] The merged handover file shall ask only the 5 still-open questions, and shall contain no key value.
- REQ-714 [always] The temporary testing address shall never be used for students: it may be set only in the preview's test slot, and the docs and go-live checklist shall say so.
- REQ-715 [always] With `WITCIRCLE_APP_API` unset or the Rank switch Off, NeetLive shall behave exactly as after Phase 108: 0 requests and the calm state.

## Quality requirements
```
Q-108 Tag: Correctness.RankNoKey
     Scale: rank/college calls that fail only because no key is set, or that show a raw error to students
     Meter: rank_relay_iso108 (extended) + a real read-only run against the testing app server
     Must: 0
     Plan: 0
Q-109 Tag: Correctness.ExperimentalSkills
     Scale: Experimental Skills test questions whose app_chapter breaks the app team's rule (wrong chapter, or a guess where it should be null)
     Meter: chapter_crosswalk_iso108 (extended) with TEST questions per rule
     Must: 0
     Plan: 0
Q-110 Tag: Security.Downloads
     Scale: app-team files reachable without the owner session, or containing key values
     Meter: route scan + file scan
     Must: 0
     Plan: 0
Q-111 Tag: Regression.Unchanged
     Scale: failing guards / e1_tests / smoke104 / parity107 / site_flags_real / JeeLive suites
     Meter: full regression
     Must: 0
     Plan: 0
```
