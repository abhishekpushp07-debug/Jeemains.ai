# Known content gates (accepted by root for this deploy, iteration_151)

Each gate is an `xfail(strict=True)` in `backend/e1_tests/conftest.py::_KNOWN`. When a fix makes one pass, the suite fails
(XPASS). At that point, remove the entry and close the item. No cards were hidden for these.

| id | gate (tests) | current vs target | cards affected | proposed fix |
|---|---|---|---|---|
| KG-01 | one figure per card: p62_coverage_mix, p62_physics_end::coverage_and_keys, p62b2::counts_latex_keys, p62c::sample_chapters | 16 figure keys shared by 2+ served cards (6 of them in Physics thermodynamics) vs 0 | ~37 cards (e.g. wc-phy12-ei-v3-005/…, wc-bio11-baeog-v3-014/015/016) | the vrepass lane gives each card its own NCERT figure, or drops the figure on the later card |
| KG-02 | text-only share: p62_physics_end::text_share_report (36% cap), p62b34::text_family_share_under_caps | 46% (4725/10182) text-only vs ≤ 36%; family caps over | Physics-end + Chemistry b34 chapters | add figures/diagrams to text-only cards (vrepass), newest additions first |
| KG-03 | NCERT section coverage: p62b34::every_section_covered_and_keys_unique | Some Basic Concepts of Chemistry §1.2 has 0 cards vs ≥ 1 | 1 section | write one verified §1.2 card (Nature of Matter) |
| KG-04 | no "two-box" card faces: p62g::no_two_box_cardface | 34 figures in Human Reproduction are title + sentence boxes vs 0 | 34 cards | re-render as real diagrams (vrepass) |
| KG-05 | lab source line: p62i::lab_units_source_and_fragments | 208 of 286 practical-chemistry cards have no Lab Manual source line vs 0 | 208 cards | their `ncert` field cites syllabus units ("NCERT Chemistry Lab Manual, 1.4 Preparation …"), not a verified Lab Manual experiment. A source line can't be added by script without guessing, so this needs a hand mapping to the Lab Manual (Class XI/XII Exp n) |
| KG-06 | PYQ shortcut: wc_content::chapter_payloads_and_etag (random sample, non-strict) | 49 of 49 PYQ cards have no shortcut vs all | 49 cards | the PYQ lane writes one shortcut per card |
