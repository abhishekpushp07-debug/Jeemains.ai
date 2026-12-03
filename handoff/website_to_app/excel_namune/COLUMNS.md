# Excel namune: columns aur website ki apni jaanch

Yeh file `backend/tests/sync_pack305.py` ne website ke code ki column list se banayi hai. Har namuna website ke usi reader se jaancha gaya
jo Owner ka "dry run" chalata hai. Column ka naam bilkul aisa hi likhiye (bade-chhote akshar aur extra space se farak nahi padta).

## Website ki jaanch (dry run) ka nateeja

| File | Theek? | Website ne kya kaha |
| --- | --- | --- |
| `Source_A_namuna.xlsx` | haan | paused False; rows 1, ok 1, review 0, rejected 0; extra sheets skipped: Padhiye |
| `Source_B_namuna.xlsx` | haan | paused False; rows 1, ok 1, review 0, rejected 0; extra sheets skipped: Padhiye |
| `Badle_150_namuna.xlsx` | haan | 1 row ready (M01-Q51, level medium); problems: - |
| `High_chance_tags_namuna.xlsx` | haan | 2 rows ready by id: #1 tag "NAMUNA torque about a point" score 55; #2 tag "" score None |
| `Shift_level_namuna.xlsx` | haan | sheet "Levels"; Q1 score 45 -> medium; Q2 score 37 -> easy; Q3 score 62 -> extremely_hard |

## 1. Source A (`Source_A_namuna.xlsx`) — sheet "Question Tags"

Zaroori (*): AITS ID, Answer format, Concept depth /100, Execution load /100, Interpretation /100, Mock, Printed answer, Question, Reasoning load /100, Recall demand /100, Subject, Trap risk /100

| Column | Field | Kis tarah ka |
| --- | --- | --- |
| AITS ID * | `aits_id` | text |
| Mock * | `mock` | int |
| Question * | `q` | int |
| Subject * | `subject` | subject |
| Primary chapter | `path1_chapter` | text |
| Primary topic | `path1_topic` | text |
| Primary subtopic | `path1_subtopic` | text |
| Secondary chapter | `path2_chapter` | text |
| Secondary topic | `path2_topic` | text |
| Secondary subtopic | `path2_subtopic` | text |
| Third chapter | `path3_chapter` | text |
| Third topic | `path3_topic` | text |
| Third subtopic | `path3_subtopic` | text |
| Difficulty /100 | `a_level` | score |
| Difficulty band | `a_band` | text |
| Answer format * | `format` | format |
| Question style | `style` | text |
| Supplied visual type | `visual_type` | text |
| Estimated seconds | `expected_seconds` | int |
| Time evidence | `time_evidence` | text |
| Shortcut evidence | `shortcut_evidence` | text |
| Distinct chapters | `distinct_chapters` | int |
| Chapter frequency flag | `chapter_frequency_flag` | text |
| Historic share of subject | `historic_share` | num |
| Historical archive chapter | `historical_chapter` | text |
| 2025 items out of 475 | `items_2025` | int |
| 2026 items out of 475 | `items_2026` | int |
| 2027 syllabus screen | `syllabus_2027` | text |
| Internal repeat category | `internal_repeat_category` | text |
| Nearest AITS ID | `nearest_aits_id` | text |
| Strong neighbour count | `strong_neighbours` | int |
| Source volume | `source_volume` | text |
| Original question page | `question_page` | int |
| Original key page | `key_page` | int |
| Original solution page | `solution_page` | int |
| Atlas page | `atlas_page` | int |
| Printed answer * | `printed_answer` | answer |
| Original AITS chapter label | `original_chapter_label` | text |
| Concept depth /100 * | `concept_depth` | score |
| Reasoning load /100 * | `reasoning_load` | score |
| Execution load /100 * | `execution_load` | score |
| Recall demand /100 * | `recall_demand` | score |
| Interpretation /100 * | `interpretation` | score |
| Trap risk /100 * | `trap_risk` | score |
| Numerical emphasis /100 | `numerical_emphasis` | score |
| Graph presence /100 | `graph_presence` | score |
| Visual presence /100 | `visual_presence` | score |
| Graph reasoning /100 | `graph_reasoning` | score |
| Directness /100 | `directness` | score |
| Time demand /100 | `time_demand` | score |
| Shortcut value /100 | `shortcut_value` | score |
| Chapter integration /100 | `chapter_integration` | score |
| Historical chapter significance /100 | `historical_chapter_significance` | score |
| Internal repeat strength /100 | `internal_repeat_strength` | score |
| Precision and constraints /100 | `precision_and_constraints` | score |
| Numerical entry /100 | `numerical_entry` | score |
| Taxonomy evidence /100 | `taxonomy_evidence` | score |
| Printed key alignment /100 | `printed_key_alignment` | score |
| Search evidence completeness /100 | `search_evidence_completeness` | score |

Sheet "Search Evidence" (zaroori: AITS ID). Har "Question Tags" row ki ek hi evidence row, AITS ID se judi:

| Column | Field | Kis tarah ka |
| --- | --- | --- |
| AITS ID * | `aits_id` | text |
| Subject | `evidence_subject` | subject |
| Taxonomy path / question family | `family` | text |
| What the item asks | `asked_target` | text |
| Key givens and constraints | `givens` | text |
| Decisive concept | `decisive_concept` | text |
| Ordered solution route | `solution_route` | text |
| Source decisive insight | `decisive_insight` | text |
| Decisive step detail | `decisive_step` | text |
| Worked-step evidence | `worked_steps` | text |
| Traps or distractors | `traps` | text |
| Shortcut or strategy | `shortcut` | text |
| Source stem transcription | `stem` | text |
| Option A | `option_a` | text |
| Option B | `option_b` | text |
| Option C | `option_c` | text |
| Option D | `option_d` | text |
| Printed answer | `evidence_answer` | text |
| Number-normalized retrieval text | `retrieval_text` | text |
| Full worked-solution text | `solution_text` | text |
| Supplied visual type | `evidence_visual_type` | text |
| Visual / notation review | `visual_review` | text |
| Best internal candidate | `internal_candidate` | text |
| Candidate comparison evidence | `candidate_evidence` | text |
| How the source visual is used | `visual_use` | text |
| Graph representation | `graph_representation` | text |
| Difficulty calibration evidence (when reviewed) | `calibration_evidence` | text |

## 2. Source B (`Source_B_namuna.xlsx`) — sheet "Cards"

Zaroori (*): Answer key, Mock, Q, Subject, Type

| Column | Field | Kis tarah ka |
| --- | --- | --- |
| Mock * | `mock` | int |
| Q * | `q` | int |
| Subject * | `subject` | subject |
| Type * | `format` | format |
| Class | `class_level` | text |
| Style | `b_style` | text |
| Skill | `b_skill` | text |
| Chapter | `path1_chapter` | text |
| Topic | `path1_topic` | text |
| Subtopic | `path1_subtopic` | text |
| Chapter 2 | `path2_chapter` | text |
| Topic 2 | `path2_topic` | text |
| Subtopic 2 | `path2_subtopic` | text |
| Chapter 3 | `path3_chapter` | text |
| Topic 3 | `path3_topic` | text |
| Subtopic 3 | `path3_subtopic` | text |
| 12 Level /100 | `b_level` | score |
| Level band | `b_band` | text |
| 13 Theoretical - Numerical | `b_theoretical_numerical` | score |
| 14 Graph involved | `b_graph_involved` | score |
| 15 Concept complexity | `b_concept_complexity` | score |
| 16 Time demand | `b_time_demand` | score |
| 17 Shortcut available | `b_shortcut_available` | score |
| 18 Chapter significance | `b_chapter_significance` | score |
| 19 Repetition in JEE Main PYQs | `b_pyq_repetition` | score |
| Judge's estimate for the template (input to tag 20) | `b_judge_estimate` | score |
| 20 JEE Main 2027 match potential | `b_match_potential_2027` | score |
| 21 Calculation load | `b_calculation_load` | score |
| 22 Trap / silly-mistake risk | `b_trap_risk` | score |
| 23 NCERT alignment | `b_ncert_alignment` | score |
| 24 Multi-concept mixing | `b_multi_concept` | score |
| 25 Formula / memory dependence | `b_formula_memory` | score |
| 26 Figure / diagram dependence | `b_figure_dependence` | score |
| 27 Same topic in the 50 mocks (count) | `b_same_topic_count` | int |
| 27 Same chapter in the 50 mocks (count) | `b_same_chapter_count` | int |
| Concept gist | `concept_gist` | text |
| Answer key * | `printed_answer` | answer |
| Book | `b_book` | text |
| Question page | `question_page` | int |
| Solution page | `solution_page` | int |
| Hit in JEE Main 2027? (Y / N) | `b_hit` | text |
| Matched real question (date, shift, Q no.) | `b_hit_question` | text |

## 3. Badle hue 150 sawaal (`Badle_150_namuna.xlsx`)

Wahi AITS card workbook: Source A ("Question Tags" + "Search Evidence") ya Source B ("Cards"). Sirf badle hue pate (Mock, Q) ki rows,
300 tak. Ek bhi galat row ho to koi row nahi lagti (sab ya kuch nahi). Namuna Source B roop mein hai.

## 4. High chance tags (`High_chance_tags_namuna.xlsx`) — pehli sheet

| Column | Zaroori | Kya |
| --- | --- | --- |
| id | haan (ya number) | sawaal ka pakka id; Super Admin › High chance › "Sheet download (id ke saath)" se aata hai. Sheet id se lagti hai, number se nahi |
| number (ya q, q no, question no, no) | id na ho to | list mein sawaal ka number; list badalne par khisak sakta hai, isliye sirf number wali sheet par chetavni |
| chapter (ya chapter name) | haan | 120 akshar tak |
| tag | nahi | 120 akshar tak; app ko `concept` naam se, 40 akshar tak |
| score (ya difficulty) | column haan, cell khaali chal sakta | 0–100 poora number; level isi se (0–37 Easy, 38–50 Medium, 51–59 Hard, 60+ Extremely hard) |

Chhodi jaane wali rows (ginti dry run mein): jiska chapter, tag aur score teeno khaali hon; jiska sawaal list se hat chuka ho.

## 5. 2027 Jan Attempt / NTA level sheet (`Shift_level_namuna.xlsx`)

Sheet "Question Tags" ya "Cards" ho to woh, warna pehli sheet. Ek row = paper ka ek sawaal (printed number se).

| Column | Zaroori | Kya |
| --- | --- | --- |
| Question (ya Q, Q no, Question number, Number, No) | haan | sawaal ka number; ek hi aisa column |
| Subject | nahi | likha ho to sawaal ke subject se milna chahiye, warna us sawaal ka level nahi lagta |
| Difficulty /100 | ek score chahiye | 0–100 |
| 12 Level /100 | ek score chahiye | 0–100 (Difficulty /100 na ho to) |
| Concept depth /100 | chhe ke chhe, ya ek bhi nahi | 0–100; chhe hon to score website ka formula banata hai |
| Reasoning load /100 | chhe ke chhe, ya ek bhi nahi | 0–100; chhe hon to score website ka formula banata hai |
| Execution load /100 | chhe ke chhe, ya ek bhi nahi | 0–100; chhe hon to score website ka formula banata hai |
| Recall demand /100 | chhe ke chhe, ya ek bhi nahi | 0–100; chhe hon to score website ka formula banata hai |
| Interpretation /100 | chhe ke chhe, ya ek bhi nahi | 0–100; chhe hon to score website ka formula banata hai |
| Trap risk /100 | chhe ke chhe, ya ek bhi nahi | 0–100; chhe hon to score website ka formula banata hai |

Formula (chhe score): floor((25·C + 24·R + 21·E + 10·F + 10·I + 10·T + 50) / 100). Band ka likha naam kabhi nahi padha jaata; level hamesha score se.
