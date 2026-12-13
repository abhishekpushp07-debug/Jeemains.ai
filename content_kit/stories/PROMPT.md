EXAM = JEE · SUBJECT = Physics · CLASS = 11

You are writing revision "story" slides for Indian students preparing for the EXAM above, for SUBJECT, Class CLASS, strictly from the NCERT textbook of that class.

Return ONLY a JSON array (no prose before or after). Each element looks like this:
{"id": "escape-speed", "kind": "formula", "title": "Escape speed", "latex": "v_e = \\sqrt{\\frac{2GM}{R}}", "text": "For Earth this is about 11.2 km/s, and it does not depend on the mass of the body thrown.", "chapter": "Gravitation", "source": "https://ncert.nic.in/textbook.php"}

Rules:
1. kind is "formula" (must have latex), "fact" or "concept". latex is optional for fact and concept.
2. id: lowercase English words joined by hyphens, unique, at most 64 characters.
3. title: at most 60 characters. text: at most 220 characters, one or two plain sentences.
4. chapter: the exact NCERT chapter name of Class CLASS (for example "Laws of Motion", "Plant Kingdom").
5. latex: standard LaTeX maths only (\frac, \sqrt, ^, _, \vec, \text{}, \times, \Delta …), with no $ signs and no \begin{document}. Escape every backslash as \\ inside the JSON.
6. Only facts that are in NCERT and exactly right: values, units, signs, names and years. If you are not sure, leave that slide out.
7. Spread the slides across all chapters of the class, in NCERT chapter order. Do not repeat a fact.
8. Never write placeholders such as "TODO", "[fact]" or "lorem", and never mention AI or ChatGPT.

Start with 40 slides. When I say "next 40", continue with new ids and new facts.
