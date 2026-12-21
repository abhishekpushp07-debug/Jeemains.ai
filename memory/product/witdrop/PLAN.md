# Match: master design and plan (W1–W30, phases 90–119)

Owner brief (20 Dec 2026): a 2048-style formula ↔ fact tile game that replaces the Stories rings. Water droplets, iPhone glass, very light. **Content, learning and fun first, screen-fit second** (scroll is fine). Levels 1–100, remembered per chapter. Transferable as an API and a standalone game. JEE playable by W6 and perfect by W10; NEET (Botany + Zoology) perfect by W16; English W17–21; Logical Reasoning W22–25; final polish W26–30. 30 phases × 25 small, isolated pockets. The CTO decides everything.

Each phase's binding `phaseNN/requirement.md` + `journeys.md` are written right before it starts, from what earlier phases actually delivered. This file is the map, not the contract.

---

## 1. Design pillars
1. **Knowledge decides the score.** Luck gets you a few merges. Knowing which fact belongs where lets you route tiles on purpose, build combos and survive longer.
2. **Every merge teaches.** A completed anchor ("splash") shows the whole chunk: the formula + all its facts + one "why" line. That's a mini concept map.
3. **Mistakes teach most.** Traps only exist between real look-alikes (e.g. "unit: W" vs Work W = F·s). Pushing a fact into its trap anchor freezes it for a few moves and shows the correction. Ordinary non-matching contact is harmless.
4. **Same anchor, deeper facts.** Each anchor has a pool of up to 10 levelled facts. At level 10, F = ma shows "unit N" and "vector law". At level 60 it shows "inertial frames only" and "F = dp/dt for variable mass". No basics at 60.
5. **Adaptive, remembered level.** Per chapter, an Elo-style rating (1–100) moves with performance. You can start anywhere, and it remembers.
6. **Light and calm.** 2D droplets, gradients and specular only. No per-tile blur, no 3D, ≤12 particles per splash, 60 fps on low-end Android.
7. **Never break what exists.** Chapter Stories, the Important deck, Rapid Fire, Rank, Colleges, stars and saved state stay untouched. Stories rings are replaced only where Match is ready (JEE at W6, NEET at W16).
8. **Liftable.** Engine, content and API form their own module, with no hard ties to the rest of the app except thin adapters (identity, rewards).

## 2. Rules (v0 in W1, frozen as v1 in W2)
- **Board:** 5×5 by default (owner: "4×4 is less"; R×C stays configurable). Tiles may be portrait up to 1:1.5, nearly edge to edge. The page may scroll outside the board, but swipes that start on the board are always moves.
- **Move:** swipe up, down, left or right. Every tile slides as far as it can, tiles nearest the wall first (2048 order).
- **Tiles:**
  - ANCHOR: a formula, concept or question, drawn as a big droplet "pool" with a liquid level k/n;
  - FACT: a small droplet "bead";
  - FROST: a frozen bead after a trap hit, which thaws after 3 moves (estimate).
- **Merge:**
  - A fact meeting its own anchor in the move direction merges, whichever tile moves.
  - An anchor can absorb several facts in one move (a combo).
  - A question anchor with a single answer bead is a "pair" (a splash of 2).
- **Completion:** an anchor that has absorbed all n of its chosen facts (n ≤ 5) completes. The splash removes it, the score is added, and the learned toast shows without blocking play.
- **Trap:** a fact meeting its designated look-alike anchor turns to FROST and shows its correction. There are no traps below level 30 (estimate).
- **Spawn:** 1 tile after every move that changed the board.
  - The solver never spawns an orphan fact or two ambiguous facts.
  - Active anchors are capped by level (3/4/5 on 5×5).
  - Trap density rises with level.
- **Game over:** each game has **5 lives** (owner, 20 Dec 2026), shown as 5 droplets in the HUD.
  - When the board is full and no merge is possible, one life is lost and the board is rescued: an "evaporate" clears at least 5 cells (estimate).
  - The rescue takes the oldest facts first. If it clears an anchor, that anchor's facts go too; it never leaves an orphan.
  - The cleared sets flash their correct pairings for about 1.5 s as a learning moment, and their rating outcome counts as unfinished.
  - The game ends only when a stuck board happens with 0 lives left. Lives don't refill inside a game in v0.
  - Modes added later: Sprint (60 moves), Daily Drop (same seed for everyone), Revise (due sets).
- **Score (estimate):**
  - Splash of 2 = 10, 3 = 30, 4 = 60, 5 = 100, 6 = 150.
  - Multiplied by combo (×1.5 per extra fact in the same move), by streak (consecutive completing moves) and by (1 + L/100).
  - A trap costs −20.
- **Determinism:** state = f(rules version, seed, content selection, moves), in the TS engine and the Python port alike.

## 3. Content model (schema v1 in W2)
- **Set** = {set_id, chapter_id, subject, exams[], kind (formula | concept | process | structure | question | value), anchor {text, level, why ≤140}, fact_pool [up to 10 facts], source_card_ids[], source_quotes[], lookalike_key?, version, status}.
- **Fact** = {fact_id, text (≤4 lines at ≥12 px), level 1–100 + reason, type (unit | dimension | symbol | condition | consequence | example | value | site | product | enzyme | function | feature | meaning | synonym | antonym | usage | rule | answer), trap? {anchor_set_id, correction ≤100}, source_quote}.
- **Sources:** live Wit Cards (title, gist, core, formula, insight, trap, shortcut, example, asked_in, beyond_ncert) and served Rapid Fire questions for question ↔ answer pairs. Never invent facts. Every fact quotes its source.
- **Gates:** schema; tile fit; strong-model entailment + correctness; uniqueness (a fact fits only its anchor within the session scope); number gate; text gate; dedup; notation (Unicode math, chemistry, italics for scientific names); live source ids; ID ownership by prefix; countgate.
- **Levels:** model judgement + signals (class, asked_in, beyond_ncert, subtlety, trap-ness). Recalibrated from play data from W9.

## 4. Levels and memory
- **Rating:** per (player, chapter), 1–100. Expected = 1 / (1 + e^((D − R)/15)); after each set outcome, R += 4 × (outcome − expected) (estimate). Outcome: clean completion 1; completion with a trap 0.5; unfinished at game over, or a trap hit, 0.
- **Start:** the student may pick any start level. Single-chapter default = remembered; multi-chapter default = the lowest remembered, explained.
- **Content window:** [L − 20, L + 10], never below L − 25, widening upward if thin.
- **Storage:** guests on the device, merged on sign-in; accounts on the server. Offline-first.

## 5. Look and feel
- **Tiles:** a subject tint per tile (Physics blue, Chemistry emerald, Maths violet, Botany leaf, Zoology coral, English rose, LR amber; final values from the theme). The anchor pool shows a liquid level; facts are beads.
- **Motion:**
  - slide ≤120 ms; absorb = the bead flows into the pool with a surface wobble ≤220 ms;
  - splash = ripple rings + ≤12 drops ≤450 ms; frost = a frosted bead with a soft crackle;
  - Reduce Motion = instant moves + fades.
- **Screens:** portal ring → setup sheet (subjects, chapters, level droplet slider) → board (HUD, learned strip) → results (learned sets, traps with corrections, level change, Open in Wit Cards).
- **Sound and haptics (W10):** soft water plinks, a splash, light haptics, all toggleable.

## 6. Architecture for transfer
- **Engine:** `src/match/engine/` in pure TS (0 deps), publishable as a package in W27. Python port in `backend/features/match/engine/`, with parity on golden vectors + random replays.
- **Backend module:** `backend/features/match/` (one include in server.py), own collections `match_*`, with adapters for identity (player()) and rewards only.
- **API v1:** `/api/match/v1/`:
  - `catalog`, `sets`, `packs/{chapter}`, `schema`, `rules`
  - `sessions` (start: seed + selection; finish: moves → server replay → verified score)
  - `progress`, `review`, `report`
  - Later: API keys, rate limits and metering, CORS, a web embed player and SDK docs.
- **Frontend:** `src/match/{engine,ui,api,state}`, routes `app/match/*`. The lab stays dev-only.

## 7. What must never break
Diamond rules. Chapter Stories (including src/stories/Viewer.tsx shared exports), the Important deck, Rapid Fire, Rank, Colleges, stars, saved state, the Liquid Glass UI and the Dream ring. Phase 71 security. The Phase 74 storage rules, backups and the 400/800 MB disk guard. Every paid call is preview-only, canary-first and budget-guarded. The supervisor-edit rule (holds first).

## 8. Budget
**The owner's cap for the whole Match programme is $100 (20 Dec 2026: "I will give you $100 if you ever need to spend, not $500").** It sits inside the existing $500 global cap. Spend as little as possible: most content is cut from data we already have.
| Bucket | Cap |
|---|---|
| Pilot `match-pilot` (W1) | $1.50 |
| JEE content (W3–W4) | ≈ $25 (estimate, set from the pilot's $/set) |
| Biology (W11–W15) | ≈ $14 |
| English + LR | ≈ $12 |
| Audits (W9, W16, W21, W25) | ≈ $10 |
If the cap gets tight, unspent JEE-fill caps are released first (their stop rules leave headroom). There's no new owner money without the owner's say.

---

## 9. Phases and pockets

### W1 / 90: POC (feel + content pilot)
Exit: fun loop proven at /match-lab; pilot sets correct and grounded; cost per set known.
1. RULES.md v0
2. engine types
3. seeded RNG
4. slide ×4 in 2048 order
5. merge + multi-absorb combo
6. completion + score v0
7. bump + no-op moves
8. trap → frost + correction event
9. solvable spawner + anchor caps
10. level window + fact-pool pick (≤5 in window)
11. game over + summary
12. golden vectors + headless sims (replay, orphan, full-board)
13. set schema v0 (pools, traps, Q↔A)
14. pilot anchors + fact pools from cards (grounded)
15. pilot Q↔A pairs from Rapid Fire (10 per chapter)
16. tile-fit gate (4 lines ≥12 px, 5×5, ≤1:1.5)
17. levels + reasons; traps from card `trap` fields
18. ambiguity + number, text and dedup gates
19. read-only pilot API + report + 30-set sample sheet
20. droplet tile
21. board + gestures + animations + scroll ownership
22. HUD + learned toast + long-press peek + results
23. lab controls + debug overlay
24. perf trace + bundle diff
25. zero-impact check + report

### W2 / 91: Engine v1 + content schema + API v1
Exit: rules frozen v1; TS↔Python parity 100%; API v1 live; importer gated.
1. RULES v1 from POC learnings (semver)
2. merge precedence edge cases
3. score/combo/streak table v1
4. frost v1 (duration, thaw)
5. spawner look-ahead (a merge always reachable)
6. spawn weights by level
7. session config object
8. compact move log + replay
9. 100 golden vectors
10. Python engine port
11. parity harness (vectors + 10k random)
12. content schema v1 + migration from v0
13. collections + indexes
14. importer gates
15. ID ownership prefixes + countgate
16. GET catalog
17. GET sets (filters, cursor, ETag)
18. GET packs/{chapter} (gz, version hash)
19. GET schema + rules
20. POST sessions start
21. POST sessions finish (server replay, no rewards)
22. identity adapter
23. OpenAPI tags + examples
24. tests on the pytest DB
25. module-boundary check + report

### W3 / 92: Content factory v1 + JEE Physics
Exit: all JEE Physics chapters have sets meeting the coverage, level-spread and correctness bars.
1. factory design from pilot metrics
2. card → concept clusters
3. anchor builder
4. fact-pool extraction
5. tile-text writer (Unicode math)
6. level assignment v1
7. trap mining (card traps + RF distractors)
8. correction lines
9. Q↔A pairs from RF
10. strong verifier v1
11. chapter ambiguity detector
12. gate + importer wiring
13. bucket + approvals + canary
14. checkpoint/cache (never repay)
15. supervised lane (holds rule)
16. Physics 11 batch A
17. Physics 11 batch B
18. Physics 12 batch A
19. Physics 12 batch B
20. coverage metric
21. level-band spread repair
22. sample sheets (20 per chapter)
23. fix pass
24. Physics packs
25. report

### W4 / 93: JEE Chemistry + Maths
Exit: all JEE Chemistry and Maths chapters meet the same bars.
1. Chemistry notation rules (subscripts, charges, arrows, IUPAC)
2. Chemistry anchor/fact types
3. Physical Chemistry run
4. Inorganic run
5. Organic run
6. Chemistry 12 batch A
7. Chemistry 12 batch B
8. Chemistry sample + fixes
9. Maths notation rules (∫ Σ lim, conditions)
10. Maths anchor/fact types
11. Algebra run
12. Calculus run
13. Coordinate geometry run
14. Vectors/3-D run
15. Trigonometry run
16. Probability/Statistics/rest run
17. Maths sample + fixes
18. cross-chapter ambiguity for multi-chapter play
19. level-band repair
20. coverage metrics
21. packs
22. catalog counts
23. number/formula recheck
24. spend reconcile
25. report

### W5 / 94: Game UI v1
Exit: full setup → play → results flow works in the app behind a flag.
1. routes app/match/*
2. subject chips (multi, preselected)
3. chapter list 11/12 with multi + select all
4. remembered level badges
5. level droplet slider + defaults
6. session start (API, pack fallback)
7. production board
8. droplet tiles v1
9. motion v1 (slide, absorb, splash, frost)
10. HUD v1
11. learned strip + peek
12. trap correction toast
13. pause/resume/quit
14. results v1
15. Elo update per chapter
16. level memory (guest local, account server, merge)
17. first-game coach marks (≤20 s)
18. gesture/scroll ownership
19. Reduce Motion
20. dark/light glass consistency
21. 340–430 and tablet layouts
22. empty/thin-window states
23. testIDs + a11y labels
24. perf + bundle
25. E2E + report

### W6 / 95: JEE PLAYABLE
Exit: JEE students reach Match from Home and play end to end, with nothing else broken.
1. JEE Home rings → Match portals (Dream ring stays)
2. portal ring visual + level badge
3. deep links
4. per-exam flag (JEE on, NEET stays on Stories)
5. NEET rings untouched
6. JEE Stories rings retired in the UI only, data intact
7. owner switch (if the owner page exists)
8. session history
9. results → Open card in Chapter Stories
10. resume after app kill
11. pack prefetch
12. offline play v1 (no rewards)
13. calibration events (privacy-safe)
14. API-down/empty guards
15. lab still dev-only
16. low-end Android check
17. web parity
18. regression of existing features
19. attribution note
20. copy polish
21. owner demo notes
22. independent E2E
23. fixes
24. retest
25. report

### W7 / 96: Learning depth
Exit: every session teaches visibly: learned cards, corrections, review, spaced repetition.
1. learned card v2
2. peek v2 (source chapter)
3. low-level lens hints
4. hint charges by level
5. trap correction v2
6. end-of-game review
7. review → card deep links
8. per-set mastery (Leitner)
9. SR scheduler
10. Revise mode
11. Weak-sets mode
12. due sets mixed in (≤30%)
13. mastery storage
14. chapter mastery meter
15. "learned today"
16. daily streak
17. reminder hook (existing opt-in)
18. why-line sample review
19. play-tuning pass
20. review a11y
21. perf
22. tests
23. E2E
24. fixes
25. report

### W8 / 97: Rewards, anti-cheat, offline v2
Exit: rewards only for server-replayed sessions; Phase 71 rules hold; offline sync is safe.
1. reward mapping to the existing economy
2. server replay for every rewarded session
3. impossible-session rejects
4. Phase 71 guest/offline caps
5. daily caps
6. offline sync + replay
7. delta packs
8. device pack limits
9. weekly board data model
10. Daily Drop seed
11. session rate limits
12. abuse tests
13. privacy check (no PII)
14. session TTL
15. backups include match_*
16. countgate for sets
17. error monitoring
18. tests
19. E2E
20. fixes
21. self-check of abuse paths
22. docs
23. load test
24. retest
25. report

### W9 / 98: JEE content QA
Exit: every JEE set has passed the strong-model audit; levels are calibrated from play.
1. audit plan + bucket
2. Physics audit
3. Chemistry audit
4. Maths audit
5. audit fix pass
6. item stats aggregation
7. IRT-lite set calibration
8. fact-level recalibration
9. trap effectiveness
10. confusing-tile repair
11. "report a tile" UI
12. report triage (owner page)
13. coverage gaps (source-bound)
14. band check
15. notation sweep
16. fit recheck
17. cross-chapter dedup
18. source/alias link check
19. owner sample sheet
20. gate regression tests
21. pack rebuild
22. spend reconcile
23. E2E spot checks
24. fixes
25. report

### W10 / 99: JEE PERFECT
Exit: JEE Match is polished, accessible, fast and social.
1. sound set
2. haptics map
3. settings toggles
4. screen-reader actions + announcements
5. colour-blind check
6. low-end perf tuning
7. memory/battery
8. weekly subject boards UI
9. same-seed friend challenge
10. Daily Drop UI
11. light share card
12. tutorial polish
13. copy polish
14. visual polish
15. interruptions/rotation
16. native device checklist for the owner
17. full JEE regression
18. fixes
19. retest
20. perf budget final
21. weight final
22. docs
23. owner demo
24. feedback fixes
25. report

### W11 / 100: Biology factory + Botany pilot
Exit: Biology set types proven on 2 Botany chapters.
1. Biology anchor types (process, structure, organism, classification)
2. fact types (site, product, enzyme, function, feature, example)
3. tile italics for scientific names
4. NEET look-alike traps
5. NCERT-grounded + Beyond tags
6. not_in_neet exclusion
7. pilot chapter A
8. pilot chapter B
9. verify/fit/level
10. sample sheet
11. prompt calibration
12. RF Biology Q↔A
13. Botany ambiguity
14. packs
15. bucket + approvals
16. supervised lane
17. Botany/Zoology catalog groups
18. NEET setup screen grouping
19. Biology tints
20. tests
21. lab check
22. spend
23. fixes
24. E2E (lab)
25. report

### W12 / 101: Botany 11
The Living World, Biological Classification, Plant Kingdom, Morphology, Anatomy, Cell, Cell Cycle, Photosynthesis, Respiration, Plant Growth.
Pockets 1–10: one chapter each. Then:
11. coverage
12. band repair
13. traps review
14. ambiguity
15. samples
16. fixes
17. packs
18. catalog
19. number recheck
20. fit recheck
21. dedup
22. links
23. spend
24. lab play-test
25. report

### W13 / 102: Botany 12
SRFP, Principles of Inheritance, Molecular Basis, Microbes, Organisms & Populations, Ecosystem, Biodiversity.
Pockets 1–7: one chapter each. Then:
8. genetics Q↔A specials
9. coverage
10. band repair
11. traps
12. ambiguity
13. samples
14. fixes
15. packs
16. catalog
17. number recheck
18. fit
19. dedup
20. links
21. spend
22. play-test
23. cross-chapter Botany mix check
24. regression
25. report

### W14 / 103: Zoology 11
Animal Kingdom, Structural Organisation, Biomolecules, Breathing, Body Fluids, Excretion, Locomotion, Neural Control, Chemical Coordination.
Pockets 1–9: one chapter each. Then:
10. coverage
11. bands
12. traps
13. ambiguity
14. samples
15. fixes
16. packs
17. catalog
18. numbers
19. fit
20. dedup
21. links
22. spend
23. play-test
24. regression
25. report

### W15 / 104: Zoology 12
Human Reproduction, Reproductive Health, Evolution, Human Health & Disease, Biotech Principles, Biotech Applications.
Pockets 1–6: one chapter each. Then:
7. hormone/axis specials
8. coverage
9. bands
10. traps
11. ambiguity
12. samples
13. fixes
14. packs
15. catalog
16. numbers
17. fit
18. dedup
19. links
20. spend
21. play-test
22. Botany + Zoology mix check
23. NEET Physics/Chemistry reuse check (NEET-only filters)
24. regression
25. report

### W16 / 105: NEET PERFECT
Exit: NEET Home rings are Match portals; the Stories UI is retired safely; the NEET audit is done.
1. NEET portals (Physics, Chemistry, Botany, Zoology)
2. NEET Stories rings retired in the UI only
3. shared Viewer exports kept
4. Stories backend dormant, not deleted
5. owner page Stories controls → Match
6. NEET deep links
7. NEET strong-model audit
8. audit fixes
9. NEET calibration
10. NEET leaderboards
11. NEET Daily Drop
12. NEET offline packs
13. NEET reminder copy
14. NEET-specific traps review
15. Beyond/not_in_neet filters verified
16. a11y
17. perf
18. weight
19. full NEET regression
20. fixes
21. retest
22. native checklist
23. owner demo
24. feedback fixes
25. report

### W17 / 106: English, syllabus + source plan
Exit: an English content plan, grounded and licence-clean.
1. BITSAT English syllabus map
2. RF English inventory (2,667 Qs)
3. source licence review (RF origin, Wiktionary CC-BY-SA, public domain)
4. anchor types (word, idiom, rule, phrase)
5. fact types (meaning, synonym, antonym, usage, one-word, correct form)
6. confusable-word traps
7. tile typography for English
8. levels for English
9. English subject in catalog
10. JEE English portal design
11. schema additions
12. verifier rules for English
13. ambiguity rules (synonym sets)
14. pilot design
15. bucket
16. sample plan
17. tests
18. docs
19. owner note
20. UI tint
21. setup grouping (topics, not chapters)
22. API catalog entries
23. packs plan
24. risk log
25. report

### W18 / 107: English factory + pilot
1. factory adaptation
2. vocabulary pilot
3. idioms pilot
4. grammar pilot
5. verify
6. fit
7. levels
8. traps
9. samples
10. calibration
11. fixes
12. packs
13. lab play-test
14. cost/yield
15. dedup
16. ambiguity
17. attribution fields
18. tests
19. spend
20. report
21. go/no-go for scale
22. prompt freeze
23. lane setup
24. checkpoints
25. handoff

### W19 / 108: Vocabulary + idioms
Pockets 1–14: topic batches (synonyms, antonyms, one-word substitution, idioms, phrasal verbs, spellings, analogies-verbal, …). Then:
15. coverage
16. bands
17. traps
18. ambiguity
19. samples
20. fixes
21. packs
22. catalog
23. spend
24. play-test
25. report

### W20 / 109: Grammar
Pockets 1–14: topic batches (tenses, articles, prepositions, subject–verb, voice, narration, conjunctions, modifiers, sentence correction, …). Then:
15. coverage
16. bands
17. traps
18. ambiguity
19. samples
20. fixes
21. packs
22. catalog
23. spend
24. play-test
25. report

### W21 / 110: English QA + portal live
1. strong audit
2. fixes
3. calibration
4. JEE English portal ring
5. setup by topics
6. deep links
7. offline packs
8. boards
9. Daily Drop
10. a11y
11. perf
12. regression
13. fixes
14. retest
15. owner sample
16. report-a-tile triage
17. attribution display
18. copy
19. tints
20. tutorial note
21. docs
22. spend
23. native check
24. demo
25. report

### W22 / 111: Logical Reasoning, tile design + pilot
1. BITSAT LR syllabus map
2. RF LR inventory (2,755 Qs)
3. LR tile kinds (series, analogy, coding-decoding, odd-one-out, direction, blood relation)
4. rule anchors ↔ instance facts
5. Q↔A tiles for LR
6. which LR can't fit tiles (figures) → defer to W24
7. levels for LR
8. traps for LR
9. verifier = computed checks (code-verified answers where possible)
10. pilot series
11. pilot analogies
12. pilot coding-decoding
13. fit
14. samples
15. calibration
16. packs
17. lab play-test
18. cost/yield
19. tests
20. spend
21. catalog
22. tint
23. go/no-go
24. lane
25. report

### W23 / 112: LR sets
Pockets 1–14: topic batches. Then:
15. code verification of every computed answer
16. coverage
17. bands
18. traps
19. ambiguity
20. samples
21. fixes
22. packs
23. catalog
24. spend
25. report

### W24 / 113: Series + pattern tiles
1. number-series renderer
2. letter-series renderer
3. tiny SVG pattern tiles (non-verbal, code-drawn)
4. pattern validator
5. mirror/water images
6. figure counting
7. cube/dice basics
8. calendar/clock
9. code-verified answers
10. fit
11. levels
12. traps
13. samples
14. fixes
15. packs
16. weight check
17. perf
18. a11y alt text
19. tests
20. play-test
21. catalog
22. spend
23. regression
24. docs
25. report

### W25 / 114: LR QA + portal live
1. audit
2. fixes
3. calibration
4. JEE LR portal ring
5. setup by topics
6. deep links
7. offline
8. boards
9. Daily Drop
10. a11y
11. perf
12. regression
13. fixes
14. retest
15. owner sample
16. triage
17. copy
18. tints
19. tutorial
20. docs
21. spend
22. native check
23. demo
24. feedback
25. report

### W26 / 115: Public API
1. API keys (create, revoke, scopes)
2. key storage hashed
3. rate limits per key
4. usage metering
5. CORS per key
6. content licence + attribution fields in responses
7. versioning policy
8. deprecation headers
9. docs portal pages
10. examples
11. web embed player route
12. iframe postMessage events
13. embed theming
14. embed security (origin checks)
15. sandbox keys
16. abuse tests
17. load tests
18. monitoring
19. owner key console
20. billing hooks (off by default)
21. tests
22. E2E
23. fixes
24. docs
25. report

### W27 / 116: SDK
1. engine package build (0 deps)
2. typings
3. headless reference player
4. React (web) reference UI
5. RN reference UI
6. Python validator package
7. parity CI
8. content client
9. pack loader
10. examples
11. README
12. licence
13. versioning
14. changelog
15. size budget
16. tree-shaking
17. tests
18. sample app
19. embed guide
20. migration guide
21. security notes
22. owner review
23. fixes
24. docs
25. report

### W28 / 117: Performance, weight, offline final
1. cold start with Match
2. board fps on low-end devices
3. memory
4. battery
5. pack sizes
6. delta packs final
7. offline sessions final
8. storage limits
9. image/audio weight
10. bundle split
11. lazy routes
12. cache policy
13. network retries
14. API latency
15. DB indexes
16. sessions TTL
17. backup size
18. disk impact
19. perf tests
20. regression
21. fixes
22. retest
23. docs
24. budget
25. report

### W29 / 118: Abuse + full regression
1. replay checks
2. reward caps
3. guest caps
4. forged sessions
5. key abuse
6. embed abuse
7. rate limits
8. privacy
9. data retention
10. backups/restore drill
11. full backend suite
12. full UI regression (every feature)
13. native checklist
14. fixes
15. retest
16. load
17. chaos (API down, slow)
18. offline chaos
19. content gates final
20. countgates
21. disk/lanes
22. docs
23. owner sign-off list
24. fixes
25. report

### W30 / 119: Launch readiness
1. store screenshots for Match
2. store text
3. privacy/legal updates
4. tutorial final
5. copy final
6. owner demo
7. feedback fixes
8. production flags
9. WITCARDS_ENV and production config
10. deploy checklist
11. post-launch monitoring
12. report-a-tile triage live
13. calibration jobs live
14. Daily Drop schedule
15. backups live
16. API docs live
17. SDK release notes
18. final audit summary
19. spend summary
20. handoff docs
21. roadmap next
22. sign-off
23. publish checklist for the owner
24. final E2E
25. final report
