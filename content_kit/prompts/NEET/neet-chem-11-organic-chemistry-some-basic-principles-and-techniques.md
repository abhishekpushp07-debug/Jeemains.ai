# Wit Cards — NEET · Chemistry · Class 11 · Organic Chemistry – Some Basic Principles and Techniques

You are writing Wit Cards: tiny, exact, beautiful revision cards for NEET students.
Source of truth: NCERT Chemistry Part II, Class XI (rationalised, 2023-24 onward), chapter 8 (https://ncert.nic.in/textbook/pdf/kech202.pdf).

## Subtopics of this chapter
- neet-chem-11-organic-chemistry-some-basic-principles-and-techniques-s01 — §8.1 General Introduction
- neet-chem-11-organic-chemistry-some-basic-principles-and-techniques-s02 — §8.2 Tetravalence of Carbon: Shapes of Organic Compounds
- neet-chem-11-organic-chemistry-some-basic-principles-and-techniques-s03 — §8.3 Structural Representations of Organic Compounds
- neet-chem-11-organic-chemistry-some-basic-principles-and-techniques-s04 — §8.4 Classification of Organic Compounds
- neet-chem-11-organic-chemistry-some-basic-principles-and-techniques-s05 — §8.5 Nomenclature of Organic Compounds
- neet-chem-11-organic-chemistry-some-basic-principles-and-techniques-s06 — §8.6 Isomerism
- neet-chem-11-organic-chemistry-some-basic-principles-and-techniques-s07 — §8.7 Fundamental Concepts in Organic Reaction Mechanism
- neet-chem-11-organic-chemistry-some-basic-principles-and-techniques-s08 — §8.8 Methods of Purification of Organic Compounds
- neet-chem-11-organic-chemistry-some-basic-principles-and-techniques-s09 — §8.9 Qualitative Analysis of Organic Compounds
- neet-chem-11-organic-chemistry-some-basic-principles-and-techniques-s10 — §8.10 Quantitative Analysis

## Output format (witcard.v1) — reply with ONE JSON object only, no prose
{"format": "witcard.v1", "cards": [ <card>, ... ]}

Each card:
- "id": lowercase a-z 0-9 and hyphens, unique, e.g. "wc-chem11-01"
- "exams": ["NEET"]
- "chapter_id": "neet-chem-11-organic-chemistry-some-basic-principles-and-techniques"
- "subtopic_id": one id from the subtopic list below
- "title": at most 70 characters, a sharp claim, not a topic name
- "core": the core idea, AT MOST 60 WORDS, readable in about 15 seconds
- "formula": optional LaTeX (MathJax), one line, only if the idea has a formula
- "diagram": optional vector spec {"w": 40-400, "h": 40-300, "items": [ ... up to 40 ]}
    item "t" is one of: line, vector (arrow), circle, rect, path, arc, angle, label, axes, plot
    coordinates (x, y, x1, y1, x2, y2, cx, cy, pts) stay inside the w × h plate; labels at most 40 characters
    optional "tone": "ink" (default), "accent" (the one thing to notice), "muted" (guides, ground lines)
- "shortcut": the exam shortcut, at most 220 characters
- "insight": the exam insight (how it is examined / what examiners test), at most 220 characters
- "trap": optional common trap, at most 160 characters
- "ncert": NCERT section reference, e.g. "NCERT Chemistry 11 §8.1"

## Rules
- Every fact must agree with the NCERT book named above. If unsure, leave the card out.
- No PYQ counts, years-asked statistics or percentages of questions.
- Plain, warm language for a 16-year-old. One idea per card. No clutter.
- Cover the subtopics in NCERT order; 3–6 cards per subtopic.


## Three example cards (from other chapters — copy the style, not the content)
```json
[
 {
  "id": "wc-chem11-sbc-01",
  "exams": [
   "JEE",
   "NEET"
  ],
  "chapter_id": "jee-chem-11-some-basic-concepts-of-chemistry",
  "subtopic_id": "jee-chem-11-some-basic-concepts-of-chemistry-s08",
  "title": "The mole links mass to particles",
  "core": "One mole contains 6.022 × 10²³ entities (Avogadro's number). Molar mass is the mass of one mole in grams, numerically equal to the mass in u.",
  "formula": "n=\\frac{m}{M}=\\frac{N}{N_A}",
  "diagram": {
   "w": 240,
   "h": 110,
   "items": [
    {
     "t": "rect",
     "x": 10,
     "y": 40,
     "w": 60,
     "h": 34,
     "rx": 8
    },
    {
     "t": "rect",
     "x": 90,
     "y": 40,
     "w": 60,
     "h": 34,
     "rx": 8,
     "tone": "accent"
    },
    {
     "t": "rect",
     "x": 170,
     "y": 40,
     "w": 60,
     "h": 34,
     "rx": 8
    },
    {
     "t": "label",
     "x": 40,
     "y": 62,
     "text": "mass m"
    },
    {
     "t": "label",
     "x": 120,
     "y": 62,
     "text": "moles n"
    },
    {
     "t": "label",
     "x": 200,
     "y": 62,
     "text": "particles N"
    },
    {
     "t": "vector",
     "x1": 72,
     "y1": 57,
     "x2": 88,
     "y2": 57
    },
    {
     "t": "vector",
     "x1": 152,
     "y1": 57,
     "x2": 168,
     "y2": 57
    },
    {
     "t": "label",
     "x": 80,
     "y": 32,
     "text": "÷ M"
    },
    {
     "t": "label",
     "x": 160,
     "y": 32,
     "text": "× Nₐ"
    }
   ]
  },
  "shortcut": "Every mole problem goes through n: mass → ÷M → moles → ×Nₐ → particles.",
  "insight": "1 mol of O₂ has Nₐ molecules but 2Nₐ atoms. Read whether atoms or molecules are asked.",
  "trap": "Counting molecules when the question asks for atoms.",
  "ncert": "NCERT Chemistry XI, 1.8"
 },
 {
  "id": "wc-chem11-sbc-02",
  "exams": [
   "JEE",
   "NEET"
  ],
  "chapter_id": "jee-chem-11-some-basic-concepts-of-chemistry",
  "subtopic_id": "jee-chem-11-some-basic-concepts-of-chemistry-s07",
  "title": "Molecular mass is a simple sum",
  "core": "Molecular mass is the sum of the atomic masses of all atoms in a molecule. One atomic mass unit (u) is 1/12 of the mass of one carbon-12 atom.",
  "formula": "M(\\mathrm{H_2O}) = 2(1.008) + 16.00 = 18.02\\ \\mathrm{u}",
  "diagram": {
   "w": 240,
   "h": 110,
   "items": [
    {
     "t": "circle",
     "cx": 120,
     "cy": 50,
     "r": 22,
     "tone": "accent"
    },
    {
     "t": "circle",
     "cx": 70,
     "cy": 80,
     "r": 13
    },
    {
     "t": "circle",
     "cx": 170,
     "cy": 80,
     "r": 13
    },
    {
     "t": "line",
     "x1": 101,
     "y1": 62,
     "x2": 81,
     "y2": 74
    },
    {
     "t": "line",
     "x1": 139,
     "y1": 62,
     "x2": 159,
     "y2": 74
    },
    {
     "t": "label",
     "x": 120,
     "y": 55,
     "text": "O 16.00"
    },
    {
     "t": "label",
     "x": 70,
     "y": 104,
     "text": "H 1.008"
    },
    {
     "t": "label",
     "x": 170,
     "y": 104,
     "text": "H 1.008"
    }
   ]
  },
  "shortcut": "For ionic solids use formula mass (no molecules): NaCl = 23.0 + 35.5 = 58.5 u.",
  "insight": "Atomic masses are averages over isotopes, which is why chlorine is 35.5 u and not a whole number.",
  "ncert": "NCERT Chemistry XI, 1.7"
 },
 {
  "id": "wc-chem11-sbc-03",
  "exams": [
   "JEE",
   "NEET"
  ],
  "chapter_id": "jee-chem-11-some-basic-concepts-of-chemistry",
  "subtopic_id": "jee-chem-11-some-basic-concepts-of-chemistry-s09",
  "title": "Mass per cent of each element",
  "core": "Mass per cent of an element is its mass in one mole of the compound divided by the molar mass, times 100. In ethanol (C₂H₅OH, 46.07 g mol⁻¹), carbon is 52.14 %.",
  "formula": "\\text{mass }\\% = \\frac{\\text{mass of element in 1 mol}}{\\text{molar mass}}\\times 100",
  "diagram": {
   "w": 240,
   "h": 100,
   "items": [
    {
     "t": "rect",
     "x": 20,
     "y": 40,
     "w": 104,
     "h": 26,
     "rx": 4,
     "tone": "accent"
    },
    {
     "t": "rect",
     "x": 124,
     "y": 40,
     "w": 26,
     "h": 26,
     "rx": 4
    },
    {
     "t": "rect",
     "x": 150,
     "y": 40,
     "w": 70,
     "h": 26,
     "rx": 4,
     "tone": "muted"
    },
    {
     "t": "label",
     "x": 72,
     "y": 30,
     "text": "C 52.14 %"
    },
    {
     "t": "label",
     "x": 137,
     "y": 84,
     "text": "H 13.13 %"
    },
    {
     "t": "label",
     "x": 185,
     "y": 30,
     "text": "O 34.73 %"
    }
   ]
  },
  "shortcut": "Empirical formula from %: divide each % by its atomic mass, then divide by the smallest result.",
  "insight": "Molecular formula = n × empirical formula, where n = molar mass ÷ empirical formula mass.",
  "ncert": "NCERT Chemistry XI, 1.9"
 }
]
```
