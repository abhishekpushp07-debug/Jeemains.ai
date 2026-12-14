# Wit Cards content kit (Phase 4)

Owner-driven, no AI calls from the app or the server.

1. Open `prompts/<JEE|NEET>/<chapter_id>.md` — one prompt per backbone chapter, with the witcard.v1 format and three example cards.
2. Paste it into ChatGPT. Save the reply as a `.json` file (`{"format": "witcard.v1", "cards": [...]}`).
3. Import (checks every card, renders LaTeX to SVG, skips duplicates, never deletes):
   `cd /app/backend && python -m features.witcards.importer /path/to/file.json`
   Each failing card is listed with its id and reasons; the good ones are imported. Re-importing is safe (by id).

- `samples/sample_phase4.json` — the 40 hand-written, NCERT-checked sample cards.
- `tools/tex2svg.mjs` — LaTeX → SVG (MathJax), used by the importer.
- `tools/make_prompts.py` — regenerates the prompts from the syllabus backbone.
