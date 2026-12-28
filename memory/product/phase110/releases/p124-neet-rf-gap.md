# Content release p124-neet-rf-gap

Built 2026-12-28T23:24:22Z. Revert: `cd /app/backend && python3 -m content_build.rfgap124 revert p124-neet-rf-gap`

- New NEET Rapid Fire questions now served: **1020**, each written only from one verified NEET Wit Card (`source_card_id`).
- Bundle diff against the bundle before P124 (commit d9fb63f2): content_cards **1,214 added** (1,020 served + 194 quarantined, kept unserved), 0 changed, 0 removed; witcards 0 added, **29 changed** (only `figure_history` audit lines; nothing a student sees), 0 removed.
- Revert + re-apply was run once (JRN-12405): 1,020 -> 0 served -> 1,020 served.

| Chapter | New questions |
|---|---|
| `neet-chem-11-classification-of-elements-and-periodicity-in-properties` | 18 |
| `neet-chem-11-hydrocarbons` | 26 |
| `neet-chem-11-organic-chemistry-some-basic-principles-and-techniques` | 20 |
| `neet-chem-11-redox-reactions` | 27 |
| `neet-chem-11-structure-of-atom` | 25 |
| `neet-chem-11-thermodynamics` | 21 |
| `neet-chem-12-alcohols-phenols-and-ethers` | 27 |
| `neet-chem-12-aldehydes-ketones-and-carboxylic-acids` | 23 |
| `neet-chem-12-amines` | 25 |
| `neet-chem-12-biomolecules` | 30 |
| `neet-chem-12-chemical-kinetics` | 20 |
| `neet-chem-12-coordination-compounds` | 18 |
| `neet-chem-12-electrochemistry` | 21 |
| `neet-chem-12-haloalkanes-and-haloarenes` | 21 |
| `neet-chem-12-p-block-elements` | 16 |
| `neet-chem-12-principles-related-to-practical-chemistry` | 23 |
| `neet-chem-12-solutions` | 17 |
| `neet-chem-12-the-d-and-f-block-elements` | 16 |
| `neet-phy-11-gravitation` | 21 |
| `neet-phy-11-kinetic-theory` | 19 |
| `neet-phy-11-laws-of-motion` | 26 |
| `neet-phy-11-mechanical-properties-of-fluids` | 28 |
| `neet-phy-11-mechanical-properties-of-solids` | 23 |
| `neet-phy-11-motion-in-a-plane` | 24 |
| `neet-phy-11-oscillations` | 17 |
| `neet-phy-11-system-of-particles-and-rotational-motion` | 25 |
| `neet-phy-11-thermal-properties-of-matter` | 27 |
| `neet-phy-11-thermodynamics` | 20 |
| `neet-phy-11-units-and-measurement` | 16 |
| `neet-phy-11-waves` | 25 |
| `neet-phy-12-alternating-current` | 28 |
| `neet-phy-12-atoms` | 13 |
| `neet-phy-12-current-electricity` | 20 |
| `neet-phy-12-dual-nature-of-radiation-and-matter` | 22 |
| `neet-phy-12-electric-charges-and-fields` | 30 |
| `neet-phy-12-electromagnetic-induction` | 26 |
| `neet-phy-12-electromagnetic-waves` | 27 |
| `neet-phy-12-electrostatic-potential-and-capacitance` | 14 |
| `neet-phy-12-experimental-skills` | 30 |
| `neet-phy-12-magnetism-and-matter` | 28 |
| `neet-phy-12-moving-charges-and-magnetism` | 27 |
| `neet-phy-12-nuclei` | 20 |
| `neet-phy-12-ray-optics-and-optical-instruments` | 22 |
| `neet-phy-12-semiconductor-electronics-materials-devices-and-simple-circuits` | 26 |
| `neet-phy-12-wave-optics` | 22 |
