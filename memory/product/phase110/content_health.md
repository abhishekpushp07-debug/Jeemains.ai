# Phase 110 · Content health (per chapter)

Generated 2026-12-28T23:24:47Z by `python3 -m content_build.quality report`. Machine-readable: `content_health.json`.

## Totals

- Wit Cards broken (served): **0**; Rapid Fire broken (served): **0**; Match published sets failing a rule: **3**; story rings with a bad slide: **0**; colleges with a field problem: **1**.
- Rank data: `{"jee_main_2026": {"rows": 10733, "bad_categories": {}, "opening_gt_closing": 0, "non_monotonic_mark_tables": 0}, "comedk_2026": {"marks_rank_sources": 3, "rank_not_monotonic": 0}}`
- Safe mechanical fixes available: **0** (whitespace / invisible characters / doubled LaTeX escapes).
- RF serving today: verified share **99.5%** of chapter-served rows; verified-first possible in **157 / 157** chapters (≥ 20 verified).
- Syllabus labels in RF data: `{"NEET": 6125, "JEE Main": 22307, "BITSAT": 5422, "NEET UG": 5937}` → shown as one label via `{"NEET": "NEET", "NEET UG": "NEET", "NEET-UG": "NEET", "NEET (UG)": "NEET"}`.
- NEET chapters with **no** Wit Cards after id mapping: **0**; with 1–9: **0**.

## Chapters

| Chapter | Exam | WC ok / broken / quar. | RF verified / pending / broken / quar. | Flag |
|---|---|---|---|---|
| Chemical Bonding and Molecular Structure (`jee-chem-11-chemical-bonding-and-molecular-structure`) | JEE | 202 / 0 / 0 | 286 / 3 / 0 / 3 |  |
| Classification of Elements and Periodicity in Properties (`jee-chem-11-classification-of-elements-and-periodicity-in-properties`) | JEE | 201 / 0 / 0 | 286 / 0 / 0 / 1 |  |
| Equilibrium (`jee-chem-11-equilibrium`) | JEE | 119 / 0 / 0 | 575 / 0 / 0 / 5 |  |
| Hydrocarbons (`jee-chem-11-hydrocarbons`) | JEE | 241 / 0 / 0 | 287 / 1 / 0 / 0 |  |
| Organic Chemistry – Some Basic Principles and Techniques (`jee-chem-11-organic-chemistry-some-basic-principles-and-techniques`) | JEE | 263 / 0 / 0 | 521 / 6 / 0 / 2 |  |
| Redox Reactions (`jee-chem-11-redox-reactions`) | JEE | 209 / 0 / 0 | 257 / 5 / 0 / 4 |  |
| Some Basic Concepts of Chemistry (`jee-chem-11-some-basic-concepts-of-chemistry`) | JEE | 77 / 0 / 0 | 277 / 0 / 0 / 1 |  |
| Structure of Atom (`jee-chem-11-structure-of-atom`) | JEE | 80 / 0 / 0 | 291 / 6 / 0 / 0 |  |
| Thermodynamics (`jee-chem-11-thermodynamics`) | JEE | 199 / 0 / 0 | 273 / 0 / 0 / 0 |  |
| Alcohols, Phenols and Ethers (`jee-chem-12-alcohols-phenols-and-ethers`) | JEE | 172 / 0 / 0 | 239 / 3 / 0 / 1 |  |
| Aldehydes, Ketones and Carboxylic Acids (`jee-chem-12-aldehydes-ketones-and-carboxylic-acids`) | JEE | 166 / 0 / 0 | 259 / 0 / 0 / 2 |  |
| Amines (`jee-chem-12-amines`) | JEE | 138 / 0 / 0 | 253 / 0 / 0 / 0 |  |
| Biomolecules (`jee-chem-12-biomolecules`) | JEE | 183 / 0 / 0 | 325 / 0 / 0 / 1 |  |
| Chemical Kinetics (`jee-chem-12-chemical-kinetics`) | JEE | 138 / 0 / 0 | 286 / 1 / 0 / 0 |  |
| Coordination Compounds (`jee-chem-12-coordination-compounds`) | JEE | 157 / 0 / 0 | 275 / 0 / 0 / 1 |  |
| Electrochemistry (`jee-chem-12-electrochemistry`) | JEE | 176 / 0 / 0 | 279 / 1 / 0 / 0 |  |
| Haloalkanes and Haloarenes (`jee-chem-12-haloalkanes-and-haloarenes`) | JEE | 192 / 0 / 0 | 284 / 0 / 0 / 2 |  |
| p-Block Elements (`jee-chem-12-p-block-elements`) | JEE | 205 / 0 / 0 | 276 / 0 / 0 / 3 |  |
| Principles Related to Practical Chemistry (`jee-chem-12-principles-related-to-practical-chemistry`) | JEE | 287 / 0 / 0 | 335 / 1 / 0 / 1 |  |
| Solutions (`jee-chem-12-solutions`) | JEE | 194 / 0 / 0 | 253 / 1 / 0 / 0 |  |
| The d- and f-Block Elements (`jee-chem-12-the-d-and-f-block-elements`) | JEE | 308 / 0 / 0 | 246 / 0 / 0 / 0 |  |
| Binomial Theorem (`jee-math-11-binomial-theorem`) | JEE | 84 / 0 / 0 | 252 / 0 / 0 / 4 |  |
| Complex Numbers and Quadratic Equations (`jee-math-11-complex-numbers-and-quadratic-equations`) | JEE | 80 / 0 / 0 | 474 / 1 / 0 / 4 |  |
| Conic Sections (`jee-math-11-conic-sections`) | JEE | 132 / 0 / 0 | 1249 / 26 / 0 / 6 |  |
| Introduction to Three Dimensional Geometry (`jee-math-11-introduction-to-three-dimensional-geometry`) | JEE | 72 / 0 / 0 | 59 / 6 / 0 / 0 |  |
| Limits and Derivatives (`jee-math-11-limits-and-derivatives`) | JEE | 165 / 0 / 0 | 257 / 8 / 0 / 2 |  |
| Permutations and Combinations (`jee-math-11-permutations-and-combinations`) | JEE | 96 / 0 / 0 | 259 / 0 / 0 / 1 |  |
| Probability (`jee-math-11-probability`) | JEE | 114 / 0 / 0 | 60 / 0 / 0 / 0 |  |
| Relations and Functions (`jee-math-11-relations-and-functions`) | JEE | 98 / 0 / 0 | 288 / 0 / 0 / 0 |  |
| Sequences and Series (`jee-math-11-sequences-and-series`) | JEE | 107 / 0 / 0 | 310 / 0 / 0 / 10 |  |
| Sets (`jee-math-11-sets`) | JEE | 149 / 0 / 0 | 77 / 0 / 0 / 0 |  |
| Statistics (`jee-math-11-statistics`) | JEE | 148 / 0 / 0 | 261 / 0 / 0 / 0 |  |
| Straight Lines (`jee-math-11-straight-lines`) | JEE | 98 / 0 / 0 | 326 / 0 / 0 / 2 |  |
| Trigonometric Functions (`jee-math-11-trigonometric-functions`) | JEE | 163 / 0 / 0 | 268 / 0 / 0 / 3 |  |
| Application of Derivatives (`jee-math-12-application-of-derivatives`) | JEE | 164 / 0 / 0 | 228 / 0 / 0 / 2 |  |
| Application of Integrals (`jee-math-12-application-of-integrals`) | JEE | 87 / 0 / 0 | 233 / 1 / 0 / 4 |  |
| Continuity and Differentiability (`jee-math-12-continuity-and-differentiability`) | JEE | 175 / 0 / 0 | 272 / 0 / 0 / 3 |  |
| Determinants (`jee-math-12-determinants`) | JEE | 113 / 0 / 0 | 162 / 0 / 0 / 1 |  |
| Differential Equations (`jee-math-12-differential-equations`) | JEE | 117 / 0 / 0 | 223 / 0 / 0 / 1 |  |
| Integrals (`jee-math-12-integrals`) | JEE | 166 / 0 / 0 | 511 / 0 / 0 / 6 |  |
| Inverse Trigonometric Functions (`jee-math-12-inverse-trigonometric-functions`) | JEE | 91 / 0 / 0 | 299 / 0 / 0 / 0 |  |
| Matrices (`jee-math-12-matrices`) | JEE | 119 / 0 / 0 | 110 / 0 / 0 / 1 |  |
| Probability (`jee-math-12-probability`) | JEE | 163 / 0 / 0 | 155 / 0 / 0 / 0 |  |
| Relations and Functions (`jee-math-12-relations-and-functions`) | JEE | 125 / 0 / 0 | 84 / 0 / 0 / 0 |  |
| Three Dimensional Geometry (`jee-math-12-three-dimensional-geometry`) | JEE | 80 / 0 / 0 | 305 / 0 / 0 / 0 |  |
| Vector Algebra (`jee-math-12-vector-algebra`) | JEE | 126 / 0 / 0 | 271 / 0 / 0 / 5 |  |
| Gravitation (`jee-phy-11-gravitation`) | JEE | 134 / 0 / 0 | 286 / 0 / 0 / 0 |  |
| Kinetic Theory (`jee-phy-11-kinetic-theory`) | JEE | 139 / 0 / 0 | 271 / 0 / 0 / 1 |  |
| Laws of Motion (`jee-phy-11-laws-of-motion`) | JEE | 104 / 0 / 0 | 501 / 0 / 0 / 0 |  |
| Mechanical Properties of Fluids (`jee-phy-11-mechanical-properties-of-fluids`) | JEE | 178 / 0 / 0 | 246 / 0 / 0 / 2 |  |
| Mechanical Properties of Solids (`jee-phy-11-mechanical-properties-of-solids`) | JEE | 59 / 0 / 0 | 281 / 0 / 0 / 0 |  |
| Motion in a Plane (`jee-phy-11-motion-in-a-plane`) | JEE | 154 / 0 / 0 | 217 / 0 / 0 / 1 |  |
| Motion in a Straight Line (`jee-phy-11-motion-in-a-straight-line`) | JEE | 62 / 0 / 0 | 132 / 0 / 0 / 1 |  |
| Oscillations (`jee-phy-11-oscillations`) | JEE | 56 / 0 / 0 | 277 / 0 / 0 / 1 |  |
| System of Particles and Rotational Motion (`jee-phy-11-system-of-particles-and-rotational-motion`) | JEE | 139 / 0 / 0 | 474 / 15 / 0 / 0 |  |
| Thermal Properties of Matter (`jee-phy-11-thermal-properties-of-matter`) | JEE | 194 / 0 / 0 | 268 / 6 / 0 / 1 |  |
| Thermodynamics (`jee-phy-11-thermodynamics`) | JEE | 97 / 0 / 0 | 329 / 0 / 0 / 0 |  |
| Units and Measurement (`jee-phy-11-units-and-measurement`) | JEE | 55 / 0 / 0 | 316 / 1 / 0 / 1 |  |
| Waves (`jee-phy-11-waves`) | JEE | 160 / 0 / 0 | 303 / 0 / 0 / 1 |  |
| Work, Energy and Power (`jee-phy-11-work-energy-and-power`) | JEE | 72 / 0 / 0 | 376 / 8 / 0 / 2 |  |
| Alternating Current (`jee-phy-12-alternating-current`) | JEE | 78 / 0 / 0 | 326 / 0 / 0 / 0 |  |
| Atoms (`jee-phy-12-atoms`) | JEE | 75 / 0 / 0 | 293 / 1 / 0 / 2 |  |
| Current Electricity (`jee-phy-12-current-electricity`) | JEE | 80 / 0 / 0 | 303 / 0 / 0 / 0 |  |
| Dual Nature of Radiation and Matter (`jee-phy-12-dual-nature-of-radiation-and-matter`) | JEE | 57 / 0 / 0 | 402 / 0 / 0 / 2 |  |
| Electric Charges and Fields (`jee-phy-12-electric-charges-and-fields`) | JEE | 207 / 0 / 0 | 137 / 1 / 0 / 0 |  |
| Electromagnetic Induction (`jee-phy-12-electromagnetic-induction`) | JEE | 64 / 0 / 0 | 322 / 0 / 0 / 0 |  |
| Electromagnetic Waves (`jee-phy-12-electromagnetic-waves`) | JEE | 71 / 0 / 0 | 307 / 9 / 0 / 1 |  |
| Electrostatic Potential and Capacitance (`jee-phy-12-electrostatic-potential-and-capacitance`) | JEE | 137 / 0 / 0 | 424 / 10 / 0 / 0 |  |
| Experimental Skills (`jee-phy-12-experimental-skills`) | JEE | 263 / 0 / 0 | 122 / 0 / 0 / 0 |  |
| Magnetism and Matter (`jee-phy-12-magnetism-and-matter`) | JEE | 62 / 0 / 0 | 309 / 0 / 0 / 1 |  |
| Moving Charges and Magnetism (`jee-phy-12-moving-charges-and-magnetism`) | JEE | 145 / 0 / 0 | 319 / 0 / 0 / 0 |  |
| Nuclei (`jee-phy-12-nuclei`) | JEE | 64 / 0 / 0 | 294 / 8 / 0 / 1 |  |
| Ray Optics and Optical Instruments (`jee-phy-12-ray-optics-and-optical-instruments`) | JEE | 128 / 0 / 0 | 283 / 0 / 0 / 3 |  |
| Semiconductor Electronics: Materials, Devices and Simple Circuits (`jee-phy-12-semiconductor-electronics-materials-devices-and-simple-circuits`) | JEE | 103 / 0 / 0 | 289 / 1 / 0 / 0 |  |
| Wave Optics (`jee-phy-12-wave-optics`) | JEE | 112 / 0 / 0 | 307 / 0 / 0 / 0 |  |
| Anatomy of Flowering Plants (`neet-bio-11-anatomy-of-flowering-plants`) | NEET | 108 / 0 / 0 | 108 / 0 / 0 / 3 |  |
| Animal Kingdom (`neet-bio-11-animal-kingdom`) | NEET | 133 / 0 / 0 | 384 / 0 / 0 / 16 |  |
| Biological Classification (`neet-bio-11-biological-classification`) | NEET | 122 / 0 / 0 | 176 / 0 / 0 / 8 |  |
| Biomolecules (`neet-bio-11-biomolecules`) | NEET | 135 / 0 / 0 | 111 / 0 / 0 / 1 |  |
| Body Fluids and Circulation (`neet-bio-11-body-fluids-and-circulation`) | NEET | 105 / 0 / 0 | 245 / 0 / 0 / 27 |  |
| Breathing and Exchange of Gases (`neet-bio-11-breathing-and-exchange-of-gases`) | NEET | 89 / 0 / 0 | 200 / 0 / 0 / 3 |  |
| Cell Cycle and Cell Division (`neet-bio-11-cell-cycle-and-cell-division`) | NEET | 85 / 0 / 0 | 215 / 0 / 0 / 7 |  |
| Cell: The Unit of Life (`neet-bio-11-cell-the-unit-of-life`) | NEET | 122 / 0 / 0 | 269 / 0 / 0 / 18 |  |
| Chemical Coordination and Integration (`neet-bio-11-chemical-coordination-and-integration`) | NEET | 92 / 0 / 0 | 140 / 0 / 0 / 5 |  |
| Excretory Products and their Elimination (`neet-bio-11-excretory-products-and-their-elimination`) | NEET | 78 / 0 / 0 | 173 / 0 / 0 / 12 |  |
| Locomotion and Movement (`neet-bio-11-locomotion-and-movement`) | NEET | 110 / 0 / 0 | 128 / 0 / 0 / 5 |  |
| Morphology of Flowering Plants (`neet-bio-11-morphology-of-flowering-plants`) | NEET | 197 / 0 / 0 | 254 / 0 / 0 / 15 |  |
| Neural Control and Coordination (`neet-bio-11-neural-control-and-coordination`) | NEET | 88 / 0 / 0 | 108 / 0 / 0 / 0 |  |
| Photosynthesis in Higher Plants (`neet-bio-11-photosynthesis-in-higher-plants`) | NEET | 119 / 0 / 0 | 193 / 0 / 0 / 10 |  |
| Plant Growth and Development (`neet-bio-11-plant-growth-and-development`) | NEET | 95 / 0 / 0 | 100 / 0 / 0 / 0 |  |
| Plant Kingdom (`neet-bio-11-plant-kingdom`) | NEET | 103 / 0 / 0 | 284 / 0 / 0 / 22 |  |
| Respiration in Plants (`neet-bio-11-respiration-in-plants`) | NEET | 96 / 0 / 0 | 189 / 0 / 0 / 9 |  |
| Structural Organisation in Animals (`neet-bio-11-structural-organisation-in-animals`) | NEET | 150 / 0 / 0 | 92 / 0 / 0 / 7 |  |
| The Living World (`neet-bio-11-the-living-world`) | NEET | 91 / 0 / 0 | 123 / 0 / 0 / 0 |  |
| Biodiversity and Conservation (`neet-bio-12-biodiversity-and-conservation`) | NEET | 110 / 0 / 0 | 101 / 0 / 0 / 0 |  |
| Biotechnology and its Applications (`neet-bio-12-biotechnology-and-its-applications`) | NEET | 82 / 0 / 0 | 104 / 0 / 0 / 2 |  |
| Biotechnology: Principles and Processes (`neet-bio-12-biotechnology-principles-and-processes`) | NEET | 91 / 0 / 0 | 136 / 0 / 0 / 2 |  |
| Ecosystem (`neet-bio-12-ecosystem`) | NEET | 84 / 0 / 0 | 168 / 0 / 0 / 10 |  |
| Evolution (`neet-bio-12-evolution`) | NEET | 107 / 0 / 0 | 118 / 0 / 0 / 2 |  |
| Human Health and Disease (`neet-bio-12-human-health-and-disease`) | NEET | 146 / 0 / 0 | 132 / 0 / 0 / 1 |  |
| Human Reproduction (`neet-bio-12-human-reproduction`) | NEET | 133 / 0 / 0 | 247 / 0 / 0 / 21 |  |
| Microbes in Human Welfare (`neet-bio-12-microbes-in-human-welfare`) | NEET | 81 / 0 / 0 | 128 / 0 / 0 / 4 |  |
| Molecular Basis of Inheritance (`neet-bio-12-molecular-basis-of-inheritance`) | NEET | 191 / 0 / 0 | 276 / 0 / 0 / 13 |  |
| Organisms and Populations (`neet-bio-12-organisms-and-populations`) | NEET | 115 / 0 / 0 | 131 / 0 / 0 / 5 |  |
| Principles of Inheritance and Variation (`neet-bio-12-principles-of-inheritance-and-variation`) | NEET | 122 / 0 / 0 | 177 / 0 / 0 / 15 |  |
| Reproductive Health (`neet-bio-12-reproductive-health`) | NEET | 101 / 0 / 0 | 106 / 0 / 0 / 1 |  |
| Sexual Reproduction in Flowering Plants (`neet-bio-12-sexual-reproduction-in-flowering-plants`) | NEET | 195 / 0 / 0 | 243 / 0 / 0 / 6 |  |
| Chemical Bonding and Molecular Structure (`neet-chem-11-chemical-bonding-and-molecular-structure`) | NEET | 202 / 0 / 0 | 434 / 3 / 0 / 6 |  |
| Classification of Elements and Periodicity in Properties (`neet-chem-11-classification-of-elements-and-periodicity-in-properties`) | NEET | 201 / 0 / 0 | 316 / 0 / 0 / 9 |  |
| Equilibrium (`neet-chem-11-equilibrium`) | NEET | 119 / 0 / 0 | 594 / 1 / 0 / 6 |  |
| Hydrocarbons (`neet-chem-11-hydrocarbons`) | NEET | 241 / 0 / 0 | 317 / 1 / 0 / 6 |  |
| Organic Chemistry – Some Basic Principles and Techniques (`neet-chem-11-organic-chemistry-some-basic-principles-and-techniques`) | NEET | 263 / 0 / 0 | 551 / 7 / 0 / 7 |  |
| Redox Reactions (`neet-chem-11-redox-reactions`) | NEET | 209 / 0 / 0 | 287 / 5 / 0 / 9 |  |
| Some Basic Concepts of Chemistry (`neet-chem-11-some-basic-concepts-of-chemistry`) | NEET | 77 / 0 / 0 | 308 / 0 / 0 / 1 |  |
| Structure of Atom (`neet-chem-11-structure-of-atom`) | NEET | 80 / 0 / 0 | 321 / 6 / 0 / 3 |  |
| Thermodynamics (`neet-chem-11-thermodynamics`) | NEET | 199 / 0 / 0 | 303 / 0 / 0 / 3 |  |
| Alcohols, Phenols and Ethers (`neet-chem-12-alcohols-phenols-and-ethers`) | NEET | 172 / 0 / 0 | 269 / 3 / 0 / 4 |  |
| Aldehydes, Ketones and Carboxylic Acids (`neet-chem-12-aldehydes-ketones-and-carboxylic-acids`) | NEET | 166 / 0 / 0 | 289 / 0 / 0 / 10 |  |
| Amines (`neet-chem-12-amines`) | NEET | 138 / 0 / 0 | 283 / 3 / 0 / 13 |  |
| Biomolecules (`neet-chem-12-biomolecules`) | NEET | 183 / 0 / 0 | 355 / 0 / 0 / 6 |  |
| Chemical Kinetics (`neet-chem-12-chemical-kinetics`) | NEET | 138 / 0 / 0 | 316 / 1 / 0 / 2 |  |
| Coordination Compounds (`neet-chem-12-coordination-compounds`) | NEET | 157 / 0 / 0 | 305 / 2 / 0 / 6 |  |
| Electrochemistry (`neet-chem-12-electrochemistry`) | NEET | 176 / 0 / 0 | 309 / 2 / 0 / 3 |  |
| Haloalkanes and Haloarenes (`neet-chem-12-haloalkanes-and-haloarenes`) | NEET | 192 / 0 / 0 | 314 / 0 / 0 / 12 |  |
| p-Block Elements (`neet-chem-12-p-block-elements`) | NEET | 205 / 0 / 0 | 306 / 0 / 0 / 8 |  |
| Principles Related to Practical Chemistry (`neet-chem-12-principles-related-to-practical-chemistry`) | NEET | 287 / 0 / 0 | 365 / 1 / 0 / 5 |  |
| Solutions (`neet-chem-12-solutions`) | NEET | 194 / 0 / 0 | 283 / 1 / 0 / 5 |  |
| The d- and f-Block Elements (`neet-chem-12-the-d-and-f-block-elements`) | NEET | 308 / 0 / 0 | 276 / 3 / 0 / 2 |  |
| Gravitation (`neet-phy-11-gravitation`) | NEET | 134 / 0 / 0 | 316 / 0 / 0 / 1 |  |
| Kinetic Theory (`neet-phy-11-kinetic-theory`) | NEET | 139 / 0 / 0 | 301 / 0 / 0 / 6 |  |
| Laws of Motion (`neet-phy-11-laws-of-motion`) | NEET | 104 / 0 / 0 | 531 / 0 / 0 / 6 |  |
| Mechanical Properties of Fluids (`neet-phy-11-mechanical-properties-of-fluids`) | NEET | 178 / 0 / 0 | 276 / 0 / 0 / 14 |  |
| Mechanical Properties of Solids (`neet-phy-11-mechanical-properties-of-solids`) | NEET | 59 / 0 / 0 | 311 / 0 / 0 / 3 |  |
| Motion in a Plane (`neet-phy-11-motion-in-a-plane`) | NEET | 154 / 0 / 0 | 247 / 1 / 0 / 2 |  |
| Motion in a Straight Line (`neet-phy-11-motion-in-a-straight-line`) | NEET | 62 / 0 / 0 | 181 / 0 / 0 / 1 |  |
| Oscillations (`neet-phy-11-oscillations`) | NEET | 56 / 0 / 0 | 307 / 0 / 0 / 4 |  |
| System of Particles and Rotational Motion (`neet-phy-11-system-of-particles-and-rotational-motion`) | NEET | 139 / 0 / 0 | 504 / 15 / 0 / 3 |  |
| Thermal Properties of Matter (`neet-phy-11-thermal-properties-of-matter`) | NEET | 194 / 0 / 0 | 298 / 6 / 0 / 4 |  |
| Thermodynamics (`neet-phy-11-thermodynamics`) | NEET | 97 / 0 / 0 | 359 / 0 / 0 / 3 |  |
| Units and Measurement (`neet-phy-11-units-and-measurement`) | NEET | 55 / 0 / 0 | 346 / 1 / 0 / 5 |  |
| Waves (`neet-phy-11-waves`) | NEET | 160 / 0 / 0 | 333 / 0 / 0 / 4 |  |
| Work, Energy and Power (`neet-phy-11-work-energy-and-power`) | NEET | 72 / 0 / 0 | 405 / 8 / 0 / 2 |  |
| Alternating Current (`neet-phy-12-alternating-current`) | NEET | 78 / 0 / 0 | 356 / 0 / 0 / 1 |  |
| Atoms (`neet-phy-12-atoms`) | NEET | 75 / 0 / 0 | 323 / 1 / 0 / 6 |  |
| Current Electricity (`neet-phy-12-current-electricity`) | NEET | 80 / 0 / 0 | 333 / 0 / 0 / 7 |  |
| Dual Nature of Radiation and Matter (`neet-phy-12-dual-nature-of-radiation-and-matter`) | NEET | 57 / 0 / 0 | 432 / 0 / 0 / 8 |  |
| Electric Charges and Fields (`neet-phy-12-electric-charges-and-fields`) | NEET | 207 / 0 / 0 | 167 / 1 / 0 / 4 |  |
| Electromagnetic Induction (`neet-phy-12-electromagnetic-induction`) | NEET | 64 / 0 / 0 | 352 / 0 / 0 / 3 |  |
| Electromagnetic Waves (`neet-phy-12-electromagnetic-waves`) | NEET | 71 / 0 / 0 | 337 / 9 / 0 / 4 |  |
| Electrostatic Potential and Capacitance (`neet-phy-12-electrostatic-potential-and-capacitance`) | NEET | 137 / 0 / 0 | 454 / 10 / 0 / 4 |  |
| Experimental Skills (`neet-phy-12-experimental-skills`) | NEET | 263 / 0 / 0 | 152 / 0 / 0 / 7 |  |
| Magnetism and Matter (`neet-phy-12-magnetism-and-matter`) | NEET | 62 / 0 / 0 | 339 / 2 / 0 / 2 |  |
| Moving Charges and Magnetism (`neet-phy-12-moving-charges-and-magnetism`) | NEET | 145 / 0 / 0 | 349 / 1 / 0 / 2 |  |
| Nuclei (`neet-phy-12-nuclei`) | NEET | 64 / 0 / 0 | 324 / 8 / 0 / 4 |  |
| Ray Optics and Optical Instruments (`neet-phy-12-ray-optics-and-optical-instruments`) | NEET | 128 / 0 / 0 | 313 / 0 / 0 / 5 |  |
| Semiconductor Electronics: Materials, Devices and Simple Circuits (`neet-phy-12-semiconductor-electronics-materials-devices-and-simple-circuits`) | NEET | 103 / 0 / 0 | 319 / 1 / 0 / 1 |  |
| Wave Optics (`neet-phy-12-wave-optics`) | NEET | 112 / 0 / 0 | 337 / 0 / 0 / 4 |  |

## NEET Wit Cards: truly missing chapters


## NEET Wit Cards: thin chapters (< 10)

