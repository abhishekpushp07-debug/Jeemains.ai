# Last phase: owner's "full authority" turn (4 Dec)

Owner (4 Dec): "Bhai mujhse mat pucho. I give you full authority over the project ... Do not ask me any questions. Take all the decisions.
Also wing fire blood line me tag nahi hai ? App tags nahi dikha rha."
So Phase 3 of plan/plan.md is taken as approved. Every pocket is small, tested on isolated DBs, no AI, nothing on live.

## Score 200 tags (owner's report): DONE
- Live read by the deployer (read-only, 4 Dec):
  - The door `GET /api/question-tags/{s200-… / s200w-…}` answers 200 with topic / subtopic / concept / source.
  - "Tags students ko" is On; 1,800 items a series; 75/75 joined.
  - The app NEVER called the door for a Score 200 id in 24 h of logs (it did for High Chance).
  - Cause 1 (app): the app does not call it. Told in `docs/app_reply_v7/MESSAGE_FOR_APP.md` (point 4) and `WEBSITE_REPLY_V7.md` §4.5 / §5.4.
  - Cause 2 (website): style / skill absent on all 3,600 live items. The banks were applied before the tags pocket (1 Dec), so "type" and "skill" never showed.
- Fix: `t200_store.fill_tags()`, called by the 15-minute upkeep (`jobs.py`, fenced, beside the run).
  - Once per DNA file, it reads the very file the bank was applied with (`bank.meta_file`, kept in storage).
  - It sets only style / skill, and only where missing. No version, crop, mock or other field change, no AI.
  - The bank is marked `tags_from` / `tags_filled_at` / `tags_filled`; if the file cannot be read, it is tried again next run.
- Test `tests/t200_fill1e.py` (real PDF + real DNA, live state rebuilt): Bloodline 18/18, Wing Fire 18/18.
- Neighbours: t200_tags310 10/10 + 10/10, t200_iso306 55/55, yaad_night1b4 19/19, bank_resume1b3 11/11, abhyaas1c4 32/32, storage_stuck_edge232 25/25, tags_made_iso304 29/29.
- On live: the first upkeep after the next publish fills both banks. The app shows the chips only after its new build calls the door.

## Phase 3.5 "Solution dekha" in the analysis PDF: DONE
- `analysis_api.load`: when the paper had solutions opened, analysis gets `solution_seen` {count, seconds, solution_time_over} and each such question gets `solution_seen` / `solution_seconds`.
  - The cache mark gets `sol:N` only then, so every other analysis keeps its cache and its exact shape.
- `analysis_pdf.render`:
  - cover line "Solution dekha: paper ke dauraan N sawaalon ka solution dekha (0m 02s). Solution khulne ke baad un sawaalon ka jawab badla nahi ja sakta tha. Qs by Qs mein S."
  - Qs by Qs: "12 S" plus the legend "S = paper ke dauraan solution dekha."
- Test `tests/sol_pdf_p3.py` 15/15. PDFs rendered and looked at (cover, last page, the one without Solution).

## Phase 3.3 Dark-mode main button: DONE
- `app-theme.css`: `.dark .btn-primary` / default `jeelive-button` use the same red as light (#E5162A → #CC0D20).
  - Before: the old maroon #5C0025 on the #0E0A0C page was 1.3:1 and sank into the page.
  - Now: about 3.4:1 to the page and 5.7:1 to its white words. Light mode is unchanged.
- Seen at desk and 390 (home: "Start free", "Opens 9 Dec").

## Phase 3.4 Near names for short forms: DONE
- `hc_chapters.py`:
  - `one()` gives -ices / -ex / -ix one form (Matrices / Matrix, Vertices / Vertex, Indices / Index).
  - `short_form()`: a 2–6 letter word, or single letters like "P & C", that are the first letters of the other name's words (SHM, AC, AOD, P&C, GOC, EMI).
  - Never: p / s block, 1D / 2D, I / II, Wave / Ray Optics, SHM / Wave Optics, GOC / Organic Chemistry …
  - Warning only; the chapter key itself is unchanged.
- Test `tests/hc_near_p3.py` 5/5 (the T1 list's two known misses are now warned); hc_chapters319 56/56, hc_chapters319_t1 34/34.

## Phase 3.2 Faster chapter-wise memory: DONE
- `hc_cw.seen_all` keeps a per-student memory `tejas_hc_memory` {seen [[list question, when]], upto, n, recent}: ids and times only.
  - It is brought up to date from the attempts started since the last count (index user_id + started_at), with a 2-minute re-read window, skipping starts already counted.
  - If the student's count of started attempts is not what the memory expects (an older start came in, or one went away), everything is counted again once.
  - Same answer as reading every mock; account deletion keeps attempts too, so the memory follows the same rule.
- Test `tests/hc_memory_p3.py` 20/20: every step equals the old way, no re-read when nothing is new, 5 reads at once.
  - Local DB: 3.8 ms at 300 mocks, 4.8 ms at 600 (old way 17 ms, 33 ms).
- Neighbours: hc_cw320 68/68, hc_cw320_t1 27/27, hc_cov321 19/19, hc_mine322 32/32, high_chance_iso277 135/135.

## Phase 3.1 Upload safety for big PDFs: DONE
- Measured (`tests/t200_mem_p3.py`, real Bloodline PDF made bigger with noise pictures, no DB):
  - 10 MB: peak 196 MB.
  - 93 MB: peak 357 MB, the machine's second cut ran (50 s).
  - 104 MB: peak 380 MB, but the machine refused every item ("Use a PDF within 100 MB.").
- Found: Score 200 took uploads up to 120 MB while its second cut (the main upload machine, book_pdf.LIMIT) stops at 100 MB. A 100–120 MB PDF ran the whole dry run and then failed every item.
- Fix: `t200_store.MAX` = 100 MB, refused at the start with "File 100 MB tak ki ho: sawaal kaatne wali machine isse bada PDF nahi kholti. …".
  - The request model no longer cuts it to a bare 422.
- Already safe:
  - book PDFs (100 MB limit, sandboxed worker with resource limits, 6 MB upload pieces)
  - High Chance Excel (5 / 10 MB limits)
- Test `tests/t200_limit_p3.py` 5/5.
