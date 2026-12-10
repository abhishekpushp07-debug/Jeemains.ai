# High Chance syllabus units — NEET UG (Phase 29)

- Version: `neet-ug-hc-units v1 (NMC 22 Dec 2025)` (code: `backend/tejas/hc_syllabus.py` NEET_UNITS_MAP; MACHINE default JEE_UNITS stays for JeeLive).
- Source: NMC NEET UG syllabus, public notice of 22 Dec 2025 (NEET UG 2026) — the same NMC notice as `memory/neetlive/SYLLABUS_SOURCE.md` (nmc.org.in › What's new › download/431; NTA hosts the same PDF). Physics and Chemistry: 20 units each, as printed.
- Biology: the 10 NMC Biology units are split into Botany and Zoology by the Phase 27 chapter map (`tejas/exam_packs/neet-ug.json`). A unit keeps its NMC number; a subject with no chapter of a unit leaves that unit out (Botany has no unit 5 Human Physiology or 9 Biotechnology; Zoology has no unit 4 Plant Physiology or 10 Ecology), so no unit is empty.
- Coverage: every one of the 82 chapters is in exactly one unit (asserted in `backend/tests/hc_units_iso29.py`). Biomolecules: Chemistry unit 19 and Zoology unit 3 (subject + name).
- Labels: PHY- / CHE- / BOT- / ZOO- are recognised; MAT-, unknown prefixes and a label of another subject hold every row of the book with a reason. Unknown chapter names in a list are held with a reason and the closest names.
- Bulletin note: the NEET UG 2026 Information Bulletin says the syllabus is the NMC one, unchanged from 2025.
- Yearly check: `CHECK THE YEAR'S BULLETIN` — before each exam year compare these units with the new NMC notice / bulletin; a change is a new version here and in code, never an in-place edit.

## Copy of the units (NMC number · unit · pack chapters)

### Physics (20 units, 29 chapters)
- 1 · Physics and Measurement · Units and Measurements
- 2 · Kinematics · Motion in a Straight Line; Motion in a Plane
- 3 · Laws of Motion · Laws of Motion
- 4 · Work, Energy and Power · Work, Energy and Power
- 5 · Rotational Motion · System of Particles and Rotational Motion
- 6 · Gravitation · Gravitation
- 7 · Properties of Solids and Liquids · Mechanical Properties of Solids; Mechanical Properties of Fluids; Thermal Properties of Matter
- 8 · Thermodynamics · Thermodynamics
- 9 · Kinetic Theory of Gases · Kinetic Theory
- 10 · Oscillations and Waves · Oscillations; Waves
- 11 · Electrostatics · Electric Charges and Fields; Electrostatic Potential and Capacitance
- 12 · Current Electricity · Current Electricity
- 13 · Magnetic Effects of Current and Magnetism · Moving Charges and Magnetism; Magnetism and Matter
- 14 · Electromagnetic Induction and Alternating Currents · Electromagnetic Induction; Alternating Current
- 15 · Electromagnetic Waves · Electromagnetic Waves
- 16 · Optics · Ray Optics and Optical Instruments; Wave Optics
- 17 · Dual Nature of Matter and Radiation · Dual Nature of Radiation and Matter
- 18 · Atoms and Nuclei · Atoms; Nuclei
- 19 · Electronic Devices · Semiconductor Electronics
- 20 · Experimental Skills · Experimental Skills

### Chemistry (20 units, 21 chapters)
- 1 · Some Basic Concepts in Chemistry · Some Basic Concepts of Chemistry
- 2 · Atomic Structure · Structure of Atom
- 3 · Chemical Bonding and Molecular Structure · Chemical Bonding and Molecular Structure
- 4 · Chemical Thermodynamics · Chemical Thermodynamics
- 5 · Solutions · Solutions
- 6 · Equilibrium · Equilibrium
- 7 · Redox Reactions and Electrochemistry · Redox Reactions; Electrochemistry
- 8 · Chemical Kinetics · Chemical Kinetics
- 9 · Classification of Elements and Periodicity in Properties · Classification of Elements and Periodicity in Properties
- 10 · p-Block Elements · p-Block Elements
- 11 · d- and f-Block Elements · d- and f-Block Elements
- 12 · Coordination Compounds · Coordination Compounds
- 13 · Purification and Characterisation of Organic Compounds · Purification and Characterisation of Organic Compounds
- 14 · Some Basic Principles of Organic Chemistry · Some Basic Principles of Organic Chemistry
- 15 · Hydrocarbons · Hydrocarbons
- 16 · Organic Compounds Containing Halogens · Organic Compounds Containing Halogens
- 17 · Organic Compounds Containing Oxygen · Organic Compounds Containing Oxygen
- 18 · Organic Compounds Containing Nitrogen · Organic Compounds Containing Nitrogen
- 19 · Biomolecules · Biomolecules
- 20 · Principles Related to Practical Chemistry · Principles Related to Practical Chemistry

### Botany (8 units, 17 chapters)
- 1 · Diversity in Living World · The Living World; Biological Classification; Plant Kingdom
- 2 · Structural Organisation in Plants · Morphology of Flowering Plants; Anatomy of Flowering Plants
- 3 · Cell Structure and Function · Cell: The Unit of Life; Cell Cycle and Cell Division
- 4 · Plant Physiology · Photosynthesis in Higher Plants; Respiration in Plants; Plant Growth and Development
- 6 · Reproduction · Sexual Reproduction in Flowering Plants
- 7 · Genetics and Evolution · Principles of Inheritance and Variation; Molecular Basis of Inheritance
- 8 · Biology and Human Welfare · Microbes in Human Welfare
- 10 · Ecology and Environment · Organisms and Populations; Ecosystem; Biodiversity and Conservation

### Zoology (8 units, 15 chapters)
- 1 · Diversity in Living World · Animal Kingdom
- 2 · Structural Organisation in Animals · Structural Organisation in Animals
- 3 · Cell Structure and Function · Biomolecules
- 5 · Human Physiology · Breathing and Exchange of Gases; Body Fluids and Circulation; Excretory Products and their Elimination; Locomotion and Movement; Neural Control and Coordination; Chemical Coordination and Integration
- 6 · Reproduction · Human Reproduction; Reproductive Health
- 7 · Genetics and Evolution · Evolution
- 8 · Biology and Human Welfare · Human Health and Disease
- 9 · Biotechnology and Its Applications · Biotechnology: Principles and Processes; Biotechnology and its Applications
