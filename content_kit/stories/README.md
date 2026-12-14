# Wit Cards Stories: content kit (story.v1)

There is one file per Home ring: JEE Physics, Chemistry and Maths, and NEET Physics, Chemistry, Botany and Zoology, each for Class 11 and Class 12 (14 rings).

## 1. Write a ring with ChatGPT
1. Open ChatGPT and paste the whole of `PROMPT.md`.
2. Replace the 3 values on its first line (exam, subject, class) and send it.
3. Ask for about 40 slides at a time. Then say "next 40, continue from the last id" until you have about 200.
4. Join the lists into one file named like `jee-physics-11.json`. The exact shape is in `samples/` and below.
5. Check every fact against NCERT yourself. The checker can't do that for you.

## 2. Check and import (on the server)
```
cd /app/backend
python -m features.stories.importer /path/jee-physics-11.json --dry-run   # check only
python -m features.stories.importer /path/jee-physics-11.json             # import (a new version; old ones are kept)
```
A file is **refused**, with every problem listed, if:
- the format, exam, subject or class is wrong;
- an id is not lowercase-and-hyphens, or is repeated;
- the kind is not formula, fact or concept;
- the title is over 60 characters, the text over 220, or the note over 220;
- two slides have the same text;
- a formula slide has no `latex`, or its LaTeX does not render;
- the chapter is not a chapter of that class and subject in our syllabus (use the NCERT chapter name, e.g. "Laws of Motion");
- it contains placeholder or AI text ("lorem", "TODO", "as an AI", "[fact]" …);
- a source is not an https link.

Formulas are drawn on our server as pictures: crisp, in light and navy, with no maths library in the app.

## Shape
```json
{"format": "story.v1", "exam": "JEE", "subject": "Physics", "class": 11,
 "slides": [{"id": "escape-speed", "kind": "formula", "title": "Escape speed",
             "latex": "v_e = \\sqrt{\\frac{2GM}{R}}",
             "text": "For Earth this is about 11.2 km/s, and it does not depend on the mass of the body thrown.",
             "chapter": "Gravitation", "note": "optional", "source": "https://ncert.nic.in/textbook.php"}]}
```
