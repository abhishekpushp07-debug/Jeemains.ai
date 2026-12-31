# Content release p151-wc-gates

Built 2026-12-31T16:17:21Z. Revert in one command: `cd /app/backend && python3 -m content_build.quality revert p151-wc-gates`

## What students will see change

- Quarantined (hidden, never deleted): **7 Wit Cards**, **0 Rapid Fire questions**.
- Held back (kept serving, chapter would fall below its minimum, flagged for P114/P115): **0**.
- Safe text fixes (spaces, invisible characters, doubled LaTeX escapes): **0** - no visible wording change.

| Content | Chapter | Items hidden |
|---|---|---|
| Wit Cards | `jee-chem-12-p-block-elements` | 1 |
| Wit Cards | `jee-chem-12-principles-related-to-practical-chemistry` | 1 |
| Wit Cards | `jee-math-11-sets` | 1 |
| Wit Cards | `jee-math-12-relations-and-functions` | 1 |
| Wit Cards | `jee-phy-11-waves` | 1 |
| Wit Cards | `jee-phy-12-electrostatic-potential-and-capacitance` | 1 |
| Wit Cards | `neet-bio-12-sexual-reproduction-in-flowering-plants` | 1 |

## Bundle diff against the previous deploy bundle (every id a student could notice)

- **witcards**: 0 added, 7 changed, 0 removed (changed: wc-bio12-srifp-pyq-003, wc-chem12-pbe-v3-178, wc-chem12-prtpc-v3-292, wc-math11-set-v3-082, wc-math12-raf-v3-079, wc-phy11-w-v3-114, wc-phy12-epac-v3-091)
- **content_cards**: 0 added, 0 changed, 0 removed

## Items

- witcards `wc-bio12-srifp-pyq-003`: beyond-NCERT term 'pseudogamy' in a P62h NCERT-clean chapter (test_no_beyond_ncert_terms_srfp_rh)
- witcards `wc-phy11-w-v3-114`: its example is a copy of wc-phy11-w-v3-113's (Example 14.3 steel wire), not about bulk modulus (test_no_duplicate_traps_examples)
- witcards `wc-chem12-pbe-v3-178`: split decimal in the example (test_no_split_decimals_or_unbalanced)
- witcards `wc-math11-set-v3-082`: unbalanced bracket in the core (test_no_split_decimals_or_unbalanced)
- witcards `wc-chem12-prtpc-v3-292`: lab value with units but no source line (test_lab_units_source_and_fragments)
- witcards `wc-math12-raf-v3-079`: flow step is a fragment that points at a textbook example number ('In Example 20, ...') (test_p62e_flow_steps_whole_clauses)
- witcards `wc-phy12-epac-v3-091`: flow steps are fragments ('For calculation, always use the 10^-12 multiplier') (test_p62e_flow_steps_whole_clauses)
