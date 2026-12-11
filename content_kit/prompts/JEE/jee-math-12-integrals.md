# Wit Cards — JEE · Mathematics · Class 12 · Integrals

You are writing Wit Cards: tiny, exact, beautiful revision cards for JEE students.
Source of truth: NCERT Mathematics Part II, Class XII (rationalised, 2023-24 onward), chapter 7 (https://ncert.nic.in/textbook/pdf/lemh201.pdf).

## Subtopics of this chapter
- jee-math-12-integrals-s01 — §7.2 Integration as an Inverse Process of Differentiation
- jee-math-12-integrals-s02 — §7.3 Methods of Integration
- jee-math-12-integrals-s03 — §7.4 Integrals of Some Particular Functions
- jee-math-12-integrals-s04 — §7.5 Integration by Partial Fractions
- jee-math-12-integrals-s05 — §7.6 Integration by Parts
- jee-math-12-integrals-s06 — §7.7 Definite Integral
- jee-math-12-integrals-s07 — §7.8 Fundamental Theorem of Calculus
- jee-math-12-integrals-s08 — §7.9 Evaluation of Definite Integrals by Substitution
- jee-math-12-integrals-s09 — §7.10 Some Properties of Definite Integrals

## Output format (witcard.v1) — reply with ONE JSON object only, no prose
{"format": "witcard.v1", "cards": [ <card>, ... ]}

Each card:
- "id": lowercase a-z 0-9 and hyphens, unique, e.g. "wc-math12-01"
- "exams": ["JEE"]
- "chapter_id": "jee-math-12-integrals"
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
- "ncert": NCERT section reference, e.g. "NCERT Mathematics 12 §7.2"

## Rules
- Every fact must agree with the NCERT book named above. If unsure, leave the card out.
- No PYQ counts, years-asked statistics or percentages of questions.
- Plain, warm language for a 16-year-old. One idea per card. No clutter.
- Cover the subtopics in NCERT order; 3–6 cards per subtopic.


## Three example cards (from other chapters — copy the style, not the content)
```json
[
 {
  "id": "wc-math12-int-01",
  "exams": [
   "JEE"
  ],
  "chapter_id": "jee-math-12-integrals",
  "subtopic_id": "jee-math-12-integrals-s01",
  "title": "Integration undoes differentiation",
  "core": "An antiderivative F of f satisfies F′ = f. The integral is a family of curves F(x) + C that differ by a vertical shift.",
  "formula": "\\int x^n\\,dx=\\frac{x^{n+1}}{n+1}+C\\;(n\\ne-1),\\qquad \\int \\frac{dx}{x}=\\ln|x|+C",
  "diagram": {
   "w": 240,
   "h": 130,
   "items": [
    {
     "t": "axes",
     "x": 30,
     "y": 115,
     "w": 190,
     "h": 105
    },
    {
     "t": "plot",
     "pts": [
      [
       50,
       40
      ],
      [
       70,
       70
      ],
      [
       90,
       90
      ],
      [
       110,
       100
      ],
      [
       130,
       100
      ],
      [
       150,
       90
      ],
      [
       170,
       70
      ],
      [
       190,
       40
      ]
     ],
     "tone": "accent"
    },
    {
     "t": "plot",
     "pts": [
      [
       50,
       60
      ],
      [
       70,
       90
      ],
      [
       90,
       110
      ],
      [
       110,
       120
      ],
      [
       130,
       120
      ],
      [
       150,
       110
      ],
      [
       170,
       90
      ],
      [
       190,
       60
      ]
     ]
    },
    {
     "t": "label",
     "x": 205,
     "y": 38,
     "text": "+C",
     "anchor": "start"
    }
   ]
  },
  "shortcut": "Check any answer by differentiating it: you must get back the integrand.",
  "insight": "The slopes of all curves in the family match at the same x. Only C differs, fixed by one given point.",
  "ncert": "NCERT Mathematics XII, 7.2"
 },
 {
  "id": "wc-math12-int-02",
  "exams": [
   "JEE"
  ],
  "chapter_id": "jee-math-12-integrals",
  "subtopic_id": "jee-math-12-integrals-s02",
  "title": "Spot f′/f and write a log",
  "core": "Substitution t = g(x) turns ∫f(g(x)) g′(x) dx into ∫f(t) dt. The most common case is a numerator that is the derivative of the denominator.",
  "formula": "\\int \\frac{f'(x)}{f(x)}\\,dx=\\ln|f(x)|+C",
  "diagram": {
   "w": 240,
   "h": 100,
   "items": [
    {
     "t": "rect",
     "x": 20,
     "y": 30,
     "w": 80,
     "h": 40,
     "rx": 8
    },
    {
     "t": "rect",
     "x": 140,
     "y": 30,
     "w": 80,
     "h": 40,
     "rx": 8,
     "tone": "accent"
    },
    {
     "t": "vector",
     "x1": 102,
     "y1": 50,
     "x2": 138,
     "y2": 50
    },
    {
     "t": "label",
     "x": 60,
     "y": 55,
     "text": "x"
    },
    {
     "t": "label",
     "x": 180,
     "y": 55,
     "text": "t = g(x)"
    },
    {
     "t": "label",
     "x": 120,
     "y": 88,
     "text": "dt = g′(x) dx"
    }
   ]
  },
  "shortcut": "∫tan x dx = −ln|cos x| + C = ln|sec x| + C, because −sin x is the derivative of cos x.",
  "insight": "If the numerator is a constant multiple of the denominator's derivative, adjust the constant and use the log.",
  "ncert": "NCERT Mathematics XII, 7.3"
 },
 {
  "id": "wc-math12-int-03",
  "exams": [
   "JEE"
  ],
  "chapter_id": "jee-math-12-integrals",
  "subtopic_id": "jee-math-12-integrals-s03",
  "title": "Standard forms after completing the square",
  "core": "Quadratics in the denominator reduce to standard forms. Complete the square first, then match the form.",
  "formula": "\\int\\frac{dx}{x^2+a^2}=\\frac{1}{a}\\tan^{-1}\\frac{x}{a}+C,\\qquad\\int\\frac{dx}{\\sqrt{a^2-x^2}}=\\sin^{-1}\\frac{x}{a}+C",
  "diagram": {
   "w": 240,
   "h": 120,
   "items": [
    {
     "t": "axes",
     "x": 20,
     "y": 105,
     "w": 200,
     "h": 90,
     "yl": "y"
    },
    {
     "t": "plot",
     "pts": [
      [
       20,
       100
      ],
      [
       60,
       96
      ],
      [
       90,
       84
      ],
      [
       105,
       66
      ],
      [
       120,
       35
      ],
      [
       135,
       66
      ],
      [
       150,
       84
      ],
      [
       180,
       96
      ],
      [
       220,
       100
      ]
     ],
     "tone": "accent"
    },
    {
     "t": "label",
     "x": 168,
     "y": 60,
     "text": "1/(1 + x²)",
     "anchor": "start"
    }
   ]
  },
  "shortcut": "x² + 2x + 5 = (x + 1)² + 4, so ∫dx/(x² + 2x + 5) = ½ tan⁻¹((x + 1)/2) + C.",
  "insight": "The sign under the root decides the form: a² − x² gives sin⁻¹, while x² ± a² gives a log.",
  "ncert": "NCERT Mathematics XII, 7.4"
 }
]
```
