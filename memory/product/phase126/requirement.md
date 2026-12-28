# Phase 126: R2 Bihar (every round) + Kerala (Phases 1–3) state quota

Version: phase-126 (28 Dec 2026). Plan: [plan_v2_rank_first.md](../plan_v2_rank_first.md) P126 (25 pockets). Owner: "Build rank first then all, dont stop." Rules: overview.md F-66, F-71 and Phase 111 REQ-11101…11108 apply unchanged.

## Goal
A NEET student who picks Bihar sees every official 2025 round (not only R1). A student who picks Kerala sees the official CEE Kerala MBBS last ranks for Phases 1–3, labelled as KEAM ranks. Every number comes from a stored P125 original and passes 20/20.

## Inputs (all from P125 `register.json`, private Object Storage `research-cache/state-quota-2025/`)
- **Bihar (BCECEB):** `UGMAC25_SOCRANK.pdf` (R1+R2 opening/closing), `REV_UGMAC25_TOCRANK.pdf` (revised R3), `UGMAC25_SVR_OCRANK.pdf` (stray), `UGMAC25_SALT.pdf` (R2 allotment, counts only), notice `ADV_UGMAC25_08.pdf`. `UGAAC25_SALT.pdf` is AYUSH: record it as not relevant to MBBS/BDS.
- **Kerala (CEE):** `mbbs_lrank_final.pdf` (Phase 1 final), `mbbs_lrank_p2_final.pdf`, `mbbs_lrank_p3_final2.pdf`; the provisional files (`*_provi.pdf`) are recorded only; `mbbsranklist.pdf` (final KEAM medical rank list, prints AIR + KEAM rank per row); `Medical_rank_provi.pdf` (provisional, not used).
- The existing BR R1 data (ON) and MH data (ON) must not regress.

## Functional requirements
- REQ-12601 [always] The system shall parse each Bihar round (R1, R2, R3 revised, Stray) into the P111 schema with the AIR and the category ranks exactly as printed.
- REQ-12602 [always] The system shall keep the existing Bihar R1 rows byte-equal unless the R1+R2 file proves a row wrong (each change listed in evidence.md).
- REQ-12603 [always] The system shall parse Kerala Phase 1, Phase 2 and Phase 3 **final** MBBS last-rank tables (Govt and Self-financing, categories as printed).
- REQ-12604 [unwanted] If a file is provisional, then the system shall record it and never serve it.
- REQ-12605 [always] The system shall label every Kerala rank "KEAM rank (state)" and never "AIR".
- REQ-12606 [always] The system shall never convert an AIR into a state rank, or the reverse, by any formula (a test enforces it).
- REQ-12607 [optional] Where the official KEAM medical rank list prints NEET AIR and KEAM rank on every row, the system shall offer an exact lookup: the student's AIR → the KEAM rank of the nearest printed row at or below that AIR, shown as "Official KEAM list: AIR <a> → KEAM rank <k>" (interpreted).
- REQ-12608 [always] The lookup table shall store only (AIR, KEAM rank, category) pairs: no names, roll numbers or application numbers.
- REQ-12609 [event] When a Kerala student enters their own KEAM rank, the system shall use it instead of the lookup and remember it per student.
- REQ-12610 [unwanted] If neither a lookup row nor an entered KEAM rank exists, then the system shall show "Apna KEAM rank daalo" with an input.
- REQ-12611 [state] While Bihar or Kerala is chosen, the system shall show the latest published round by default, with a round switch listing only the published rounds (interpreted).
- REQ-12612 [unwanted] If a round, quota or category is not in an official file, then the system shall show "Not published" with the official link, never an estimate.
- REQ-12613 [always] The system shall match every Bihar and Kerala college name to our medical college id, with zero silent unmatched rows (unmatched ones shown under their official name and listed in evidence.md).
- REQ-12614 [always] The system shall show the Bihar and Kerala state rows (by round, quota and category) with the source line on each matching medical college page.
- REQ-12615 [always] The system shall show Kerala in the state picker, plus Gujarat and West Bengal as "Not published yet" with their official links, so the picker lists the 12 plan states plus "Other" (interpreted).
- REQ-12616 [always] The system shall show the Kerala domicile/eligibility note copied from an official CEE text with its source, or only the official link if no such text is stored.
- REQ-12617 [always] The system shall flag (internally, never served) every parsed closing rank that differs by more than 15 % from the `sq2025_hints` value for the same college/category, and review each flag against the official file.
- REQ-12618 [always] The system shall turn Kerala ON, and keep the new Bihar rounds ON, only after a 20/20 independent spot-check (second reader `pdftotext -layout`) on every served round.
- REQ-12619 [always] The system shall keep `GET /api/rank/neet/state` backward compatible: a call without `round` returns what the current app expects.
- REQ-12620 [always] The system shall leave Maharashtra, MCC, JEE Rank, Match, RF and everything outside NEET Rank unchanged.

## Quality requirements
```
Q-12601  Tag: Data.SpotCheck
         Scale: random rows matching the official file, per served round
         Meter: second reader (pdftotext -layout) vs API, scripted, 20 rows per round
         Must: 20/20 for every round to be ON
         Plan: 20/20
Q-12602  Tag: Data.Trust (breaks: trust)
         Scale: served values without a stored official source row
         Meter: script over the API
         Must: 0
         Plan: 0
Q-12603  Tag: Data.Privacy (breaks: exposure)
         Scale: names / roll numbers / application numbers in any stored derivative or API
         Meter: scan + test
         Must: 0
         Plan: 0
Q-12604  Tag: Speed.StateView
         Scale: ms from picking the state to the rows painted, at 4× CPU, production web export
         Meter: browser harness, median of 3
         Must: ≤ 600 ms
         Plan: ≤ 300 ms
Q-12605  Tag: Size.StatePayload
         Scale: KB gz per state view response
         Meter: curl --compressed
         Must: ≤ 60 KB
         Plan: ≤ 30 KB
Q-12606  Tag: Regression.Rank
         Scale: diffs in MH / MCC / JEE Rank API responses vs before the phase
         Meter: snapshot diff
         Must: 0
         Plan: 0
```
AI budget: $0 (code parsing only).
