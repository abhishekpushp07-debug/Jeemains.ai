# Phase 31: Colleges pipeline — base list, college.v1 format, checker, importer, read API

Version: phase-31 (v3, owner 12 Dec 2026: "build the complete pipeline… data will be supplied by me… in the end phase"). Product rules: `../overview.md` → "Colleges = owner's model". **No student screen in this phase** (pictures + samples = 31b, screens = 32). Home's Colleges tile keeps "Jald aa raha hai" until Phase 32. Helpful notes from an earlier builder: `handoff_notes.md` (Rank data locations and counts, de-dup rule, COMEDK fees, cut-off endpoints).

## The owner's file format (the owner already has this ChatGPT prompt; files must import as-is)
```
{ "format": "college.v1", "name", "short_name", "city", "state",
  "type": "IIT/NIT/IIIT/GFTI/State Govt/Private/Deemed/BITS", "updated": "YYYY-MM-DD",
  "sections": {
    "about":        {"summary", "points": [], "facts": {"Established", "Campus size"}, "sources": []},
    "rankings":     {"NIRF": {"rank","year"}, "India Today": {"rank","year"}, "QS World": {"rank","year"}, "sources": []},
    "admission":    {"summary", "points": [], "exams": [], "sources": []},
    "fees":         {"tuition_per_year_inr", "hostel_mess_per_year_inr", "one_time_admission_inr", "year", "sources": []},
    "cutoffs":      {"summary", "rows": [{"exam","branch","category","closing_rank","year"}], "sources": []},
    "courses":      {"summary", "points": [], "sources": []},
    "placements":   {"median_lpa","highest_lpa","percent_placed","top_recruiters": [],"year","sources": []},
    "campus_life":  {"summary", "points": [], "sources": []},
    "scholarships": {"points": [], "sources": []},
    "special":      {"summary", "points": [], "sources": []} } }
```
Rules given to ChatGPT: summary ≤ 280 chars; 3–8 points; every number with year + source link; "Not found" when unknown; simple English.

## Functional requirements
- REQ-800 [always] **Base list:** every institute in our Rank data (JoSAA + JAC, JEE Adv incl. IISc, WBJEE, COMEDK, BITSAT), de-duplicated into one college per institute (exam chips), each with a stable slug id, name, short name, city, state, type, exams, Rank-data ids. Exported checksummed to `backend/data/colleges/`, in the content bundle (bootstrap inserts missing only). Engineering only; `stream: "engineering"` field so medical can join later.
- REQ-801 [always] **Importer** (command line, not a public route): takes one or many owner files (JSON, or JSON inside ChatGPT markdown code blocks, several per file), matches each to an existing college by normalised name + city (the handoff de-dup rule) or creates a new college, then validates and publishes.
  - Publishes section by section: passing sections go live; failing ones stay "coming soon".
  - Keeps the previous version on re-import; never deletes.
  - Tolerates harmless ChatGPT habits (trailing commas, smart quotes, "₹1,20,000", "12 LPA", "Not found") by normalising, never by guessing.
- REQ-802 [always] **Checker** with a plain-words report per file: schema errors, unknown/ambiguous college, any number (fees, placements, rankings, cut offs) without year or without a source link, out-of-range values, too-long text, empty/duplicate points, non-http links, placeholder or AI text ("lorem", "TBD", "as an AI", "I cannot browse"). "Not found" is valid and shows as "Not available".
- REQ-803 [always] **Cut offs auto-filled from our Rank data** for every college that has Rank data (same numbers as the Rank tools, latest year, per exam / category / round summary). Owner file cut-off rows are used only where we have no Rank data. COMEDK fees from our data are used when the owner file has none.
- REQ-804 [always] **Read API** (`features/colleges/`, isolated): `GET /api/colleges/index` (tiny search index: id, name, short, city, state, type, exams, NIRF rank if published, has_content flag; ETag + cache) and `GET /api/colleges/{id}` (all published sections + section status + sources + last updated). Cut offs section served from Rank data.
- REQ-805 [always] Nothing outside this pocket changes: Home, Rank, Dream, Rapid Fire, themes, app.json, symlink, requirements, deploy config.

## Quality requirements
```
Q-270 Tag: List.Correctness
      Scale: duplicate / wrongly merged / mis-typed colleges in the base list
      Meter: tests + 50-row manual sample against our Rank data
      Must: 0   Plan: 0
Q-271 Tag: Checker.Strength
      Scale: seeded bad files (≥ 30 kinds of mistakes) that publish a bad value
      Must: 0   Plan: 0
Q-272 Tag: Import.Tolerance
      Scale: realistic ChatGPT-style good files (code blocks, ₹ formats, "Not found", several per file) that fail to import
      Must: 0   Plan: 0
Q-273 Tag: Cutoff.Accuracy
      Scale: differences between Colleges cut offs and the Rank tools' answers
      Meter: 300 random college/branch/exam picks
      Must: 0   Plan: 0
Q-274 Tag: Lightness
      Scale: gzipped size of /api/colleges/index for 500 colleges (with synthetic padding to 500)
      Must: ≤ 80 KB   Plan: ≤ 60 KB
Q-275 Tag: Isolation
      Scale: changes outside features/colleges, data/colleges, bundle entry, tests; failing earlier tests
      Must: 0   Plan: 0
```
