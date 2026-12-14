# Preview fixture audit (TEST students only; written by seed_preview_g5.py)

| when (UTC) | student | before | after |
|---|---|---|---|
| 2026-12-13 07:36 | TEST G5 Student 9000054054 | 6 done, in progress none | 6 done, in progress ['22d4518b TEST NEET UG Full Mock (fixtur'] |
| 2026-12-13 07:36 | TEST student 6000000933 | 122 done, in progress none | 122 done, in progress ['74d89ee7 TEST NEET UG Full Mock (fixtur'] |

**Who used up 6000000933's in-progress paper (iteration_20, 13 Dec):** its 122 completed attempts by start key: E1 / testing-agent checks (start_key tscheck-*): 94; older testing-agent runs (uuid start keys): 17; fixture seeds (g5fx- / g6fx-): 7; Phase 35/36 measure scripts (p35m- / p36c-): 4.
Starting a paper resumes an attempt already in progress, so every E1 run (3 papers: TEST PYQ 2025, TEST mock, a key-fix paper) submitted it. Fixed: those E1 checks and tests/test_iter389 / test_iter390 use a fresh disposable TEST student each run. The 180-minute timer is the other way it ends (by design): re-run the seed before a check.

| 2026-12-13 10:42 | TEST G5 Student 9000054054 | 6 done, in progress ['22d4518b TEST NEET UG Full Mock (fixtur'] | 6 done, in progress ['22d4518b TEST NEET UG Full Mock (fixtur'] |
| 2026-12-13 10:42 | TEST student 6000000933 | 123 done, in progress none | 123 done, in progress ['02ee1fab TEST NEET UG Full Mock (fixtur'] |
| 2026-12-14 09:57 | TEST G5 Student 9000054054 | 7 done, in progress none | 7 done, in progress ['48ade682 TEST NEET UG Full Mock (fixtur'] |
| 2026-12-14 09:57 | TEST student 6000000933 | 125 done, in progress none | 125 done, in progress ['1500e7bb TEST NEET UG Full Mock (fixtur'] |
