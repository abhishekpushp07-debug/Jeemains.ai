# J. The full regression run, the starting point (10 Dec 2026)

`tests/regress_all.sh`: every earlier check, one after another (browser checks never side by side), at 390 x 844 and 340 x 720. Nothing real is written: each browser check answers the website inside the browser.

**140 groups: 138 passed at once, 2 passed when run again on their own, 0 still failing.**

## Groups that failed in the full run

| Group | Full run | Run again | Reason found |
| --- | --- | --- | --- |
| stories owner page cards 390+340 (Stories Phase 2) | exit 1  | exit 0 RESULT: 19 passed, 0 failed: [] (run again twice on its own: 19/19, 19/19) | The owner's Stories page did not finish loading within the check's 30 s (15:36:48 to 15:37:19). Right after: the page answers in 0.12 s through the preview's address and its three pictures in 0.13 s; the server did not restart and wrote no error. A slow moment of the preview's network, not the page. Passed twice when run again on its own (19/19, 19/19). |
| t1_solution_edge 390 | exit 0 RESULT 60/61 passed at 390px; failed: ['bonus: ran without exception'] | exit 0 RESULT 67/67 passed at 390px; failed: [] (run again twice on its own: 67/67, 67/67) | Its bonus part opened a made-up paper (`fx-t1e-bonus`) and the screen never asked for it (the check's request list is empty): the page did not load in 60 s, the same slow moment as above, not the bonus rule. Passed twice when run again on its own (67/67, 67/67: the bonus part's six checks ran too). |

## Every group

| # | Group | Exit | Result line |
| ---: | --- | :-: | --- |
| 1 | node solution_state | 0 | 34 passed, 0 failed |
| 2 | backend partner app (feed + panel + shared students, 10 Dec) | 0 | 16 passed, 4 warnings in 3.05s |
| 3 | node ready_clock | 0 | 16 passed, 0 failed |
| 4 | node my_tests_kinds | 0 | 28 passed, 0 failed |
| 5 | backend matched+tags+namune+shots | 0 | 111 passed, 4 warnings in 7.07s |
| 6 | preview_shots 390+340 | 0 | 39 passed, 0 failed |
| 7 | backend shared cache (speed S5) | 0 | 24 passed, 20 warnings in 4.52s |
| 8 | backend stories config (stories P1 + 2.0 editions) | 0 | 76 passed, 4 warnings in 5.78s |
| 9 | dream backfill (speed S3 fix) | 0 | 9 passed, 0 failed: [] |
| 10 | home warm-up 390 (speed S3/S4) | 0 | 20 passed, 0 failed: [] |
| 11 | home warm-up 340 (speed S3/S4) | 0 | 20 passed, 0 failed: [] |
| 12 | stories viewer 390 (stories P2) | 0 | 17 passed, 0 failed: [] |
| 13 | stories viewer 340 (stories P2) | 0 | 17 passed, 0 failed: [] |
| 14 | stories slides 390 (stories P3) | 0 | 89 passed, 0 failed: [] |
| 15 | stories slides 340 (stories P3) | 0 | 89 passed, 0 failed: [] |
| 16 | stories buttons 390 (Stories 2.0 P3) | 0 | 16 passed, 0 failed: [] |
| 17 | stories buttons 340 (Stories 2.0 P3) | 0 | 16 passed, 0 failed: [] |
| 18 | stories owner cards 390 (Stories Phase 2) | 0 | 9 passed, 0 failed |
| 19 | stories owner cards 340 (Stories Phase 2) | 0 | 9 passed, 0 failed |
| 20 | stories owner page cards 390+340 (Stories Phase 2) | 1 |  |
| 21 | stories owner page pictures 390+340 (Stories Phase 2) | 0 | RESULT: 21 passed, 0 failed: [] |
| 22 | stories mocks on 390 (Stories Phase 2) | 0 | 10 passed, 0 failed: [] |
| 23 | stories mocks on 340 (Stories Phase 2) | 0 | 10 passed, 0 failed: [] |
| 24 | stories taps counted 390 (Stories Phase 2) | 0 | 7 passed, 0 failed: [] |
| 25 | stories taps counted 340 (Stories Phase 2) | 0 | 7 passed, 0 failed: [] |
| 26 | stories jewel-box 390 (Stories 2.0 P4) | 0 | 85 passed, 0 failed: [] |
| 27 | stories jewel-box 340 (Stories 2.0 P4) | 0 | 85 passed, 0 failed: [] |
| 28 | stories coming soon 390 (Stories 2.0 P5) | 0 | 89 passed, 0 failed: [] |
| 29 | stories coming soon 340 (Stories 2.0 P5) | 0 | 89 passed, 0 failed: [] |
| 30 | stories card width 390 (iteration 199) | 0 | RESULT cardwidth normal 390: 1 passed, 0 failed: [] |
| 31 | stories card width 340 (iteration 199) | 0 | RESULT cardwidth normal 340: 1 passed, 0 failed: [] |
| 32 | stories browser Back 390 (iteration 199) | 0 | RESULT back: 4 passed, 0 failed: [] |
| 33 | rank story visit 390 (iteration 194 #3) | 0 | 9 passed, 0 failed: [] |
| 34 | rank story visit 340 (iteration 194 #3) | 0 | 9 passed, 0 failed: [] |
| 35 | t1_iter194 rank return 390 | 0 |  |
| 36 | t1_iter194 soon layout 340x667 | 0 | RESULT 340x667 rm=False: 8 passed, 0 failed: [] |
| 37 | t1_iter195 rank answer kept 390 | 0 | RESULT 390: 6 passed, 0 failed: [] |
| 38 | t1_iter195 rank answer kept 340 | 0 | RESULT 340: 6 passed, 0 failed: [] |
| 39 | t1_iter195 rank return in-app 390 | 0 | RESULT 390: 22 passed, 0 failed: [] |
| 40 | t1_iter195 rank return in-app 340 | 0 | RESULT 340: 22 passed, 0 failed: [] |
| 41 | t1_iter195 late data hero 390 | 0 | RESULT hero 390 delay=3.5: 8 passed, 0 failed: [] |
| 42 | t1_iter195 late data rank 340 | 0 | RESULT rank 340 delay=6.0: 7 passed, 0 failed: [] |
| 43 | t1_iter195 soon box 340x667 | 0 | RESULT 340x667 rm=False: 32 passed, 0 failed: [] |
| 44 | t1_iter195 soon box 390x844 | 0 | RESULT 390x844 rm=False: 32 passed, 0 failed: [] |
| 45 | t1_iter194 soon layout 390x667 | 0 | RESULT 390x667 rm=False: 8 passed, 0 failed: [] |
| 46 | t1_iter194 soon dates 390 | 0 | RESULT dates 390: 7 passed, 0 failed: [] |
| 47 | t1_iter194 late data 390 | 0 | RESULT slow 390: 3 passed, 0 failed: [] |
| 48 | stories rail 390 (stories P4) | 0 | 21 passed, 0 failed: [] |
| 49 | stories rail 340 (stories P4) | 0 | 21 passed, 0 failed: [] |
| 50 | stories ring 390 (SR1) | 0 | 16 passed, 0 failed: [] |
| 51 | stories ring 340 (SR1) | 0 | 16 passed, 0 failed: [] |
| 52 | stories editions 390 (Stories 2.0 P1) | 0 | 16 passed, 0 failed: [] |
| 53 | stories editions 340 (Stories 2.0 P1) | 0 | 16 passed, 0 failed: [] |
| 54 | stories seen before the first answer 390 (wrong phone clock) | 0 | 7 passed, 0 failed: [] |
| 55 | stories seen before the first answer 340 (wrong phone clock) | 0 | 7 passed, 0 failed: [] |
| 56 | rank opens on a tool + exam 390 (Stories 2.0 P2) | 0 | 31 passed, 0 failed: [] |
| 57 | rank opens on a tool + exam 340 (Stories 2.0 P2) | 0 | 31 passed, 0 failed: [] |
| 58 | arena direct play desktop (RF1-RF3) | 0 | 11 passed, 0 failed: [] |
| 59 | arena direct play iphone (RF1-RF3) | 0 | 8 passed, 0 failed: [] |
| 60 | arena direct play android (RF1-RF3) | 0 | 9 passed, 0 failed: [] |
| 61 | arena guard desktop (iteration 193 note) | 0 | RESULT desktop guard: 17 passed, 0 failed: [] |
| 62 | backend rf guests (Rapid Fire bina sign-in P1) | 0 | 4 passed, 4 warnings in 1.57s |
| 63 | backend contacts + CEO + legal (Contacts A1-A4) | 0 | 27 passed, 4 warnings in 2.61s |
| 64 | backend CEO v2 rapid fire + surface label (10 Dec) | 0 | 47 passed, 2 warnings in 7.49s |
| 65 | pdf agreement website vs app (TEST B, 10 Dec) | 0 | 8 passed, 0 failed |
| 66 | backend rf guests live (iteration 195) | 0 | 29 passed in 13.00s |
| 67 | backend rf website (silent login, website contract v2) | 0 | 11 passed, 2 warnings in 1.66s |
| 68 | backend rf numbers (Rapid Fire Phase 3: guests and players) | 0 | 7 passed, 2 warnings in 0.54s |
| 69 | backend contacts A1 (Dost dhundo: yes, batch, friends, stop) | 0 | 12 passed, 2 warnings in 0.63s |
| 70 | rf numbers owner page 390 (Rapid Fire Phase 3) | 0 | 16 passed, 0 failed at 390 |
| 71 | rf numbers owner page 340 (Rapid Fire Phase 3) | 0 | 16 passed, 0 failed at 340 |
| 72 | rf website 390 (silent login: one bounce, website sign-out -> guest in 30 s) | 0 | 23/23 passed at 390px |
| 73 | rf website 340 (silent login: one bounce, website sign-out -> guest in 30 s) | 0 | 23/23 passed at 340px |
| 74 | rf website desktop 1280 | 0 | 23/23 passed at 1280px |
| 75 | backend rf website edges, public URL (iteration 195 #2) | 0 | 29 passed in 6.13s |
| 76 | rf website edges: guest 340 (iteration 195 #2) | 0 | RESULT guest 340: 17 pass, 0 fail [] |
| 77 | rf website edges: no test pass 340 | 0 | RESULT nocookie 340: 6 pass, 0 fail [] |
| 78 | rf website edges: student + arena account 390 | 0 | RESULT student 390: 12 pass, 0 fail [] |
| 79 | rf website edges: website sign-out 340 | 0 | RESULT webout 340: 7 pass, 0 fail [] |
| 80 | rf website edges: phone app untouched 390 | 0 | RESULT phone 390: 6 pass, 0 fail [] |
| 81 | rf website edges: arena name and sign-out note 340 | 0 | RESULT name 340: 4 pass, 0 fail [] |
| 82 | rf guest app 390 (Quiz key, Guest N, students-only doors) | 0 | 32/32 passed at 390px |
| 83 | rf guest arena 390 (browser opens as Guest N) | 0 | 20/20 passed at 390px |
| 84 | rf guest app 340 (Quiz key, Guest N, students-only doors) | 0 | 32/32 passed at 340px |
| 85 | rf guest arena 340 (browser opens as Guest N) | 0 | 20/20 passed at 340px |
| 86 | rf guest arena desktop 1280 | 0 | 20/20 passed at 1280px |
| 87 | t1 rf guest doors 390 (iteration 195) | 0 | RESULT 27 passed, 0 failed: [] |
| 88 | t1 rf guest doors 340 (iteration 195) | 0 | RESULT 27 passed, 0 failed: [] |
| 89 | t1 rf guest games 390 (iteration 195) | 0 | RESULT 20 passed, 0 failed: [] |
| 90 | t1 rf guest games 340 (iteration 195) | 0 | RESULT 20 passed, 0 failed: [] |
| 91 | arena gate 390 (iteration 194: typed paths, unknown path, route list) | 0 | RESULT 43 pass / 0 fail |
| 92 | app untouched by arena gate 390 | 0 | RESULT 13 pass / 0 fail |
| 93 | arena gate 340 (iteration 194: typed paths, unknown path, route list) | 0 | RESULT 43 pass / 0 fail |
| 94 | app untouched by arena gate 340 | 0 | RESULT 13 pass / 0 fail |
| 95 | t1_stories_iter192 390 (stories, independent) | 0 | RESULT 390: 57 passed, 0 failed: [] |
| 96 | t1_stories_iter192 340 (stories, independent) | 0 | RESULT 340: 57 passed, 0 failed: [] |
| 97 | t1_my_tests_saved_kind | 0 | RESULT: OK |
| 98 | matched_bank_look 390+340 | 0 | 15 passed, 0 failed |
| 99 | aits analysis button 390 (9 Dec: steady, Shine layer) | 0 | 7 passed, 0 failed at 390x844 |
| 100 | aits analysis button 340 (9 Dec) | 0 | 7 passed, 0 failed at 340x720 |
| 101 | player fit 390 (9 Dec: Previous, options two a row) | 0 | 12 passed, 0 failed at 390x844 |
| 102 | player fit 340 (9 Dec) | 0 | 11 passed, 0 failed at 340x720 |
| 103 | quiz glass card 390 (9 Dec: sign-in Quiz) | 0 | 6 passed, 0 failed at 390x844 |
| 104 | quiz glass card 340 (9 Dec) | 0 | 6 passed, 0 failed at 340x667 |
| 105 | glass+pairs entry 340 (iteration 196) | 0 | 16 passed, 0 failed (entry 340x720) |
| 106 | glass+pairs aits 884 (iteration 196: foldable) | 0 | 9 passed, 0 failed (aits 884x1000) |
| 107 | glass+pairs paper 390 (iteration 196) | 0 | 14 passed, 0 failed (paper 390x844) |
| 108 | glass+pairs paper 340 (iteration 196) | 0 | 14 passed, 0 failed (paper 340x844) |
| 109 | contacts card 390 (Contacts A3) | 0 | 29 passed, 0 failed at 390 |
| 110 | contacts card 340 (Contacts A3) | 0 | 29 passed, 0 failed at 340 |
| 111 | contacts extra (iteration 197) | 0 | 16 passed, 0 failed |
| 112 | home glass 390 (9 Dec) | 0 | 9 passed, 0 failed at 390x844 |
| 113 | home glass 340 (9 Dec) | 0 | 9 passed, 0 failed at 340x720 |
| 114 | home glass 884 (9 Dec: foldable) | 0 | 9 passed, 0 failed at 884x1000 |
| 115 | matched_v7 390 (pockets 1-3) | 0 | 26 passed, 0 failed  (width 390, pockets 1-3) |
| 116 | my_tests_counts 390 | 0 | 21 passed, 0 failed  (width 390) |
| 117 | t1_matched_edges 390 | 0 | 19 passed, 0 failed  (width 390) |
| 118 | t1_my_tests_edges 390 | 0 | 17 passed, 0 failed  (width 390) |
| 119 | matched_v7 340 (pockets 1-3) | 0 | 26 passed, 0 failed  (width 340, pockets 1-3) |
| 120 | my_tests_counts 340 | 0 | 21 passed, 0 failed  (width 340) |
| 121 | t1_matched_edges 340 | 0 | 19 passed, 0 failed  (width 340) |
| 122 | t1_my_tests_edges 340 | 0 | 17 passed, 0 failed  (width 340) |
| 123 | solution_stage_a 390 | 0 | 41 passed, 0 failed |
| 124 | solution_stage_b 390 | 0 | 104 passed, 0 failed  (width 390) |
| 125 | solution_result 390 | 0 | 13 passed, 0 failed |
| 126 | t1_solution_edge 390 | 0 | RESULT 60/61 passed at 390px; failed: ['bonus: ran without exception'] |
| 127 | t1_solution_choice 390 | 0 | 41 passed, 0 failed  (width 390) |
| 128 | get_ready_30 390 | 0 | 24 passed, 0 failed  (width 390) |
| 129 | t1_get_ready_edge 390 | 0 | 17 passed, 0 failed  (width 390) |
| 130 | hc_cw 390 | 0 | 48 passed, 0 failed  (width 390) |
| 131 | t1_hc_cw_edge 390 | 0 | 32 passed, 0 failed  (width 390) |
| 132 | solution_stage_a 340 | 0 | 41 passed, 0 failed |
| 133 | solution_stage_b 340 | 0 | 104 passed, 0 failed  (width 340) |
| 134 | solution_result 340 | 0 | 13 passed, 0 failed |
| 135 | t1_solution_edge 340 | 0 | RESULT 67/67 passed at 340px; failed: [] |
| 136 | t1_solution_choice 340 | 0 | 41 passed, 0 failed  (width 340) |
| 137 | get_ready_30 340 | 0 | 24 passed, 0 failed  (width 340) |
| 138 | t1_get_ready_edge 340 | 0 | 17 passed, 0 failed  (width 340) |
| 139 | hc_cw 340 | 0 | 48 passed, 0 failed  (width 340) |
| 140 | t1_hc_cw_edge 340 | 0 | 32 passed, 0 failed  (width 340) |
