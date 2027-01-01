# Phase 143 journeys

superseded: JRN-14204 (the 20-fact cap; formula-led chapters now show up to 30 facts), JRN-14207 (Botany now opens on "Top facts", not on a facts-only Phase 142 page)

- id: JRN-14301
  steps: Open Formula → NEET → Botany → any chapter, e.g. The Living World.
  expected: The page opens on "Top facts (N)", with N between 30 and 50 where the chapter has that many good facts. Facts sit under NCERT topic headers, are numbered, and the top 10 carry "Must know". "G_plant ∝ t_life" and other weak formulas appear nowhere.

- id: JRN-14302
  steps: Open NEET Zoology → a chapter with real formulas (e.g. Evolution with Hardy–Weinberg, or Organisms and Populations with growth equations).
  expected: With 1–3 real formulas, they show as "Key formulas" at the top of Top facts. With more than 3, they show in a "Formulas (K)" tab. Each one is a real equation.

- id: JRN-14303
  steps: Open JEE or NEET Chemistry → p-Block (and d-and-f).
  expected: It is fact-led: "Top facts" is the default tab, with the most important facts first, including past-paper ones.

- id: JRN-14304
  steps: Open JEE Physics → Laws of Motion.
  expected: It is formula-led: "Formulas (N)" with every real formula (as in Phase 142), plus "Zaroori facts" with at most 30.

- id: JRN-14305
  steps: Read the Top facts of 5 fact-led chapters.
  expected: At most 5% are trivial, duplicate or off-syllabus. No two facts say the same thing. Every NCERT topic that has live cards has at least one fact.

- id: JRN-14306
  steps: Look at fact cards in light and dark mode at 390 px and ~760 px.
  expected: Each is one clean glass card with a bold key term, a 1–2 line gist, a figure thumbnail where the card has a figure, and the "Asked in" / Beyond NCERT chips. 0 text under 4.5:1, no clutter, nothing behind the bottom button or dock.

- id: JRN-14307
  steps: In the Formula chooser, look at a Biology chapter and a Physics chapter.
  expected: The Biology chapter reads "N top facts". The Physics chapter reads "N formulas · M facts".

- id: JRN-14308
  steps: On a Formula page, tap "Play this chapter".
  expected: Match opens for the same exam with that chapter already selected, and a round can start.

- id: JRN-14309
  steps: Open a Formula page whose chapter has no playable Match (if any).
  expected: The button reads "Match soon" and is disabled.

- id: JRN-14310
  steps: In NEET Match, look at biological classification, structural organisation in animals, biotechnology and its applications, organisms and populations, mechanical properties of solids and motion in a straight line.
  expected: Each has at least 12 live sets (the API catalog counts), and a round starts with a full deck. The added sets have no repeats in the chapter, show the right chapter topic, and carry a correct source line.

- id: JRN-14311
  steps: Open the largest fact-led chapter and the largest formula-led chapter, 5 times each.
  expected: The first facts or formulas are visible within 1200 ms every time, and scrolling shows no blank screen.
