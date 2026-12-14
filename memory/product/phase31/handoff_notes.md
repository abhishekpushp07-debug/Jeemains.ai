# Phase 31 v2: notes for the agent who builds it

Written 12 Dec 2026 by the Phase 30/31-v1 agent, who ran out of working context before starting v2. No v2 code exists yet.
The app is at the verified Phase 30 state (the v1 work is reverted; ideas only in /tmp/p31/reverted, which may not survive a restart).

## Our Rank data, as found (backend/features/rank, data in backend/data/rank/)
- JoSAA/JAC (JEE Main): `jee_seats.INST`, 115 institutes (`name, short, city, state, type NIT/IIIT/GFTI/DELHI, body josaa|jac`). Index i = inst id.
  JoSAA covers NITs/IIITs/GFTIs only; IITs come from JEE Advanced. JAC colleges: Cut off shows only R1-R4 (`jee_cutoff.JAC_COLUMNS`) and no 2025 column.
  Seats per program: `jee_cutoff.JEE_SEATS` (JoSAA 2026 seat matrix); JAC has no seat counts.
- JEE Advanced: `x_seats.exam_of("adv").meta()["colleges"]`, 24 (23 IITs + IISc, kind "IISc").
- WBJEE: `x_seats.exam_of("wb").meta()["colleges"]`, 87 (kind Govt / Private). No seat counts in adv/wb data.
- COMEDK: `comedk.INFO` lists 151 colleges; only 148 (`comedk.BY_COLLEGE`) have 2026 Engineering GM seats (E136, E143, E144 have none).
  Per course: closing ranks R1-R4, 2025 final, GM seats and `fee` (yearly, from the official COMEDK seat matrix & fee PDF, `comedk.meta()["sources"]`).
- BITSAT: `bitsat.ROWS`, 3 campuses (Pilani, Goa, Hyderabad), cutoffs 2022-2026, no rounds, no seat counts.
- De-duplication across exams: only one real overlap was found, GKCIET Malda (JEE Main inst + WBJEE), spelled "Choudhary" vs "Choudhury".
  Rule that worked: same city AND (same name before the first comma / "-Place", or same short name, or same consonants of that name),
  never merging two colleges of the same exam. NITs all start "National Institute of Technology, <place>", so never key on the part before the comma alone.
- In total: 380 exam-college entries, which collapse to 379 unique institutes.

## Cut offs for a college page (the Rank tools' own answers)
- JEE Main: POST /api/rank/cutoff {exam:"jee", by:"college", key:str(inst), category, female, pwd, state} and POST /api/rank/target/jee.
- COMEDK: POST /api/rank/cutoff {exam:"comedk", by:"college", key:code}, POST /api/rank/target/comedk {code}.
- BITSAT: POST /api/rank/cutoff {exam:"bitsat", by:"college", key:campus}.
- JEE Adv / WBJEE: POST /api/rank/x/{exam}/college {id, category, female, pwd, home, tfw}. Send the fields the way `xApi.toXBody` does.
- A 300-pick equality test against these passed with 0 differences in v1 (pattern in /tmp/p31/reverted/test_phase31_colleges.py).

## Known stale check (not from Phase 31)
- `chooser-and-home-per-exam` expects 4 story rings on Home; Home shows 6. It was failing since 10 Dec 2026.
