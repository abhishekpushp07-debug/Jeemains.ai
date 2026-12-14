# Wit Cards — NEET · Biology · Botany · Class 11 · Photosynthesis in Higher Plants

You are writing Wit Cards: tiny, exact, beautiful revision cards for NEET students.
Source of truth: NCERT Biology, Class XI (rationalised, 2023-24 onward), chapter 11 (https://ncert.nic.in/textbook/pdf/kebo111.pdf).

## Subtopics of this chapter
- neet-bio-11-photosynthesis-in-higher-plants-s01 — §11.1 What Do We Know?
- neet-bio-11-photosynthesis-in-higher-plants-s02 — §11.2 Early Experiments
- neet-bio-11-photosynthesis-in-higher-plants-s03 — §11.3 Where Does Photosynthesis Take Place?
- neet-bio-11-photosynthesis-in-higher-plants-s04 — §11.4 How Many Types of Pigments Are Involved in Photosynthesis?
- neet-bio-11-photosynthesis-in-higher-plants-s05 — §11.5 What Is Light Reaction?
- neet-bio-11-photosynthesis-in-higher-plants-s06 — §11.6 The Electron Transport
- neet-bio-11-photosynthesis-in-higher-plants-s07 — §11.7 Where Are the ATP and NADPH Used?
- neet-bio-11-photosynthesis-in-higher-plants-s08 — §11.8 The C4 Pathway
- neet-bio-11-photosynthesis-in-higher-plants-s09 — §11.9 Photorespiration
- neet-bio-11-photosynthesis-in-higher-plants-s10 — §11.10 Factors Affecting Photosynthesis

## Output format (witcard.v1) — reply with ONE JSON object only, no prose
{"format": "witcard.v1", "cards": [ <card>, ... ]}

Each card:
- "id": lowercase a-z 0-9 and hyphens, unique, e.g. "wc-bio11-01"
- "exams": ["NEET"]
- "chapter_id": "neet-bio-11-photosynthesis-in-higher-plants"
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
- "ncert": NCERT section reference, e.g. "NCERT Biology 11 §11.1"

## Rules
- Every fact must agree with the NCERT book named above. If unsure, leave the card out.
- No PYQ counts, years-asked statistics or percentages of questions.
- Plain, warm language for a 16-year-old. One idea per card. No clutter.
- Cover the subtopics in NCERT order; 3–6 cards per subtopic.


## Three example cards (from other chapters — copy the style, not the content)
```json
[
 {
  "id": "wc-bio11-cell-01",
  "exams": [
   "NEET"
  ],
  "chapter_id": "neet-bio-11-cell-the-unit-of-life",
  "subtopic_id": "neet-bio-11-cell-the-unit-of-life-s02",
  "title": "Cell theory in three names",
  "core": "Schleiden (1838, plants) and Schwann (1839, animals) proposed that living things are made of cells. Virchow (1855) added that new cells come only from pre-existing cells.",
  "diagram": {
   "w": 240,
   "h": 100,
   "items": [
    {
     "t": "circle",
     "cx": 50,
     "cy": 50,
     "r": 26,
     "tone": "accent"
    },
    {
     "t": "circle",
     "cx": 50,
     "cy": 50,
     "r": 7,
     "fill": true
    },
    {
     "t": "vector",
     "x1": 84,
     "y1": 50,
     "x2": 122,
     "y2": 50
    },
    {
     "t": "circle",
     "cx": 155,
     "cy": 50,
     "r": 20
    },
    {
     "t": "circle",
     "cx": 205,
     "cy": 50,
     "r": 20
    },
    {
     "t": "label",
     "x": 120,
     "y": 92,
     "text": "Omnis cellula-e cellula"
    }
   ]
  },
  "shortcut": "Schleiden – Schwann – Virchow, in that order: plants, animals, then 'cells from cells'.",
  "insight": "Schwann's theory did not explain how new cells form. Virchow's addition completed the modern cell theory.",
  "ncert": "NCERT Biology XI, 8.2"
 },
 {
  "id": "wc-bio11-cell-02",
  "exams": [
   "NEET"
  ],
  "chapter_id": "neet-bio-11-cell-the-unit-of-life",
  "subtopic_id": "neet-bio-11-cell-the-unit-of-life-s04",
  "title": "A prokaryote has no nuclear membrane",
  "core": "Prokaryotic cells (bacteria, blue-green algae, mycoplasma, PPLO) have genetic material in a nucleoid with no nuclear membrane, often plasmids, and 70S ribosomes. They have no membrane-bound organelles.",
  "diagram": {
   "w": 240,
   "h": 120,
   "items": [
    {
     "t": "rect",
     "x": 40,
     "y": 30,
     "w": 150,
     "h": 60,
     "rx": 30,
     "tone": "accent"
    },
    {
     "t": "path",
     "d": "M 90 55 Q 110 40 125 58 Q 140 75 115 72 Q 95 70 90 55 Z"
    },
    {
     "t": "circle",
     "cx": 160,
     "cy": 48,
     "r": 6
    },
    {
     "t": "circle",
     "cx": 70,
     "cy": 72,
     "r": 2.5,
     "fill": true
    },
    {
     "t": "circle",
     "cx": 150,
     "cy": 76,
     "r": 2.5,
     "fill": true
    },
    {
     "t": "path",
     "d": "M 190 60 Q 205 45 215 62 Q 225 78 235 60"
    },
    {
     "t": "label",
     "x": 110,
     "y": 108,
     "text": "nucleoid"
    },
    {
     "t": "label",
     "x": 170,
     "y": 24,
     "text": "plasmid"
    },
    {
     "t": "label",
     "x": 40,
     "y": 108,
     "text": "70S ribosomes",
     "anchor": "start"
    }
   ]
  },
  "shortcut": "Prokaryote = no membrane-bound organelles. Its ribosomes are 70S (50S + 30S).",
  "insight": "The mesosome, an infolding of the plasma membrane, helps in cell-wall formation, DNA replication and distribution, respiration and secretion.",
  "ncert": "NCERT Biology XI, 8.4"
 },
 {
  "id": "wc-bio11-cell-03",
  "exams": [
   "NEET"
  ],
  "chapter_id": "neet-bio-11-cell-the-unit-of-life",
  "subtopic_id": "neet-bio-11-cell-the-unit-of-life-s04",
  "title": "The three-layered cell envelope",
  "core": "Most bacteria have a cell envelope of three layers: the outer glycocalyx, then the cell wall, then the plasma membrane. They act together as one protective unit.",
  "diagram": {
   "w": 240,
   "h": 120,
   "items": [
    {
     "t": "circle",
     "cx": 120,
     "cy": 60,
     "r": 52,
     "tone": "muted"
    },
    {
     "t": "circle",
     "cx": 120,
     "cy": 60,
     "r": 42,
     "tone": "accent"
    },
    {
     "t": "circle",
     "cx": 120,
     "cy": 60,
     "r": 34
    },
    {
     "t": "label",
     "x": 185,
     "y": 20,
     "text": "glycocalyx",
     "anchor": "start"
    },
    {
     "t": "label",
     "x": 172,
     "y": 60,
     "text": "cell wall",
     "anchor": "start"
    },
    {
     "t": "label",
     "x": 120,
     "y": 64,
     "text": "membrane"
    }
   ]
  },
  "shortcut": "Gram-positive bacteria keep the Gram stain; Gram-negative bacteria lose it.",
  "insight": "A loose glycocalyx is a slime layer; a thick, tough one is a capsule.",
  "ncert": "NCERT Biology XI, 8.4"
 }
]
```
