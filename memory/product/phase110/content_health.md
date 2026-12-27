# Phase 110 · Content health (per chapter)

Generated 2026-12-26T18:43:54Z by `python3 -m content_build.quality report`. Machine-readable: `content_health.json`.

## Totals

- Wit Cards broken (served): **0**; Rapid Fire broken (served): **0**; Match published sets failing a rule: **3**; story rings with a bad slide: **0**; colleges with a field problem: **1**.
- Rank data: `{"jee_main_2026": {"rows": 10733, "bad_categories": {}, "opening_gt_closing": 0, "non_monotonic_mark_tables": 0}, "comedk_2026": {"marks_rank_sources": 3, "rank_not_monotonic": 0}}`
- Safe mechanical fixes available: **0** (whitespace / invisible characters / doubled LaTeX escapes).
- RF serving today: verified share **58.5%** of chapter-served rows; verified-first possible in **156 / 157** chapters (≥ 20 verified).
- Syllabus labels in RF data: `{"NEET": 6125, "JEE Main": 22307, "BITSAT": 5422, "NEET UG": 4723}` → shown as one label via `{"NEET": "NEET", "NEET UG": "NEET", "NEET-UG": "NEET", "NEET (UG)": "NEET"}`.
- NEET chapters with **no** Wit Cards after id mapping: **0**; with 1–9: **0**.

## Chapters

| Chapter | Exam | WC ok / broken / quar. | RF verified / pending / broken / quar. | Flag |
|---|---|---|---|---|
| Chemical Bonding and Molecular Structure (`jee-chem-11-chemical-bonding-and-molecular-structure`) | JEE | 202 / 0 / 0 | 226 / 66 / 0 / 0 |  |
| Classification of Elements and Periodicity in Properties (`jee-chem-11-classification-of-elements-and-periodicity-in-properties`) | JEE | 201 / 0 / 0 | 213 / 74 / 0 / 0 |  |
| Equilibrium (`jee-chem-11-equilibrium`) | JEE | 119 / 0 / 0 | 292 / 288 / 0 / 0 |  |
| Hydrocarbons (`jee-chem-11-hydrocarbons`) | JEE | 241 / 0 / 0 | 214 / 74 / 0 / 0 |  |
| Organic Chemistry – Some Basic Principles and Techniques (`jee-chem-11-organic-chemistry-some-basic-principles-and-techniques`) | JEE | 263 / 0 / 0 | 343 / 186 / 0 / 0 |  |
| Redox Reactions (`jee-chem-11-redox-reactions`) | JEE | 209 / 0 / 0 | 186 / 80 / 0 / 0 |  |
| Some Basic Concepts of Chemistry (`jee-chem-11-some-basic-concepts-of-chemistry`) | JEE | 77 / 0 / 0 | 168 / 110 / 0 / 0 |  |
| Structure of Atom (`jee-chem-11-structure-of-atom`) | JEE | 80 / 0 / 0 | 210 / 87 / 0 / 0 |  |
| Thermodynamics (`jee-chem-11-thermodynamics`) | JEE | 199 / 0 / 0 | 176 / 97 / 0 / 0 |  |
| Alcohols, Phenols and Ethers (`jee-chem-12-alcohols-phenols-and-ethers`) | JEE | 172 / 0 / 0 | 191 / 52 / 0 / 0 |  |
| Aldehydes, Ketones and Carboxylic Acids (`jee-chem-12-aldehydes-ketones-and-carboxylic-acids`) | JEE | 166 / 0 / 0 | 203 / 58 / 0 / 0 |  |
| Amines (`jee-chem-12-amines`) | JEE | 138 / 0 / 0 | 169 / 84 / 0 / 0 |  |
| Biomolecules (`jee-chem-12-biomolecules`) | JEE | 183 / 0 / 0 | 230 / 96 / 0 / 0 |  |
| Chemical Kinetics (`jee-chem-12-chemical-kinetics`) | JEE | 138 / 0 / 0 | 143 / 144 / 0 / 0 |  |
| Coordination Compounds (`jee-chem-12-coordination-compounds`) | JEE | 157 / 0 / 0 | 139 / 137 / 0 / 0 |  |
| Electrochemistry (`jee-chem-12-electrochemistry`) | JEE | 176 / 0 / 0 | 175 / 105 / 0 / 0 |  |
| Haloalkanes and Haloarenes (`jee-chem-12-haloalkanes-and-haloarenes`) | JEE | 192 / 0 / 0 | 188 / 98 / 0 / 0 |  |
| p-Block Elements (`jee-chem-12-p-block-elements`) | JEE | 205 / 0 / 0 | 218 / 61 / 0 / 0 |  |
| Principles Related to Practical Chemistry (`jee-chem-12-principles-related-to-practical-chemistry`) | JEE | 287 / 0 / 0 | 242 / 95 / 0 / 0 |  |
| Solutions (`jee-chem-12-solutions`) | JEE | 194 / 0 / 0 | 169 / 85 / 0 / 0 |  |
| The d- and f-Block Elements (`jee-chem-12-the-d-and-f-block-elements`) | JEE | 308 / 0 / 0 | 165 / 81 / 0 / 0 |  |
| Binomial Theorem (`jee-math-11-binomial-theorem`) | JEE | 84 / 0 / 0 | 138 / 118 / 0 / 0 |  |
| Complex Numbers and Quadratic Equations (`jee-math-11-complex-numbers-and-quadratic-equations`) | JEE | 80 / 0 / 0 | 285 / 194 / 0 / 0 |  |
| Conic Sections (`jee-math-11-conic-sections`) | JEE | 132 / 0 / 0 | 618 / 663 / 0 / 0 |  |
| Introduction to Three Dimensional Geometry (`jee-math-11-introduction-to-three-dimensional-geometry`) | JEE | 72 / 0 / 0 | 19 / 46 / 0 / 0 | P114 |
| Limits and Derivatives (`jee-math-11-limits-and-derivatives`) | JEE | 165 / 0 / 0 | 149 / 118 / 0 / 0 |  |
| Permutations and Combinations (`jee-math-11-permutations-and-combinations`) | JEE | 96 / 0 / 0 | 157 / 102 / 0 / 1 |  |
| Probability (`jee-math-11-probability`) | JEE | 114 / 0 / 0 | 44 / 16 / 0 / 0 |  |
| Relations and Functions (`jee-math-11-relations-and-functions`) | JEE | 98 / 0 / 0 | 185 / 103 / 0 / 0 |  |
| Sequences and Series (`jee-math-11-sequences-and-series`) | JEE | 107 / 0 / 0 | 128 / 191 / 0 / 1 |  |
| Sets (`jee-math-11-sets`) | JEE | 149 / 0 / 0 | 48 / 29 / 0 / 0 |  |
| Statistics (`jee-math-11-statistics`) | JEE | 148 / 0 / 0 | 136 / 125 / 0 / 0 |  |
| Straight Lines (`jee-math-11-straight-lines`) | JEE | 98 / 0 / 0 | 154 / 174 / 0 / 0 |  |
| Trigonometric Functions (`jee-math-11-trigonometric-functions`) | JEE | 163 / 0 / 0 | 144 / 127 / 0 / 0 |  |
| Application of Derivatives (`jee-math-12-application-of-derivatives`) | JEE | 164 / 0 / 0 | 143 / 87 / 0 / 0 |  |
| Application of Integrals (`jee-math-12-application-of-integrals`) | JEE | 87 / 0 / 0 | 47 / 191 / 0 / 0 |  |
| Continuity and Differentiability (`jee-math-12-continuity-and-differentiability`) | JEE | 175 / 0 / 0 | 131 / 144 / 0 / 0 |  |
| Determinants (`jee-math-12-determinants`) | JEE | 113 / 0 / 0 | 113 / 50 / 0 / 0 |  |
| Differential Equations (`jee-math-12-differential-equations`) | JEE | 117 / 0 / 0 | 141 / 83 / 0 / 0 |  |
| Integrals (`jee-math-12-integrals`) | JEE | 166 / 0 / 0 | 228 / 289 / 0 / 0 |  |
| Inverse Trigonometric Functions (`jee-math-12-inverse-trigonometric-functions`) | JEE | 91 / 0 / 0 | 151 / 148 / 0 / 0 |  |
| Matrices (`jee-math-12-matrices`) | JEE | 119 / 0 / 0 | 77 / 34 / 0 / 0 |  |
| Probability (`jee-math-12-probability`) | JEE | 163 / 0 / 0 | 91 / 64 / 0 / 0 |  |
| Relations and Functions (`jee-math-12-relations-and-functions`) | JEE | 125 / 0 / 0 | 48 / 36 / 0 / 0 |  |
| Three Dimensional Geometry (`jee-math-12-three-dimensional-geometry`) | JEE | 80 / 0 / 0 | 149 / 156 / 0 / 0 |  |
| Vector Algebra (`jee-math-12-vector-algebra`) | JEE | 126 / 0 / 0 | 134 / 142 / 0 / 0 |  |
| Gravitation (`jee-phy-11-gravitation`) | JEE | 134 / 0 / 0 | 170 / 116 / 0 / 0 |  |
| Kinetic Theory (`jee-phy-11-kinetic-theory`) | JEE | 139 / 0 / 0 | 162 / 110 / 0 / 0 |  |
| Laws of Motion (`jee-phy-11-laws-of-motion`) | JEE | 104 / 0 / 0 | 274 / 227 / 0 / 0 |  |
| Mechanical Properties of Fluids (`jee-phy-11-mechanical-properties-of-fluids`) | JEE | 178 / 0 / 0 | 180 / 68 / 0 / 0 |  |
| Mechanical Properties of Solids (`jee-phy-11-mechanical-properties-of-solids`) | JEE | 59 / 0 / 0 | 178 / 103 / 0 / 0 |  |
| Motion in a Plane (`jee-phy-11-motion-in-a-plane`) | JEE | 154 / 0 / 0 | 146 / 72 / 0 / 0 |  |
| Motion in a Straight Line (`jee-phy-11-motion-in-a-straight-line`) | JEE | 62 / 0 / 0 | 87 / 46 / 0 / 0 |  |
| Oscillations (`jee-phy-11-oscillations`) | JEE | 56 / 0 / 0 | 162 / 116 / 0 / 0 |  |
| System of Particles and Rotational Motion (`jee-phy-11-system-of-particles-and-rotational-motion`) | JEE | 139 / 0 / 0 | 265 / 224 / 0 / 0 |  |
| Thermal Properties of Matter (`jee-phy-11-thermal-properties-of-matter`) | JEE | 194 / 0 / 0 | 182 / 93 / 0 / 0 |  |
| Thermodynamics (`jee-phy-11-thermodynamics`) | JEE | 97 / 0 / 0 | 172 / 157 / 0 / 0 |  |
| Units and Measurement (`jee-phy-11-units-and-measurement`) | JEE | 55 / 0 / 0 | 167 / 151 / 0 / 0 |  |
| Waves (`jee-phy-11-waves`) | JEE | 160 / 0 / 0 | 178 / 126 / 0 / 0 |  |
| Work, Energy and Power (`jee-phy-11-work-energy-and-power`) | JEE | 72 / 0 / 0 | 260 / 126 / 0 / 0 |  |
| Alternating Current (`jee-phy-12-alternating-current`) | JEE | 78 / 0 / 0 | 179 / 147 / 0 / 0 |  |
| Atoms (`jee-phy-12-atoms`) | JEE | 75 / 0 / 0 | 171 / 125 / 0 / 0 |  |
| Current Electricity (`jee-phy-12-current-electricity`) | JEE | 80 / 0 / 0 | 177 / 126 / 0 / 0 |  |
| Dual Nature of Radiation and Matter (`jee-phy-12-dual-nature-of-radiation-and-matter`) | JEE | 57 / 0 / 0 | 161 / 243 / 0 / 0 |  |
| Electric Charges and Fields (`jee-phy-12-electric-charges-and-fields`) | JEE | 207 / 0 / 0 | 88 / 50 / 0 / 0 |  |
| Electromagnetic Induction (`jee-phy-12-electromagnetic-induction`) | JEE | 64 / 0 / 0 | 199 / 123 / 0 / 0 |  |
| Electromagnetic Waves (`jee-phy-12-electromagnetic-waves`) | JEE | 71 / 0 / 0 | 165 / 152 / 0 / 0 |  |
| Electrostatic Potential and Capacitance (`jee-phy-12-electrostatic-potential-and-capacitance`) | JEE | 137 / 0 / 0 | 266 / 168 / 0 / 0 |  |
| Experimental Skills (`jee-phy-12-experimental-skills`) | JEE | 263 / 0 / 0 | 90 / 32 / 0 / 0 |  |
| Magnetism and Matter (`jee-phy-12-magnetism-and-matter`) | JEE | 62 / 0 / 0 | 177 / 133 / 0 / 0 |  |
| Moving Charges and Magnetism (`jee-phy-12-moving-charges-and-magnetism`) | JEE | 145 / 0 / 0 | 165 / 154 / 0 / 0 |  |
| Nuclei (`jee-phy-12-nuclei`) | JEE | 64 / 0 / 0 | 177 / 126 / 0 / 0 |  |
| Ray Optics and Optical Instruments (`jee-phy-12-ray-optics-and-optical-instruments`) | JEE | 128 / 0 / 0 | 183 / 103 / 0 / 0 |  |
| Semiconductor Electronics: Materials, Devices and Simple Circuits (`jee-phy-12-semiconductor-electronics-materials-devices-and-simple-circuits`) | JEE | 103 / 0 / 0 | 193 / 97 / 0 / 0 |  |
| Wave Optics (`jee-phy-12-wave-optics`) | JEE | 112 / 0 / 0 | 175 / 132 / 0 / 0 |  |
| Anatomy of Flowering Plants (`neet-bio-11-anatomy-of-flowering-plants`) | NEET | 108 / 0 / 0 | 89 / 22 / 0 / 0 |  |
| Animal Kingdom (`neet-bio-11-animal-kingdom`) | NEET | 133 / 0 / 0 | 89 / 311 / 0 / 0 |  |
| Biological Classification (`neet-bio-11-biological-classification`) | NEET | 122 / 0 / 0 | 88 / 96 / 0 / 0 |  |
| Biomolecules (`neet-bio-11-biomolecules`) | NEET | 135 / 0 / 0 | 89 / 23 / 0 / 0 |  |
| Body Fluids and Circulation (`neet-bio-11-body-fluids-and-circulation`) | NEET | 105 / 0 / 0 | 90 / 182 / 0 / 0 |  |
| Breathing and Exchange of Gases (`neet-bio-11-breathing-and-exchange-of-gases`) | NEET | 89 / 0 / 0 | 89 / 114 / 0 / 0 |  |
| Cell Cycle and Cell Division (`neet-bio-11-cell-cycle-and-cell-division`) | NEET | 85 / 0 / 0 | 87 / 135 / 0 / 0 |  |
| Cell: The Unit of Life (`neet-bio-11-cell-the-unit-of-life`) | NEET | 122 / 0 / 0 | 89 / 198 / 0 / 0 |  |
| Chemical Coordination and Integration (`neet-bio-11-chemical-coordination-and-integration`) | NEET | 92 / 0 / 0 | 90 / 55 / 0 / 0 |  |
| Excretory Products and their Elimination (`neet-bio-11-excretory-products-and-their-elimination`) | NEET | 78 / 0 / 0 | 90 / 95 / 0 / 0 |  |
| Locomotion and Movement (`neet-bio-11-locomotion-and-movement`) | NEET | 110 / 0 / 0 | 90 / 43 / 0 / 0 |  |
| Morphology of Flowering Plants (`neet-bio-11-morphology-of-flowering-plants`) | NEET | 197 / 0 / 0 | 89 / 180 / 0 / 0 |  |
| Neural Control and Coordination (`neet-bio-11-neural-control-and-coordination`) | NEET | 88 / 0 / 0 | 90 / 18 / 0 / 0 |  |
| Photosynthesis in Higher Plants (`neet-bio-11-photosynthesis-in-higher-plants`) | NEET | 119 / 0 / 0 | 86 / 117 / 0 / 0 |  |
| Plant Growth and Development (`neet-bio-11-plant-growth-and-development`) | NEET | 95 / 0 / 0 | 90 / 10 / 0 / 0 |  |
| Plant Kingdom (`neet-bio-11-plant-kingdom`) | NEET | 103 / 0 / 0 | 89 / 217 / 0 / 0 |  |
| Respiration in Plants (`neet-bio-11-respiration-in-plants`) | NEET | 96 / 0 / 0 | 89 / 109 / 0 / 0 |  |
| Structural Organisation in Animals (`neet-bio-11-structural-organisation-in-animals`) | NEET | 150 / 0 / 0 | 88 / 11 / 0 / 0 |  |
| The Living World (`neet-bio-11-the-living-world`) | NEET | 91 / 0 / 0 | 90 / 33 / 0 / 0 |  |
| Biodiversity and Conservation (`neet-bio-12-biodiversity-and-conservation`) | NEET | 110 / 0 / 0 | 90 / 11 / 0 / 0 |  |
| Biotechnology and its Applications (`neet-bio-12-biotechnology-and-its-applications`) | NEET | 82 / 0 / 0 | 89 / 17 / 0 / 0 |  |
| Biotechnology: Principles and Processes (`neet-bio-12-biotechnology-principles-and-processes`) | NEET | 91 / 0 / 0 | 89 / 48 / 0 / 1 |  |
| Ecosystem (`neet-bio-12-ecosystem`) | NEET | 84 / 0 / 0 | 89 / 89 / 0 / 0 |  |
| Evolution (`neet-bio-12-evolution`) | NEET | 107 / 0 / 0 | 89 / 31 / 0 / 0 |  |
| Human Health and Disease (`neet-bio-12-human-health-and-disease`) | NEET | 146 / 0 / 0 | 90 / 43 / 0 / 0 |  |
| Human Reproduction (`neet-bio-12-human-reproduction`) | NEET | 133 / 0 / 0 | 88 / 180 / 0 / 0 |  |
| Microbes in Human Welfare (`neet-bio-12-microbes-in-human-welfare`) | NEET | 81 / 0 / 0 | 89 / 43 / 0 / 0 |  |
| Molecular Basis of Inheritance (`neet-bio-12-molecular-basis-of-inheritance`) | NEET | 191 / 0 / 0 | 89 / 200 / 0 / 0 |  |
| Organisms and Populations (`neet-bio-12-organisms-and-populations`) | NEET | 115 / 0 / 0 | 89 / 47 / 0 / 0 |  |
| Principles of Inheritance and Variation (`neet-bio-12-principles-of-inheritance-and-variation`) | NEET | 122 / 0 / 0 | 90 / 102 / 0 / 0 |  |
| Reproductive Health (`neet-bio-12-reproductive-health`) | NEET | 101 / 0 / 0 | 90 / 17 / 0 / 0 |  |
| Sexual Reproduction in Flowering Plants (`neet-bio-12-sexual-reproduction-in-flowering-plants`) | NEET | 195 / 0 / 0 | 88 / 161 / 0 / 0 |  |
| Chemical Bonding and Molecular Structure (`neet-chem-11-chemical-bonding-and-molecular-structure`) | NEET | 202 / 0 / 0 | 231 / 212 / 0 / 0 |  |
| Classification of Elements and Periodicity in Properties (`neet-chem-11-classification-of-elements-and-periodicity-in-properties`) | NEET | 201 / 0 / 0 | 225 / 74 / 0 / 0 |  |
| Equilibrium (`neet-chem-11-equilibrium`) | NEET | 119 / 0 / 0 | 304 / 297 / 0 / 0 |  |
| Hydrocarbons (`neet-chem-11-hydrocarbons`) | NEET | 241 / 0 / 0 | 218 / 74 / 0 / 0 |  |
| Organic Chemistry – Some Basic Principles and Techniques (`neet-chem-11-organic-chemistry-some-basic-principles-and-techniques`) | NEET | 263 / 0 / 0 | 351 / 189 / 0 / 0 |  |
| Redox Reactions (`neet-chem-11-redox-reactions`) | NEET | 209 / 0 / 0 | 188 / 81 / 0 / 0 |  |
| Some Basic Concepts of Chemistry (`neet-chem-11-some-basic-concepts-of-chemistry`) | NEET | 77 / 0 / 0 | 199 / 110 / 0 / 0 |  |
| Structure of Atom (`neet-chem-11-structure-of-atom`) | NEET | 80 / 0 / 0 | 215 / 87 / 0 / 0 |  |
| Thermodynamics (`neet-chem-11-thermodynamics`) | NEET | 199 / 0 / 0 | 185 / 97 / 0 / 0 |  |
| Alcohols, Phenols and Ethers (`neet-chem-12-alcohols-phenols-and-ethers`) | NEET | 172 / 0 / 0 | 194 / 52 / 0 / 0 |  |
| Aldehydes, Ketones and Carboxylic Acids (`neet-chem-12-aldehydes-ketones-and-carboxylic-acids`) | NEET | 166 / 0 / 0 | 210 / 58 / 0 / 0 |  |
| Amines (`neet-chem-12-amines`) | NEET | 138 / 0 / 0 | 174 / 87 / 0 / 0 |  |
| Biomolecules (`neet-chem-12-biomolecules`) | NEET | 183 / 0 / 0 | 230 / 96 / 0 / 0 |  |
| Chemical Kinetics (`neet-chem-12-chemical-kinetics`) | NEET | 138 / 0 / 0 | 145 / 152 / 0 / 0 |  |
| Coordination Compounds (`neet-chem-12-coordination-compounds`) | NEET | 157 / 0 / 0 | 141 / 149 / 0 / 0 |  |
| Electrochemistry (`neet-chem-12-electrochemistry`) | NEET | 176 / 0 / 0 | 183 / 107 / 0 / 0 |  |
| Haloalkanes and Haloarenes (`neet-chem-12-haloalkanes-and-haloarenes`) | NEET | 192 / 0 / 0 | 197 / 98 / 0 / 0 |  |
| p-Block Elements (`neet-chem-12-p-block-elements`) | NEET | 205 / 0 / 0 | 232 / 61 / 0 / 0 |  |
| Principles Related to Practical Chemistry (`neet-chem-12-principles-related-to-practical-chemistry`) | NEET | 287 / 0 / 0 | 249 / 95 / 0 / 0 |  |
| Solutions (`neet-chem-12-solutions`) | NEET | 194 / 0 / 0 | 182 / 85 / 0 / 0 |  |
| The d- and f-Block Elements (`neet-chem-12-the-d-and-f-block-elements`) | NEET | 308 / 0 / 0 | 178 / 85 / 0 / 0 |  |
| Gravitation (`neet-phy-11-gravitation`) | NEET | 134 / 0 / 0 | 179 / 116 / 0 / 0 |  |
| Kinetic Theory (`neet-phy-11-kinetic-theory`) | NEET | 139 / 0 / 0 | 173 / 110 / 0 / 0 |  |
| Laws of Motion (`neet-phy-11-laws-of-motion`) | NEET | 104 / 0 / 0 | 278 / 227 / 0 / 0 |  |
| Mechanical Properties of Fluids (`neet-phy-11-mechanical-properties-of-fluids`) | NEET | 178 / 0 / 0 | 182 / 68 / 0 / 0 |  |
| Mechanical Properties of Solids (`neet-phy-11-mechanical-properties-of-solids`) | NEET | 59 / 0 / 0 | 185 / 103 / 0 / 0 |  |
| Motion in a Plane (`neet-phy-11-motion-in-a-plane`) | NEET | 154 / 0 / 0 | 149 / 76 / 0 / 0 |  |
| Motion in a Straight Line (`neet-phy-11-motion-in-a-straight-line`) | NEET | 62 / 0 / 0 | 97 / 85 / 0 / 0 |  |
| Oscillations (`neet-phy-11-oscillations`) | NEET | 56 / 0 / 0 | 175 / 116 / 0 / 0 |  |
| System of Particles and Rotational Motion (`neet-phy-11-system-of-particles-and-rotational-motion`) | NEET | 139 / 0 / 0 | 270 / 224 / 0 / 0 |  |
| Thermal Properties of Matter (`neet-phy-11-thermal-properties-of-matter`) | NEET | 194 / 0 / 0 | 185 / 93 / 0 / 0 |  |
| Thermodynamics (`neet-phy-11-thermodynamics`) | NEET | 97 / 0 / 0 | 182 / 157 / 0 / 0 |  |
| Units and Measurement (`neet-phy-11-units-and-measurement`) | NEET | 55 / 0 / 0 | 171 / 161 / 0 / 0 |  |
| Waves (`neet-phy-11-waves`) | NEET | 160 / 0 / 0 | 183 / 126 / 0 / 0 |  |
| Work, Energy and Power (`neet-phy-11-work-energy-and-power`) | NEET | 72 / 0 / 0 | 289 / 126 / 0 / 0 |  |
| Alternating Current (`neet-phy-12-alternating-current`) | NEET | 78 / 0 / 0 | 181 / 147 / 0 / 0 |  |
| Atoms (`neet-phy-12-atoms`) | NEET | 75 / 0 / 0 | 188 / 125 / 0 / 0 |  |
| Current Electricity (`neet-phy-12-current-electricity`) | NEET | 80 / 0 / 0 | 187 / 126 / 0 / 0 |  |
| Dual Nature of Radiation and Matter (`neet-phy-12-dual-nature-of-radiation-and-matter`) | NEET | 57 / 0 / 0 | 169 / 243 / 0 / 0 |  |
| Electric Charges and Fields (`neet-phy-12-electric-charges-and-fields`) | NEET | 207 / 0 / 0 | 88 / 50 / 0 / 0 |  |
| Electromagnetic Induction (`neet-phy-12-electromagnetic-induction`) | NEET | 64 / 0 / 0 | 203 / 123 / 0 / 0 |  |
| Electromagnetic Waves (`neet-phy-12-electromagnetic-waves`) | NEET | 71 / 0 / 0 | 168 / 152 / 0 / 0 |  |
| Electrostatic Potential and Capacitance (`neet-phy-12-electrostatic-potential-and-capacitance`) | NEET | 137 / 0 / 0 | 282 / 168 / 0 / 0 |  |
| Experimental Skills (`neet-phy-12-experimental-skills`) | NEET | 263 / 0 / 0 | 90 / 32 / 0 / 0 |  |
| Magnetism and Matter (`neet-phy-12-magnetism-and-matter`) | NEET | 62 / 0 / 0 | 179 / 135 / 0 / 0 |  |
| Moving Charges and Magnetism (`neet-phy-12-moving-charges-and-magnetism`) | NEET | 145 / 0 / 0 | 165 / 158 / 0 / 0 |  |
| Nuclei (`neet-phy-12-nuclei`) | NEET | 64 / 0 / 0 | 187 / 126 / 0 / 0 |  |
| Ray Optics and Optical Instruments (`neet-phy-12-ray-optics-and-optical-instruments`) | NEET | 128 / 0 / 0 | 189 / 105 / 0 / 0 |  |
| Semiconductor Electronics: Materials, Devices and Simple Circuits (`neet-phy-12-semiconductor-electronics-materials-devices-and-simple-circuits`) | NEET | 103 / 0 / 0 | 197 / 97 / 0 / 0 |  |
| Wave Optics (`neet-phy-12-wave-optics`) | NEET | 112 / 0 / 0 | 183 / 132 / 0 / 0 |  |

## NEET Wit Cards: truly missing chapters


## NEET Wit Cards: thin chapters (< 10)

