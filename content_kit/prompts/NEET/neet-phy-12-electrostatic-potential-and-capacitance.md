# Wit Cards — NEET · Physics · Class 12 · Electrostatic Potential and Capacitance

You are writing Wit Cards: tiny, exact, beautiful revision cards for NEET students.
Source of truth: NCERT Physics Part I, Class XII (rationalised, 2023-24 onward), chapter 2 (https://ncert.nic.in/textbook/pdf/leph102.pdf).

## Subtopics of this chapter
- neet-phy-12-electrostatic-potential-and-capacitance-s01 — §2.2 Electrostatic Potential
- neet-phy-12-electrostatic-potential-and-capacitance-s02 — §2.3 Potential Due to a Point Charge
- neet-phy-12-electrostatic-potential-and-capacitance-s03 — §2.4 Potential Due to an Electric Dipole
- neet-phy-12-electrostatic-potential-and-capacitance-s04 — §2.5 Potential Due to a System of Charges
- neet-phy-12-electrostatic-potential-and-capacitance-s05 — §2.6 Equipotential Surfaces
- neet-phy-12-electrostatic-potential-and-capacitance-s06 — §2.7 Potential Energy of a System of Charges
- neet-phy-12-electrostatic-potential-and-capacitance-s07 — §2.8 Potential Energy in an External Field
- neet-phy-12-electrostatic-potential-and-capacitance-s08 — §2.9 Electrostatics of Conductors
- neet-phy-12-electrostatic-potential-and-capacitance-s09 — §2.10 Dielectrics and Polarisation
- neet-phy-12-electrostatic-potential-and-capacitance-s10 — §2.11 Capacitors and Capacitance
- neet-phy-12-electrostatic-potential-and-capacitance-s11 — §2.12 The Parallel Plate Capacitor
- neet-phy-12-electrostatic-potential-and-capacitance-s12 — §2.13 Effect of Dielectric on Capacitance
- neet-phy-12-electrostatic-potential-and-capacitance-s13 — §2.14 Combination of Capacitors
- neet-phy-12-electrostatic-potential-and-capacitance-s14 — §2.15 Energy Stored in a Capacitor

## Output format (witcard.v1) — reply with ONE JSON object only, no prose
{"format": "witcard.v1", "cards": [ <card>, ... ]}

Each card:
- "id": lowercase a-z 0-9 and hyphens, unique, e.g. "wc-phy12-01"
- "exams": ["NEET"]
- "chapter_id": "neet-phy-12-electrostatic-potential-and-capacitance"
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
- "ncert": NCERT section reference, e.g. "NCERT Physics 12 §2.2"

## Rules
- Every fact must agree with the NCERT book named above. If unsure, leave the card out.
- No PYQ counts, years-asked statistics or percentages of questions.
- Plain, warm language for a 16-year-old. One idea per card. No clutter.
- Cover the subtopics in NCERT order; 3–6 cards per subtopic.


## Three example cards (from other chapters — copy the style, not the content)
```json
[
 {
  "id": "wc-phy11-lom-01",
  "exams": [
   "JEE",
   "NEET"
  ],
  "chapter_id": "jee-phy-11-laws-of-motion",
  "subtopic_id": "jee-phy-11-laws-of-motion-s03",
  "title": "Constant velocity means zero net force",
  "core": "A body stays at rest or keeps moving with constant velocity unless a net external force acts on it. Inertia is this resistance to change in motion.",
  "formula": "\\sum \\vec F = 0 \\;\\Rightarrow\\; \\vec v = \\text{constant}",
  "diagram": {
   "w": 240,
   "h": 120,
   "items": [
    {
     "t": "rect",
     "x": 90,
     "y": 50,
     "w": 60,
     "h": 36,
     "rx": 6
    },
    {
     "t": "line",
     "x1": 20,
     "y1": 86,
     "x2": 220,
     "y2": 86,
     "tone": "muted"
    },
    {
     "t": "vector",
     "x1": 150,
     "y1": 40,
     "x2": 205,
     "y2": 40,
     "tone": "accent"
    },
    {
     "t": "label",
     "x": 178,
     "y": 30,
     "text": "v = const"
    },
    {
     "t": "label",
     "x": 120,
     "y": 110,
     "text": "ΣF = 0"
    }
   ]
  },
  "shortcut": "If velocity is constant, even non-zero, net force is zero. A raindrop at terminal speed has weight balanced by air drag.",
  "insight": "Passengers lurch forward when a bus brakes: their bodies tend to keep moving (inertia of motion).",
  "trap": "Thinking a moving body needs a net force to keep moving.",
  "ncert": "NCERT Physics XI, 4.3–4.4"
 },
 {
  "id": "wc-phy11-lom-02",
  "exams": [
   "JEE",
   "NEET"
  ],
  "chapter_id": "jee-phy-11-laws-of-motion",
  "subtopic_id": "jee-phy-11-laws-of-motion-s04",
  "title": "Force is the rate of change of momentum",
  "core": "Newton's second law: the net external force equals the rate of change of linear momentum. For constant mass it becomes F = ma, with acceleration along the net force.",
  "formula": "\\vec F_{net}=\\frac{d\\vec p}{dt}=m\\vec a",
  "diagram": {
   "w": 240,
   "h": 120,
   "items": [
    {
     "t": "rect",
     "x": 95,
     "y": 45,
     "w": 50,
     "h": 40,
     "rx": 6
    },
    {
     "t": "label",
     "x": 120,
     "y": 70,
     "text": "m"
    },
    {
     "t": "vector",
     "x1": 30,
     "y1": 65,
     "x2": 92,
     "y2": 65,
     "tone": "accent"
    },
    {
     "t": "label",
     "x": 55,
     "y": 55,
     "text": "F"
    },
    {
     "t": "vector",
     "x1": 150,
     "y1": 65,
     "x2": 200,
     "y2": 65
    },
    {
     "t": "label",
     "x": 178,
     "y": 55,
     "text": "a"
    },
    {
     "t": "line",
     "x1": 20,
     "y1": 85,
     "x2": 220,
     "y2": 85,
     "tone": "muted"
    }
   ]
  },
  "shortcut": "Draw the free-body diagram first, then write ΣF = ma separately along each axis. Components along different axes never mix.",
  "insight": "When mass changes (sand falling on a moving belt) use F = v dm/dt, not ma.",
  "trap": "Using F = ma for a variable-mass system.",
  "ncert": "NCERT Physics XI, 4.5"
 },
 {
  "id": "wc-phy11-lom-03",
  "exams": [
   "JEE",
   "NEET"
  ],
  "chapter_id": "jee-phy-11-laws-of-motion",
  "subtopic_id": "jee-phy-11-laws-of-motion-s04",
  "title": "Impulse is the area under the F–t graph",
  "core": "Impulse is force multiplied by the time it acts, and it equals the change in momentum. For a varying force it is the area under the force–time graph.",
  "formula": "J = F\\,\\Delta t = \\Delta p",
  "diagram": {
   "w": 240,
   "h": 130,
   "items": [
    {
     "t": "axes",
     "x": 30,
     "y": 110,
     "w": 190,
     "h": 90,
     "xl": "t",
     "yl": "F"
    },
    {
     "t": "path",
     "d": "M 50 110 L 110 35 L 170 110 Z",
     "fill": true,
     "tone": "accent"
    },
    {
     "t": "label",
     "x": 110,
     "y": 90,
     "text": "J = Δp"
    }
   ]
  },
  "shortcut": "Read impulse straight off an F–t graph as its area; divide by mass to get the change in velocity.",
  "insight": "A cricketer pulls the hands back while catching: a longer Δt gives a smaller force for the same Δp.",
  "ncert": "NCERT Physics XI, 4.5"
 }
]
```
