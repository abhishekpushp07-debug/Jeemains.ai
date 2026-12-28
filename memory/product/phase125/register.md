# Phase 125 register: NEET UG 2025 state quota ki official files

Har official URL teen tareeke se try hua: pod → server crawl tool → Wayback (exact URL). Har mili file ka SHA-256, bytes, pages, aur 2025 cycle (file ke andar ke text se) `register.json` me hai. Originals private Object Storage (`research-cache/state-quota-2025/<STATE>/`) me hain; repo me sirf yeh register hai. Aggregator ke numbers kabhi student ko nahi dikhte.

| State | Mili (fetched) | Ruki (failed / OCR) | Reject / duplicate | Kya bacha hai: owner kya dhoondhe |
|---|---|---|---|---|
| Bihar (BCECEB) | 7 PDF (allotment, cutoff, notice) + 1 page | 0 | 1 | bceceboard.bihar.gov.in → UGMAC25 → R1+R2 SOCRANK / TOCRANK / SVR mil gaye; Round 3 / Mop-up 'OCRANK' PDF bacha. |
| Gujarat (ACPUGMEC) | 0 PDF (-) + 1 page | 8 | 1 | medadmgujarat.org → UG 2025 → 'Round 1..6 Last Merit Rank (MOP-wise)' PDF (r1_last_merit_mopwise.pdf …) aur 'Institute-wise admission' PDF. ncode.in host pod/crawl dono se nahi khula. |
| Karnataka (KEA) | 1 PDF (notice) + 1 page | 9 | 4 | cetonline.karnataka.gov.in → UGNEET 2025 → 'UGNEET-2025 Medical Round 1/2/3 Cut-off ranks' (English) ya 'Final Seat Allotment List' PDFs. Pod se KEA timeout hota hai; owner ki upload chahiye. |
| Kerala (CEE) | 10 PDF (allotment, cutoff, rank_list) + 1 page | 0 | 0 | cee.kerala.gov.in/keam2025 → 'MBBS Last Rank (Phase 1/2/3)' mil gaye; Phase 4 / stray ka 'Last Rank' PDF bacha. |
| Maharashtra (CET Cell / DMER) | 15 PDF (allotment, notice, rank_list, seat_matrix) + 2 page | 0 | 4 | cetcell.mahacet.org / medical2025.mahacet.org → 'NEET UG 2025 State Quota CAP Round 1–4 Selection List + Cut-off' PDFs (R1 SellList + merit mil gaye; R2–R4 bache). |
| Madhya Pradesh (DME) | 6 PDF (allotment, cutoff) + 1 page | 0 | 2 | dme.mponline.gov.in → DME UG Counselling 2025 → 'Round 1 Allotment Result' aur 'Opening/Closing rank' PDF (Final result PDF mil gaya hai; cut-off list nahi). |
| Punjab (BFUHS) | 0 PDF (-) + 1 page | 0 | 0 | bfuhs.ac.in → MBBS/BDS 2025 → 'Round 1 Result / Cut-off (state quota)' PDF. Sirf home page mila. |
| Rajasthan | 0 PDF (-) + 1 page | 0 | 3 | rajmedical.org / medicaleducation.rajasthan.gov.in → 'NEET UG 2025 State Quota Round 1 Allotment / Cut-off' PDF. Abhi kuch nahi mila. |
| Tamil Nadu (Selection Committee) | 8 PDF (allotment, rank_list) + 1 page | 0 | 0 | tnmedicalselection.net → 2025-26 → 'Government Quota Round 1/2/3 Allotment (MBBS/BDS)' PDFs mil gaye; 'Cut-off marks / rank (category-wise)' PDF bacha. |
| Uttar Pradesh (DGME) | 0 PDF (-) | 4 | 5 | upneet.gov.in → UG 2025 → 'Round 1 Seat Allotment Result / Cut-off (MBBS/BDS)' PDF. Abhi sirf web pages mile, aur unme 2026 cycle dikhta hai. |
| West Bengal (WBMCC) | 3 PDF (allotment) + 5 page | 0 | 3 | wbmcc.nic.in → UG Medical Archive 2025 → 'State Quota Round 1/2/3 Provisional Allotment Result' PDF (3 rounds mil gaye; 'Mop-up / Stray' bacha). |
| non-official | 0 PDF (-) | 0 | 2 | - |

## Har file

| State | Outcome | Doc | Round | Pages | Rank printed | SHA-256 (12) | URL / reason |
|---|---|---|---|---|---|---|---|
| BR | fetched | index_page | round-4 | - | - | 8eba050c3f5b | https://bceceboard.bihar.gov.in/Board_RTI.php |
| BR | fetched | notice | round-1 | 2 | - | ea1923faf096 | https://bceceboard.bihar.gov.in/pdf_Adv/ADV_UGMAC25_08.pdf |
| BR | fetched | allotment | - | 5 | AIR, marks | d175d63785cb | https://bceceboard.bihar.gov.in/pdf_Result/UGAAC25_SALT.pdf |
| BR | fetched | allotment | - | 43 | AIR | 00bbd73652f5 | https://bceceboard.bihar.gov.in/pdf_Result/UGMAC25_SALT.pdf |
| BR | fetched | cutoff | - | 4 | - | fd35497a39dc | https://bceceboard.bihar.gov.in/pdf_Web/REV_UGMAC25_TOCRANK.pdf |
| BR | fetched | cutoff | - | 4 | - | 51ed34176281 | https://bceceboard.bihar.gov.in/pdf_Web/UGMAC25_SOCRANK.pdf |
| BR | fetched | cutoff | - | 1 | - | 9abe0f40b35b | https://bceceboard.bihar.gov.in/pdf_Web/UGMAC25_SVR_OCRANK.pdf |
| MH | fetched | notice | - | 16 | - | bb4b5f9c9026 | https://cdnbbsr.s3waas.gov.in/s37bc1ec1d9c3426357e69acd5bf320061/uploads/2025/06/2025061472.pdf |
| WB | fetched | allotment | round-1 | 484 | - | 43c839d208e5 | https://cdnbbsr.s3waas.gov.in/s3aae8d1e00b15a30e5901227e97ffbef7/uploads/2025/08/20250823903698405.pdf |
| WB | fetched | allotment | round-2 | 509 | - | 29ade7edb3dc | https://cdnbbsr.s3waas.gov.in/s3aae8d1e00b15a30e5901227e97ffbef7/uploads/2025/09/20250924721220176.pdf |
| WB | fetched | allotment | round-3 | 551 | - | c8a7162270fd | https://cdnbbsr.s3waas.gov.in/s3aae8d1e00b15a30e5901227e97ffbef7/uploads/2025/11/20251105778681818.pdf |
| KL | fetched | cutoff | - | 4 | KEAM | 4ff5db6b9a77 | https://cee.kerala.gov.in/keam2025/list/lastrank/mbbs_lrank_final.pdf |
| KL | fetched | cutoff | - | 4 | KEAM | 3402b805b750 | https://cee.kerala.gov.in/keam2025/list/lastrank/mbbs_lrank_p14_provi.pdf |
| KL | fetched | cutoff | - | 4 | KEAM | 34e36f8c7f23 | https://cee.kerala.gov.in/keam2025/list/lastrank/mbbs_lrank_p2_final.pdf |
| KL | fetched | cutoff | - | 4 | KEAM | dd994f1ecd53 | https://cee.kerala.gov.in/keam2025/list/lastrank/mbbs_lrank_p2_provi.pdf |
| KL | fetched | cutoff | - | 4 | KEAM | 2e0b290e66fd | https://cee.kerala.gov.in/keam2025/list/lastrank/mbbs_lrank_p3_final2.pdf |
| KL | fetched | cutoff | - | 4 | KEAM | 809c4cd11d3a | https://cee.kerala.gov.in/keam2025/list/lastrank/mbbs_lrank_provi.pdf |
| KL | fetched | cutoff | - | 4 | KEAM | 7063a3c1b48b | https://cee.kerala.gov.in/keam2025/list/lastrank/mmmd_lastrank_p1_provi.pdf |
| KL | fetched | rank_list | - | 520 | AIR, state_merit, KEAM, marks | b3e8e62de0cc | https://cee.kerala.gov.in/keam2025/list/ranklist/Medical_rank_provi.pdf |
| KL | fetched | rank_list | - | 520 | AIR, state_merit, KEAM, marks | 280b35b8ca1e | https://cee.kerala.gov.in/keam2025/list/ranklist/mbbsranklist.pdf |
| KL | fetched | allotment | - | 9 | state_merit, KEAM | 5da95b3dab0e | https://cee.kerala.gov.in/keam2025/noti_view/726/Upload1 |
| KA | failed | - | - | - | - | - | https://cetonline.karnataka.gov.in/keawebentry456/ugcet2025/PROF_CODE_A_R_R1kannada.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: same host reached by the crawl tool only as extracted text (no original bytes to hash/store) |
| KA | failed | - | - | - | - | - | https://cetonline.karnataka.gov.in/keawebentry456/ugcet2025/PROF_CODE_N_H_R1kannada.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: same host reached by the crawl tool only as extracted text (no original bytes to hash/store) |
| KA | failed | - | - | - | - | - | https://cetonline.karnataka.gov.in/keawebentry456/ugcet2025/PROF_CODE_P_H_30082025kannada.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: same host reached by the crawl tool only as extracted text (no original bytes to hash/store) |
| KA | failed | - | - | - | - | - | https://cetonline.karnataka.gov.in/keawebentry456/ugcet2025/PROF_CODE_P_H_R1kannada.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: same host reached by the crawl tool only as extracted text (no original bytes to hash/store) |
| KA | failed | - | - | - | - | - | https://cetonline.karnataka.gov.in/keawebentry456/ugcet2025/PROF_CODE_P_R_11092025kannada.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: same host reached by the crawl tool only as extracted text (no original bytes to hash/store) |
| KA | failed | - | - | - | - | - | https://cetonline.karnataka.gov.in/keawebentry456/ugcet2025/PROF_CODE_P_R_R1kannada.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: same host reached by the crawl tool only as extracted text (no original bytes to hash/store) |
| KA | failed | - | - | - | - | - | https://cetonline.karnataka.gov.in/keawebentry456/ugcet2025/PROF_CODE_Y_H_11092025kannada.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: same host reached by the crawl tool only as extracted text (no original bytes to hash/store) |
| KA | rejected | - | - | - | - | - | https://cetonline.karnataka.gov.in/keawebentry456/ugcet2026/seat_allotment_brochure_2026_eng_20_06_2026english.pdf · 2026 cycle (from the official URL path); not 2025 |
| KA | failed | - | - | - | - | - | https://cetonline.karnataka.gov.in/keawebentry456/ugneet2025/UGNEET_ALLOT_2025_court_Fin_08122025kannada.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: reachable via the crawl tool (text only, no original bytes): 'UGNEET-2025 MEDICAL 3rd Round Final Seat Allotment List' |
| KA | rejected | - | - | - | - | - | https://cetonline.karnataka.gov.in/keawebentry456/ugneet2026/UGNEET_ALLOT_2026_2nd_M_Fin_28082026english.pdf · 2026 cycle (from the official URL path); not 2025 |
| MP | fetched | allotment | - | 198 | - | 596b8baa3d08 | https://dme.mponline.gov.in/ql_dme/DMECounselling_Public/DMEUG/2025/2025_DME_UG_DISPLAY%20FINAL%20RESULT_FR_V001_29.pdf |
| MH | fetched | index_page | - | - | - | b79b8529f80b | https://dmer.maharashtra.gov.in/english/admission/ |
| MH | fetched | rank_list | - | 1396 | - | 2a7e2ffc64ad | https://dmer.maharashtra.gov.in/english/wp-content/uploads/2025/08/merit-grpa-r1-1.pdf |
| MH | fetched | seat_matrix | - | 12 | - | e6e89d0a9322 | https://dmer.maharashtra.gov.in/wp-content/uploads/2025/08/SeatMatrix-MBBSBDS-R1.pdf |
| MH | fetched | allotment | round 1 | 1106 | AIR | f40b0a296ef2 | https://dmer.maharashtra.gov.in/wp-content/uploads/2025/08/SellList-R1-MBBS-BDS.pdf |
| GJ | rejected | - | - | - | - | - | https://medadmgujarat.ncode.in/web/UG2024/R1AYUS/r1_last_merit_mopwise.PDF · 2024 cycle (from the official URL path); not 2025 |
| GJ | failed | - | - | - | - | - | https://medadmgujarat.ncode.in/web/UG2025/R5/final_instwiseadm_311225.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: crawl tool: host not reachable (proxy tunnel error) |
| GJ | failed | - | - | - | - | - | https://medadmgujarat.ncode.in/web/UG2025/R5/r5_last_merit_mopwise.pdf?v=1 · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: crawl tool: ERR_TUNNEL_CONNECTION_FAILED (host medadmgujarat.ncode.in not reachable) |
| GJ | failed | - | - | - | - | - | https://medadmgujarat.ncode.in/web/UG2025/R6/R6_last_merit_mopwise.pdf?v=1 · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: crawl tool: ERR_TUNNEL_CONNECTION_FAILED (host medadmgujarat.ncode.in not reachable) |
| TN | fetched | allotment | - | 672 | - | 96d5a62367b6 | https://tnmedicalselection.net/news/03112025085045.pdf |
| TN | fetched | allotment | - | 20 | - | e41bf8fe0674 | https://tnmedicalselection.net/news/17112025002649.pdf |
| TN | fetched | allotment | - | 155 | - | 806132a2dbff | https://tnmedicalselection.net/news/18082025015708.pdf |
| TN | fetched | allotment | - | 159 | - | 0a6600f16f18 | https://tnmedicalselection.net/news/24092025031752.pdf |
| TN | fetched | allotment | - | 655 | - | 6a19fff6c11d | https://tnmedicalselection.net/news/24092025032122.pdf |
| TN | fetched | allotment | - | 49 | - | c498acb0f0a0 | https://tnmedicalselection.net/news/24092025032550.pdf |
| TN | fetched | rank_list | - | 102 | - | 4acae3371d49 | https://tnmedicalselection.net/news/25072025064121.pdf |
| TN | fetched | rank_list | - | 997 | - | 73036364eb70 | https://tnmedicalselection.net/news/25072025065324.pdf |
| - | rejected | - | - | - | - | - | https://ummid.com/news/2025/july/25-07-2025/tamil-nadu-neet-ug-mbbs-bds-rank-list-2025-published-at-tnmedicalselection-net.html · not an official domain |
| UP | rejected | index_page | - | - | state_merit | bfc75e948ff3 | https://upneet.gov.in/ · cycle 2026 in the page text (not 2025) |
| UP | rejected | index_page | - | - | state_merit | f8d730351b4a | https://upneet.gov.in/?nnerid=40zoneid%3D16cb%3Dfc1d72225c · cycle 2026 in the page text (not 2025) |
| UP | rejected | index_page | - | - | - | 32f70ee925f9 | https://upneet.gov.in/oncampusresultUG/resultuG.aspx · cycle 2026 in the page text (not 2025) |
| WB | fetched | index_page | - | - | state_merit | 9739268dcd33 | https://wbmcc.nic.in/ug-medical-dental-counselling/ |
| WB | fetched | index_page | - | - | - | db4397873409 | https://wbmcc.nic.in/ug-medical-dental-counselling/ugmedical-archive-2025/ |
| WB | fetched | index_page | - | - | - | cc596b2cb245 | https://wbmcc.nic.in/ug-medical-dental-eservices-schedule/ |
| WB | fetched | index_page | - | - | - | 34ec079b093d | https://wbmcc.nic.in/ug-medical-dental-notice-events/ |
| GJ | fetched | index_page | round-7 | - | marks, percentile | 258fa410636b | https://www.medadmgujarat.org/ug/Archive_MD_2025.aspx |
| - | rejected | - | - | - | - | - | https://www.shiksha.com/news/medicine-health-sciences-up-neet-counselling-2025-round-3-result-today-check-re-revised-schedule-upneet-gov-in-blogId-212976 · not an official domain |
| KL | fetched | index_page | - | - | KEAM | 67fecfd8c01d | https://cee.kerala.gov.in/keam2025 |
| BR | duplicate | - | - | - | - | - | https://bceceboard.bihar.gov.in/pdf_Result/ · a truncated copy (line break) of a URL in the owner text; the full URL is its own row |
| MH | duplicate | - | - | - | - | - | https://dmer.maharashtra.gov.in/wp-content/uploads/2025/08/SellList-R1-MBBS- · a truncated copy (line break) of a URL in the owner text; the full URL is its own row |
| MH | duplicate | - | - | - | - | - | https://dmer.maharashtra.gov.in/wp-content/uploads/2025/08/SeatMatrix- · a truncated copy (line break) of a URL in the owner text; the full URL is its own row |
| MH | duplicate | - | - | - | - | - | https://dmer.maharashtra.gov.in/english/wp-content/uploads/2025/08/merit- · a truncated copy (line break) of a URL in the owner text; the full URL is its own row |
| RJ | fetched | index_page | - | - | - | ba589ea74e00 | https://medicaleducation.rajasthan.gov.in |
| TN | fetched | index_page | - | - | marks | e6067fe23ee8 | https://tnmedicalselection.net/ |
| GJ | failed | - | - | - | - | - | https://medadmgujarat.ncode.in/web/UG2025/final_mbbs_bds_instwiseadm.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: crawl tool: host not reachable (proxy tunnel error) |
| WB | duplicate | - | - | - | - | - | https://cdnbbsr.s3waas.gov.in/s3aae8d1e00b15a30e5901227e97ffbef7/uploads/2025/08/20250823903698405.pd · a truncated copy (line break) of a URL in the owner text; the full URL is its own row |
| WB | duplicate | - | - | - | - | - | https://cdnbbsr.s3waas.gov.in/s3aae8d1e00b15a30e5901227e97ffbef7/uploads/2025/09/20250924721220176.pd · a truncated copy (line break) of a URL in the owner text; the full URL is its own row |
| WB | duplicate | - | - | - | - | - | https://cdnbbsr.s3waas.gov.in/s3aae8d1e00b15a30e5901227e97ffbef7/uploads/2025/11/20251105778681818.pd · a truncated copy (line break) of a URL in the owner text; the full URL is its own row |
| WB | fetched | index_page | - | - | - | aedc625b83a4 | https://wbmcc.nic.in/ug-medical-dental-counselling/ugmedical-archive- |
| KA | duplicate | - | - | - | - | - | https://cetonline.karnataka.gov.in/keawebentry456/ugneet2025/UGNEET_ALLOT_2025_court_Fin_08122025kann · a truncated copy (line break) of a URL in the owner text; the full URL is its own row |
| KA | fetched | index_page | - | - | - | 20a1b3e71b89 | https://cetonline.karnataka.gov.in/kea/ |
| MP | duplicate | - | - | - | - | - | https://dme.mponline.gov.in/ql_dme/DMECounselling_Public/DMEUG/2025/2025_DME_UG_DISPLAY%20FINAL%20RES · a truncated copy (line break) of a URL in the owner text; the full URL is its own row |
| MP | duplicate | - | - | - | - | - | https://dme.mponline.gov.in/ql_dme/DMECounselling_Public/DMEUG/2025/ · a truncated copy (line break) of a URL in the owner text; the full URL is its own row |
| MP | fetched | index_page | - | - | - | eb744b94623d | https://medicaleducation.mp.gov.in |
| UP | rejected | index_page | round 
    

     
                     
                    
                    
                 
			  
				 
                     
 
     

      i | - | state_merit | 804e8b59d586 | https://upneet.gov.in/Newsandevent2.aspx · cycle 2026 in the page text (not 2025) |
| PB | fetched | index_page | - | - | - | 6843227d9447 | https://bfuhs.ac.in |
| MH | duplicate | - | - | - | - | - | https://cdnbbsr.s3waas.gov.in/s37bc1ec1d9c3426357e69acd5bf320061/uploads/2025/06/20250 · a truncated copy (line break) of a URL in the owner text; the full URL is its own row |
| MH | fetched | index_page | - | - | - | 510053903574 | https://medicalug2025.mahacet.org/NEET-UG-2025/login |
| MH | fetched | allotment | round 2 | 927 | AIR | 2577090363b8 | https://statecetcell.s3.ap-south-1.amazonaws.com/Notifications_UG25/SellList+R2-MBBS-BDS.pdf |
| MH | fetched | allotment | round 3 | 873 | AIR | fe327e403564 | https://statecetcell.s3.ap-south-1.amazonaws.com/Notifications_UG25/SellList+3-MBBS-BDS.pdf.pdf |
| MH | fetched | allotment | round 1 | 649 | AIR | e9ff169a1884 | https://statecetcell.s3.ap-south-1.amazonaws.com/Notifications_UG25/SellList+R4-MBBS-BDS.pdf |
| MH | fetched | allotment | round 2 | 1 | AIR | 81f3e1989f56 | https://statecetcell.s3.ap-south-1.amazonaws.com/Notifications_UG25/SellList+R5-MBBS-BDS.pdf |
| MH | fetched | seat_matrix | - | 12 | - | 477603dfebf9 | https://statecetcell.s3.ap-south-1.amazonaws.com/Notifications_UG25/SeatMatrix-MBBSBDS-R2.pdf |
| MH | fetched | seat_matrix | - | 12 | - | e8feb532c505 | https://statecetcell.s3.ap-south-1.amazonaws.com/Notifications_UG25/SeatMatrix-MBBSBDS-R3.pdf |
| MH | fetched | seat_matrix | - | 14 | - | 0fa3c929134f | https://statecetcell.s3.ap-south-1.amazonaws.com/Notifications_UG25/SeatMatrix-MBBSBDS-R4.pdf.pdf |
| MH | fetched | allotment | round 1 | 1 | AIR | 1c19d5cc5d0f | https://statecetcell.s3.ap-south-1.amazonaws.com/Notifications_UG25/SelectionList+R7.pdf |
| MH | fetched | allotment | round 2 | 1 | AIR | a416f8fc1a13 | https://statecetcell.s3.ap-south-1.amazonaws.com/Notifications_UG25/SellList+R8-BDS_ISS2.pdf |
| MH | fetched | allotment | round 3 | 1 | AIR | 8927efde3e1c | https://statecetcell.s3.ap-south-1.amazonaws.com/Notifications_UG25/SellList+R9-BDS_ISS3.pdf |
| MH | fetched | allotment | round 3 | 1 | AIR | 7abf83276496 | https://medicalug2025.mahacet.org/NEET-UG-2025/instructions-downloadFile/SelectionList%20R6-Web.pdf |
| GJ | failed | - | - | - | - | - | https://medadmgujarat.ncode.in/web/UG2025/R1/r1_last_merit_mopwise.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: crawl tool: ERR_TUNNEL_CONNECTION_FAILED (host medadmgujarat.ncode.in not reachable) |
| GJ | failed | - | - | - | - | - | https://medadmgujarat.ncode.in/web/UG2025/R2/r2_last_merit_mopwise.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: crawl tool: ERR_TUNNEL_CONNECTION_FAILED (host medadmgujarat.ncode.in not reachable) |
| GJ | failed | - | - | - | - | - | https://medadmgujarat.ncode.in/web/UG2025/R3/r3_last_merit_mopwise.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: crawl tool: ERR_TUNNEL_CONNECTION_FAILED (host medadmgujarat.ncode.in not reachable) |
| GJ | failed | - | - | - | - | - | https://medadmgujarat.ncode.in/web/UG2025/R4/ROUND4_last_merit_mopwise.pdf · pod: ConnectTimeout: timed out; wayback: no Wayback capture; crawl: crawl tool: ERR_TUNNEL_CONNECTION_FAILED (host medadmgujarat.ncode.in not reachable) |
| BR | fetched | allotment | round-1 | 81 | - | 3a71343865e7 | https://bceceboard.bihar.gov.in/pdf_Result/UGMAC25_FALT.pdf |
| KA | fetched | notice | - | 2 | - | 6603bee2c822 | https://cetonline.karnataka.gov.in/keawebentry456/ugneet2025/20250714193053kannada.pdf |
| KA | rejected | - | - | - | - | - | https://kea.kar.nic.in/ · 133-byte redirect stub, no KEA document |
| KA | failed | - | - | - | - | - | https://cetonline.karnataka.gov.in/kea/ugneet2025 |
| MP | fetched | cutoff | - | 12 | marks | 6185511c35f4 | https://dme.mponline.gov.in/ql_dme/DMECounselling_Public/DMEUG/2025/2025_DME_UG_%20Revised%20First%20Round%20Allotment%20Opening%20Closing%20_FR_V002_34.pdf |
| MP | fetched | cutoff | - | 8 | marks | 4dfb9ba85977 | https://dme.mponline.gov.in/ql_dme/DMECounselling_Public/DMEUG/2025/2025_DME_UG__DISPLAY%20OPENING_CLOSING_FR_V001_30.pdf |
| MP | fetched | cutoff | - | 15 | marks | f583d2edc228 | https://dme.mponline.gov.in/ql_dme/DMECounselling_Public/DMEUG/2025/Display%20Second%20Round%20Allotment%20Opening%20Closing%202025_DME_UG_SR_REPORT_65.pdf |
| MP | fetched | cutoff | - | 15 | marks | 108b52bc9fa5 | https://dme.mponline.gov.in/ql_dme/DMECounselling_Public/DMEUG/2025/DISPLAY_OPENING_CLOSING%20MOPUP%20ROUND%20V2_93.pdf |
| MP | fetched | allotment | - | 2 | marks | bc700bded884 | https://dme.mponline.gov.in/ql_dme/DMECounselling_Public/DMEUG/2025/Display%20allotment%20_GURUGOBIND_COLLEGE_110.pdf |
| UP | failed | - | - | - | - | - | https://upneet.gov.in/PDFFile/2580.PDF · pod: HTTP 404; wayback: no Wayback capture |
| UP | failed | - | - | - | - | - | https://upneet.gov.in/PDFFile/REGISTRATIONDATA_NEETUG2025_ROUND3.PDF · pod: HTTP 404; wayback: no Wayback capture |
| UP | failed | - | - | - | - | - | https://upneet.gov.in/PDFFile/REGISTRATIONDATA_NEETUG2025_ROUNDTWO.PDF · pod: HTTP 404; wayback: no Wayback capture |
| UP | failed | - | - | - | - | - | https://upneet.gov.in/PDFFile/NEWMERTIT_UG_2025_R1_250811_163635.PDF · pod: HTTP 404; wayback: no Wayback capture |
| UP | rejected | index_page | round
                                                 
     
                     
                    
                    
                 
		  
			 
                     
 
      
                                                    i | - | state_merit | 04b5b4b68338 | https://upneet.gov.in/Newsandevent1.aspx · cycle 2026 (not 2025) in the file's own text |
| RJ | rejected | - | - | - | - | - | https://rajugneet2025.in/docs_upd/allottment%20list_r4_17112025%20for%20web.pdf · rajugneet2025.in is not a government domain and no official Rajasthan government page naming it as the 2025 counselling site could be stored (medicaleducation.rajasthan.gov.in / rajmedical.org captures unreachable or silent) - REQ-12902 |
| RJ | rejected | - | - | - | - | - | https://rajugneet2025.in/docs_upd/allotted_list_web_r5_16122025.pdf · rajugneet2025.in is not a government domain and no official Rajasthan government page naming it as the 2025 counselling site could be stored (medicaleducation.rajasthan.gov.in / rajmedical.org captures unreachable or silent) - REQ-12902 |
| RJ | rejected | - | - | - | - | - | https://rajugneet2025.in/docs_upd/allotted_list_web_r6_26122025.pdf · rajugneet2025.in is not a government domain and no official Rajasthan government page naming it as the 2025 counselling site could be stored (medicaleducation.rajasthan.gov.in / rajmedical.org captures unreachable or silent) - REQ-12902 |
