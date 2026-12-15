# Phase 1.2 / 1.3 States college data — progress (plan v9)

Scripts here; small outputs in `data/` (on /app: /tmp is cleared by the environment); results in Mongo.
A state is covered when its build passes its checks (`wc_college_builds`, authority = the state) and is whole: each of
2024-2026 is in the build or noted (`wc_college_notes`, kind "year-missing"), and each round the build lists as not found
(`gaps`, e.g. "2026 R2") is noted (kind "round-missing"). A passing build that is not whole shows as "gaps" on the owner
page and does not count. Or a state is covered by a sourced note (kind "no-data" / "in-mcc").

| Pocket | State | Script | State of work |
|---|---|---|---|
| 1.2.1 | 36 register | states_register.py → `wc_college_authorities` (36 rows) + MoHFW Central Pool letters 2025-26 and 2026-27 kept | done |
| 1.3.2 | Delhi | note "in-mcc" (MCC bulletin p. 7: DU / IP 85% quotas are MCC's) | covered |
| 1.3.15 | Ladakh | note "no-data" (UT Ladakh notice 23 Sep 2026: 7 MBBS + 2 BDS Central Pool seats, one NEET merit list) | covered |
| 1.3.16 | Lakshadweep | note "no-data" (Directorate of Education notice 2026-27, Central Pool) | covered |
| 1.2.6 | Uttar Pradesh | up.py (two reads of DGME's 120 college pages; names and roll numbers never stored) + up_cut.py | covered: 2026 build `up-20261213-135745` (15,254 rows, 1,379 cutoffs, AIR; Round 1 ≤ UP's seat matrix 13,014 MBBS + 2,251 BDS); 2024 and 2025 noted (UP keeps only the running year's list; no archived copy) |

| 1.2.7 | Maharashtra | mh.py (two reads of the CET Cell's 28 MBBS/BDS selection lists 2024-2026: text columns, and word positions incl. 2026's quarter-turned pages; 2 lists from the Wayback copy of the same official URL) + mh_cut.py | covered: build `mh-20261213-142831` (28 of 28 lists agree, 130,914 seat rows, 28,850 cutoffs, AIR, 101 colleges; Round 1 ≤ each year's matrix, 2026: 10,509 of 10,646; third look vs CET Cell's 2024 cut-off sheet: last admitted 45/45, first admitted 42/45). 3 colleges seen only in 2026 later rounds (1179, 1181, 1380) for review |
| 1.2.10 | Kerala | kl.py (two reads of CEE's 24 MBBS/BDS allotment lists 2024-2026, three layouts: text spans and word runs; footers cut where "#"/"Page"/"Provisionally" begin) + kl_cut.py | covered: build `kl-20261213-151814` (24 of 24 lists agree, 7,594 cutoffs, KEAM ranks (state rank, not AIR), 61 colleges; third look vs CEE's own last-rank tables 2024 P3, 2025 P1-P3, 2026 P1-P2: 2,684 of 2,684 main-column values equal, "Other Categories" (PT/PI/CC ranks in their own lists) counted, not compared). 125 rows "#" (subject to the screening committee) kept and counted. Category words for FL-, SM-xx, MM, AC, AM, NC, NM, DH, DK marked for review (KEAM prospectus) |
| 1.2.8 | Karnataka | — | KEA sites (cetonline.karnataka.gov.in, kea.kar.nic.in) do not answer from this server; no Wayback copies of the 2024-2026 UGNEET PDFs. Retry later; secondary copies are not used |
| 1.2.9 | Tamil Nadu | tn.py (two reads of the Selection Committee's 64 MBBS/BDS lists 2024-2026, three layouts; Round 2+ lists print ALLOTTED FROM / TO and a status; 2026 stray lists are quarter-turned pages; links as the site gives them, since late 2026 on its own blob storage) + tn_cut.py | build `tn-20261213-153255` passed before the 2026 Round 3 lists were found; full re-read running, new build to follow. GQ cutoffs by the candidate's community (seat category not printed), MQ by seat category; TN merit ranks (not AIR), tie letters kept (249A) |
| 1.2.11 | West Bengal | wb.py (discovery: the UG pages and their snapshots, plus the site's own upload folder on the official CDN, each file's first page read; two reads, spans and word runs, cells placed by centre) + wb_glyphs.py (2026 R3 onward were printed with Type3 fonts, no text layer: 127 Arial glyph drawings fingerprinted, every one read by eye on data/wb/glyph_sheet*.png) + wb_cut.py (a REVISED list replaces its round's first list, both kept) | checked, not yet whole: build `wb-20261213-211826` (22 of 22 lists agree, 3,627 cutoffs, AIR, 49 colleges, 71,789 rows; 2024, 2025, 2026 every round incl. 2026 R2, R3 (revised 12-10-2026 used, first kept), online stray, special stray + R5 BDS, R6 BDS). Glyph reading proved on the seats themselves: all 5,925 earlier-round seats in 2026 revised R3 match R2 (AIR, college, course, quota, both categories), all 6,895 in 2026 stray match revised R3. No listed gaps. Pending: category / quota semantics review, 50-number audit |
| 1.2.12 | Telangana | tg.py (KNRUHS admission notifications, all pages via `results_page`; college-wise lists CQ and MQ, every phase; two reads: characters and words, fixed-width columns; 2024 MQ lists head the roll column "HTNO"; court-order footnotes are not rows) + tg_cut.py | covered: build `tg-20261213-162836` (47 of 47 lists agree, 79,173 rows, 11,977 cutoffs, 76 colleges; every main phase both quotas each year). KNRUHS merit ranks as printed (not AIR); per-quota rank basis marked for review (prospectus) |
| 1.2.13 | Bihar | br.py (BCECE Board UGMAC results as its home page / notice boards link them: 2024 round-wise file (revised R1, R2, R3, Stray, Special Stray) + the original R1 kept as superseded; 2025 and 2026 R1-R3, Stray, Special Stray; two reads: characters and words; rows bottom-aligned on the UGMAC ID line; every ID on a page is a row) + br_cut.py | checked, not yet whole: build `br-20261213-163838` (12 of 12 lists agree, 21,334 MBBS/BDS rows, 1,982 cutoffs, NEET AIR, 36 colleges; third look vs the Board's own 2026 R1-R5 opening/closing tables: 682 of 682 groups equal). Gap: 2026 SSTRAY-2 (Special Stray Vacancy Round-2 announced 08.12.2026, result not out). Round lists hold that round's participants (new, upgraded, retained), as the Board's tables count them; state ranks are drawn afresh each round and not used across rounds. MM / SM = Muslim / Sikh Minority (Board's tables); WQ (Ward Quota) for review. 2026 fee structure (TEMP_UGMAC26_FSTR.pdf) found, not yet read |
| 1.2.14 | Jharkhand | jh.py (JCECEB NEET (UG) portal titles: live page + Internet Archive copies of neetug.jceceb.org.in 2024-2026; files on the Board's own storage blobstorage2/jceceb/notifications, whose own file list is kept in data/jh/blobs.json; 17 state-quota lists; two reads: PyMuPDF and pdfplumber table finders on the ruled grid, columns by heading) + jh_cut.py | covered: build `jh-20261213-175109` (17 of 17 lists agree, 3,355 MBBS/BDS rows, 575 cutoffs, 15 colleges). CML rank = State Merit List rank of that round (not AIR, never converted); 2026 Stray / Special Stray also print AIR (kept). Third look vs the Board's "Reference admission Cut-Off 2025-26": R1, R3, Stray, Special Stray 151 of 151 groups equal; the Board's Round 2 counts seats held after Round 2 on the Round 2 merit list (traced: its closing candidates are Round 1 holders not in the Round 2 list), so each of its 76 Round 2 values is checked to lie between the Round 2 list's closing and the closing with every unmoved Round 1 seat kept: 76 of 76 (53 at the upper bound; who joined is not published). Registration numbers are matched in memory only. 2024 R2: allotment list never published (note "round-missing", portal copy 03 Dec 2024). 2024 Special Stray (II) is BHMS only. Board's All India Quota / NRI lists for private colleges (notifications/1850-1851) not read |
| 1.2.15 | Haryana | hr.py (uhsrugcounselling.com Notice; 2024-25 and 2025-26 files are Internet Archive copies of the same official addresses, `via` kept; two table-finder reads) + hr_cut.py | covered: build `hr-20261213-184803` (18 of 18 lists agree, 16,003 MBBS/BDS rows, 1,569 cutoffs, 24 colleges; every main round each year + Stray, Special Stray, 2025 R5, 2026 R6). NEET AIR printed. Round 2/3 lists print the previous seat + outcome and this round's remark (Allotted / No Change / Upgraded; "No Change" keeps its seat, "Upgraded" moves: checked on every row). 2026 SC printed as Deprived SC / OSC (Other SC), for review. Gap: 2024 Special Stray Round-2 later BDS list (no. 83) not archived (note "round-missing"). No official cut-off table published (no third look). Overprinted letters on the 2025 Special Stray list: pdfplumber reads one copy |
| 1.2.16 | Punjab | pb.py (two table-finder reads; read A also reads ruled grids PyMuPDF skips: `tables_a`) + pb_cut.py | reading (13 Dec 2026 night): R1-FIRST 2,410 rows agree; R2-FIRST last student (one-row table under a court note, rotated last page) fixed in read A, sample agrees, full re-run pending; revised R1 differs (check new `diff`), 1 merit/NRI number not on the merit lists. Earlier note: found: 2026 every round on admission.bfuhsonline.ac.in/MBBS2026/; official "Cut off of session 2024 and 2025 of MBBSBDS" (final closing AIR + min marks per college / course / quota-category, not by round). 2024 / 2025 round lists not on the site or archive |
| 1.2.17 | Chhattisgarh | cg.py (cgdme.in notice pages, NOTICES.php -> Notice_18..26.php; each links its Google Drive file; Hindi titles "आवंटन सूचना" = allotment notice; a file = scanned covering notice + the list as text; two table-finder reads, wrapped-cell lines joined) + cg_cut.py | covered: build `cg-20261213-200633` (24 lists, both reads agree on every one, 11,364 rows, 1,595 cutoffs, 52 colleges; 2024 R1, R2, Stray 1, Stray 2 (Group 1 + Group 2), BDS Special Stray 1-3; 2025 R1, R2, Mop-up, Stray (revised; first kept superseded), Extended Stray, BDS Special Stray 1-2; 2026 R1, R2, R3 (revised, as linked), R4 Stray, R5-R8 Special Stray 1-4). Gap noted (pending): 2026 R9 Special Stray 5 (merit list 12 Dec 2026, allotment not out). Not held: 2024 R3, 2026 a second Stray (2026 numbers Rounds 1-9). NEET AIR printed; quota GQ / Mgmt / NRI / Minority; allotted category as printed (UR-NC, UR-F ...; "SpecialST-NC" / "SST-NC" = Special ST seats, applied category SP: SST; suffixes for review). Round 2+ "Retained ..." rows (2025 Round 3 prints only "Retained") kept an earlier seat that the list does not name: counted, not grouped |

| 1.2.18 | Andhra Pradesh | ap.py (Dr NTR UHS notifications page, one page linking every notification: data/ap/notifications.html, 156 MBBS/BDS college-wise allotment links in allot_links.json; 2024-25 lists re-posted 1-2 Apr 2025; CQ and MQ, MBBS and BDS, every phase + stray / special stray + CQ special categories CAP, PwBD, NCC, Sports; two table-finder reads; college name printed above its rows, seat code "ACSR - MBBS - UR - OC - G --- 6") | reading (75 lists; 13 Dec night: ~15 read and agreeing, 2024 CQ R2 differs 3,659 / 3,649 with a rank twice near page 107; seat parser now takes CON / MRC, "--" and "- -", MQ CA-SF / CA-NRI; 1 seat "... - G MRC --- 10" left). NEET AIR printed. Third look found: "MBBS 2024-25 CQ LAST RANKS (UPTO PHASE-3 REVISED)" (per area AU / SVU, college code, category). Not found so far: 2024 MBBS CQ Special Stray list (notice only), 2024 MBBS MQ Stray 1, 2024 BDS MQ Stray, 2025 BDS CQ Special Stray 1 |
| 1.2.19 | Madhya Pradesh | mp.py (DME's UG boards Instructions.aspx tab1-6 for 2026; 2024 / 2025 board copies in the Internet Archive name the files, fetched from DME's own folder ql_dme/DMECounselling_Public/DMEUG/<year>/; two table-finder reads; the opening / closing tables print upright headings, read reversed by pdfplumber) | reading: 2024 R1, R2, MOP UP; 2025 R1 (V001 superseded by revised V002), R2, MOP UP V2, Special Court Round (Guru Gobind Dental, Burhanpur); 2026 R1, R2, MOP UP; each with DME's own opening / closing table (third look). AIR, common rank, MP state rank, domicile printed. Stray rounds: only eligibility lists / vacancies published |
| 1.2.20 | Uttarakhand | uk.py (HNBUMU's counselling page meta-secure.com/HNBUMU_NEETUG/, files under HNBUMUCollegLogin/UploadDocs/; 2026 live, 2024 / 2025 Internet Archive copies of the same addresses; names reused across years, so each list's printed title is checked; broadsheets: one line per candidate + a line per further preference; two table-finder reads, the Round 2+ "Previous Round Allotment" sub-headings joined) + uk_cut.py | reading: 2024 R1, R2, R3 (revised), Stray; 2025 R1 ("UG2025SeatAllocationPrefOrder.pdf"), R2, R3, Stray; 2026 R1, R2, R3, Stray, Special Stray. NEET AIR printed. Gaps: 2024 Special Stray (manual allotment at SGRRIM&HS 02-12-2024, no list published); pending 2026 Special Stray-2 MBBS and BDS Round-6 (merit lists only). Archive copies of 09 Sep 2024 (PROVISIONAL.pdf) and 02 Nov 2024 (Round 3 revised) are cut at 1 MiB: not readable, not used |
| 1.2.21 | Himachal Pradesh | hp.py (AMRU's WordPress media list names every upload: data/hp/media_mbbs_bds.json; seat allocation lists, two table-finder reads, wrapped "Manageme / nt Quota" handled; NEET AIR printed or from AMRU's merit lists by application no., matched in memory) + hp_cut.py | covered: build `hp-20261213-195717` (18 of 18 lists agree, 4,641 rows, 756 cutoffs, 11 colleges, no gaps; 2024 R1-R3, Stray (revised), Extended Stray; 2025 R1-R3, Stray, 2nd Stray, BDS 3rd Stray, BDS 4th Stray; 2026 R1-R3, Stray, 2nd Stray). 2025 BDS 4th Stray: one allocation on a scanned list whose text layer cuts the quota word to "Quota"; read B is the page picture read by eye ("HP Quota"), every other field equal to read A (earlier build `hp-20261213-194658` noted it not filled in; that note is updated, its text kept in history). Round 2+ lists hold that round's allocations only. One 2025 R3 candidate printed on two seats at two merit positions (HP quota and management): both kept as printed |
| 1.2.23 | Puducherry | py.py (CENTAC home page + Internet Archive copies; 2024 R1-R3, Stray and 2025 R1 via CENTAC HTML pages linking one Drive PDF per quota, other rounds one Drive PDF; read A PyMuPDF text one cell per line, read B pdfplumber text one row per line; section line "QUOTA - [U.T. / minority] - College - [Course]" per page, several per page, two-line titles joined; "ti/fi" ligatures left out of the compared section text; application nos. and names read past) + py_cut.py | covered: build `py-20261213-202615` (42 lists, both reads agree on every one, 8,661 MBBS/BDS rows, 998 cutoffs, 7 colleges, no gaps; 2024 R1-R3, Stray (existing + fresh), Special Stray (Medical, 1 row); 2025 R1-R3, Stray (existing + Dental fresh), Special Stray 2 (no MBBS/BDS row); 2026 R1-R3, Stray (existing + fresh), Stray Two (no MBBS/BDS row), Special Stray, Special Stray Two (Dental)). Quota GQ (U.T.) / MQ / MQ-CM / MQ-TM / MQ-SS (MGPGIDS self-supporting BDS) / NRI; allotted category as printed (region U/K/M/Y/A + community + /FF /GSS /MSP /ESM /PWD /GOVT; meanings for review). Round 2+ lists print RETAINED / UPGRADED / TRANSFER rows: counted as listed. 2024 R2 Christian Minority revised list used (first kept). Not grouped, noted: 2026 R2 additional list (5 court-released seats, quota not printed); notices naming one candidate without rank (2024 R1 additional, 2024 Stray vacant seat, 2026 Stray additional). Not held for MBBS/BDS: 2025 Special Stray (BAMS only) |

Leads for the remaining authorities (13 Dec 2026, reachability is not coverage):
- Odisha: ojee.nic.in/couselling-for-mbbs_bds_courses/ (2026 physical stray allotment, final admitted list 2026-27; OJEE's "opening & closing ranks" files are B.Tech only). Rounds are on odishajee.com/news_document/ (2026: Provisioanl_allotment_1_513, Provisional_allotment_RND2_fnl_531, FINAL_ALLOTMENT_RND3_10102026_559, STRAY_UPGRADATION_ALLOTMENT_F_570, notice_allotment_26_spot_633_577, MED_FINAL_ADM_2026_584; 2025 in the Internet Archive: Revised_Alotment_2ndRND_20-09-2025_2_393, MBBS_3rd_Round_28_10_25_at_9_pm_410, allot_spot_1314_701_430, notice_allot_693_426; ojee.nic.in 2025 reported / admitted lists). 2024 and 2025 R1 not found yet.
- Rajasthan: 2025 portal rajugneet2025.in is now a domain for sale; its official files (docs_upd/) as the Internet Archive kept them while official: allotted lists R4 (17.11.2025), R5 (16.12.2025), R6 (26.12.2025) found, R1-R3 names not yet found. 2026 rajugneet2026.com blocks automated access (browser check). 2024 portal not found.
- Uttarakhand: hnbumu.ac.in/UPMT.html, result.html; 2026 counselling on meta-secure.com/HNBUMU_NEETUG (broad sheets R1, R2, R3, Stray, Special Stray; file names are reused across years, e.g. 2026 R1 is "UG2025SeatAllocationround1.pdf": the printed year must be read). Archive copies: 2024 R2, R3 revised, Stray; 2025 R3, pref-order sheet.
- Himachal Pradesh: amruhp.ac.in (prospectus 2026; home page links wp-content/uploads seat allocation PDFs, e.g. "Seat allocation of MBBS/BDS 2nd Stray Round Counselling 2026"; counselling on erpamruhp.in).
- Puducherry: centacpuducherry.in home page links Google Drive lists for 2026: Round 1-3, Stray, Stray-2, Special Stray, Special Stray-2 provisional allotment lists + admitted lists per round (data/py/ug_lists_2026.json; format: "QUOTA - College - [Course]" sections, NEET AIR, allotted category, status). 2024 / 2025 to find in archived copies of the home page.
- Gujarat: medadmgujarat.org/ug/home.aspx answers and links every file (data/gj/home_links.json: 2026 per-round "Last Rank" (mop-wise) R1-R6, "Last Rank Institute Wise" compiled closures 2024-25 and 2025-26), but the files are on medadmgujarat.ncode.in, which does not answer from this server and is not archived. Retry later.
- Dadra & Nagar Haveli and Daman & Diu: namomeriadmission.in (MBBS prospectus, seat increase notice for 3rd round).
- Assam (dme.assam.gov.in) and J&K (jkbopee.gov.in) did not answer on 13 Dec 2026; Andhra (drntr.uhsap.in) home page has no list links; Tripura trmcc.admissions.nic.in no links.

Maharashtra seat quotas are the CET Cell's own labels (OPEN, OPEN(W) women, SC, ST, VJA, NTB, NTC, NTD, OBC, SEBC, EWS,
DEF1-3, H* hilly area, MKB, PWD-*, EM* earmarked, PEM/HEM, ORPHAN/ORPHANC, I.Q. institute quota, NRI, "NRI (from AIQ)");
" MIN" marks a minority seat. MCC's AIQ rows and "Disqualified / Allotted by MCC" rows hold no state seat.
CAP R1-R3 lists hold everyone's seat after the round; stray lists hold only that round's selections (kept as their own rounds).

UP category codes: first two letters UR / BC (OBC) / SC / ST / EW (EWS), last two OP open, GL girls, PH PwD, EX ex-army,
FF freedom fighters' dependents, NC NCC (brochure pp. 8-10, OCR; GL marked for review: the brochure page is in Hindi).
- Tripura (13 Dec 2026): TRMCC trmcc.admissions.nic.in (s3waas; archive-ug / notices pages list title + file, cdnbbsr.s3waas.gov.in/s337e3ca9768a106f686626a07db6facff/uploads/; data/tr/links_rows.json, PDFs in data/tr/pdf). 2025: R1 (2025/08/202508181490918277.pdf, scanned, no text), R2, R3, Special Round-3 (all candidates R1-R3 + this round), Stray (+ waiting list); 2026: R1 (2026/08/20260831780732418.pdf, scanned, no text), R2 (revised, registered candidates), R3 (cumulative) + modification notice, Stray, Special Stray. Text lists print NEET roll, name, NEET rank, marks, category, domicile, allotted category, institute, program, status. 2024: not on TRMCC (DME Tripura site does not answer). The two scanned Round 1 lists need a reading path for images before Tripura can be built.
- Goa: dte.goa.gov.in answers (admission/degree-admission-lists, merit-list-neet-based-courses-0). Chandigarh: gmch.gov.in answers (centralized-admission-prospectus-mbbsbdsbhms-courses-session-2025; list-of-students-admitted-merit-wise-category-wiseug-pg). Assam (dme.assam.gov.in), J&K (jkbopee.gov.in), Manipur, Meghalaya, Mizoram (403), Nagaland, Sikkim, Arunachal (TRIHMS), A&N (ANIIMS) official sites do not answer from this server (13 Dec 2026): Internet Archive copies to try.
- Puducherry (13 Dec 2026, discovery): CENTAC home page + its Internet Archive copies (Sep 2024 - Feb 2026) give every UG NEET list: data/py/ug_lists_wb.json, allotment links data/py/allot_links.json. 2024 R1-R3 and Stray and 2025 R1 are official HTML pages (centacpuducherry.in/htmlpages/..., kept in data/py/html/) linking one Drive PDF per quota: Government Quota overall, Management Quota overall, Christian Minority, Telugu Minority, NRI (data/py/sublists_html.json; 2024 R2 / R3 pages carry no Government Quota link: to check). 2024 Special Stray, 2025 R2, R3, Stray, Special Stray-2 and all 2026 rounds are single Drive PDFs (data/py/pdf). Lists mix MBBS, BDS, BAMS, BVSc: MBBS/BDS rows only to be kept.
- 13 Dec 2026 (second look): Dadra & Nagar Haveli and Daman & Diu: namomeriadmission.in lists every 2026 round (1st, 2nd, 3rd,
  Stray + waiting lists 1-2, Special Stray, 6th, 6th-A, 6th-B + waiting; data/dn/links.json), but each list page is an ASP.NET
  form behind a CAPTCHA image: not read (a CAPTCHA is never got round). Chandigarh: gmch.gov.in "List of students admitted
  merit-wise category-wise" stops at MBBS 2023. Goa: dte.goa.gov.in gives the NEET merit lists 2025 / 2026 (provisional, final,
  revised, CSP), no allotment lists found yet. Gujarat's file host medadmgujarat.ncode.in resolves (103.20.104.152) but does not
  connect from this server; Assam, J&K, Karnataka (KEA), TRIHMS, ANIIMS still do not answer; rajugneet2026.com answers 403.

14 Dec 2026 (owner: "Claude reads only pages where the free reader fails or disagrees"; unofficial copies only for a state whose
official files are found nowhere; priority UP, MP, Gujarat, Maharashtra, Delhi):
| 1.2.24 | Uttar Pradesh 2024 / 2025 (unofficial) | up_ngg.py (2025: NEET UG Guidance / Career World HTML tables, college x category x round) + up_ngg24.py (2024: its PDF, two reads, 702 of 702 rows agree, no stray header tokens) + up_unof.py (colleges matched to DGME codes, every one matched; each rank checked against its printed score on MCC's rank-to-marks curve, misfits held out: 2025 1, 2024 3) | covered: build `up-20261214-075240` (2,717 rows: official 2026 + 1,338 unofficial 2024 / 2025, `source: "unofficial"` on each row, the build's note says so). DGME's own 2024 / 2025 files not found anywhere |
| 1.2.25 | Delhi (GGSIPU, MBBS code 103) | dl.py (ipu.admissions.nic.in news pages crawled + ipu.ac.in Pubinfo archives; allotment lists two table-finder reads, institute spacing normalised; scanned 2024 R2 read twice by Claude (claude.py, both reads equal, 255 rows); 2026 R3 / Stray / Special Stray "lists" were notices: checked by Claude, replaced by the "reported up to Round 3" list) + dl_cut.py | covered: build `dl-20261214-082910` (300 cutoffs, ACMS, Dr BSA, NDMC; 2024 R1, R2, R4 (reported up to R3 + R4), Special Stray; 2025 R1, R2, Extended R2, R3, Stray, Special Stray; 2026 R1-R3). Third look vs GGSIPU's own Cutoff Reports: 154 of 167 equal (3 defence groups printed in priority order); 13 differ by design (report = every seat allotted in the round, list = who holds it after), the report's numbers ride on those rows (`report`). Gaps noted: 2024 R3 (no separate list), 2026 Stray, Special Stray (no list posted). The MCC note "STATE:Delhi" now also names GGSIPU's own counselling (history kept) |
| 1.2.26 | Gujarat 2026 (official files, mirror copy) | gj.py (ACPUGMEC merit-wise allotment lists R1-R4 from the exampath.in mirror (Crystal Reports originals, ACPUGMEC header); two word-position reads, lines clustered by height; merit / category-merit numbers overlap long names in the PDF itself, so the compared fields are every field the build uses) + gj_cut.py | covered: build `gj-20261214-083749` (1,137 cutoffs, AIR from the "AIQ Rank" column, GQ / MQ / NQ / LQ (NHL, SMIMER local quota)). Checks: R1 holders within the R1 seat matrix (317 groups), AIR vs NEET score never out of order (all 24,586 rows), third look vs ACPUGMEC's Last Merit R1-R2: 189 of 189 (2 equal the earlier round's merit: candidate moved / left, traced). Gaps noted: 2026 R5, R6 (only on ncode.in). 2024, 2025: year-missing notes (ncode.in only, not archived) |
Sources found 14 Dec: exampath.in/downloads/neet-ug/<state> mirrors official 2026 files for Karnataka, Rajasthan, Assam, J&K,
Manipur, Meghalaya, Sikkim, Arunachal, Tripura, Odisha, Uttarakhand, Punjab (+ "cutoffs-2024-2025"), AP and others
(data/exampath.json). neetugguidance.in carries aggregator tables (2025 HTML, 2024 PDFs) for most states (ngg.py).
claude.py: claude-sonnet-5-5 through the Emergent key, temperature 1 only; every call logged in data/ai_calls.jsonl.

| 1.2.27 | Karnataka 2026 (KEA, exampath mirror) | ka.py (MBBS / BDS R1, R2, R3, Stray: two word-position reads, every list agrees) + ka_cut.py | covered: build `ka-20261214-094333` (7,314 cutoffs). Kept-seat rows ("Round-1 Reported", "Not Upgraded") found in an earlier list at the same course code (227 had their category moved up by KEA, e.g. 3BG -> GM: counted apart). Seat matrix: every college within it except M020 (150) and M091 (200), which hold 50 more in Round 1; the matrix was read by the table finder and again by Claude (both 150 / 200): the two official files differ, recorded in the build |
| 1.2.28 | J&K, Tripura, Arunachal, Meghalaya 2026 (exampath mirror) | tabstate.py (one reader for "one table per page" lists: header words map to fields, two table-finder reads; scanned lists read from page pictures by Claude twice, a third read settles a page where they differ; serials may restart per college / quota section) | covered: `jk-20261214-093340` (305 cutoffs, UT rank as printed; R2 + Special Mop-up scanned), `tr-20261214-094146` (R1 scanned), `ar-20261214-094150` (R2 prints no category: taken from the candidate's earlier row; Stray-2 not used: the scan prints shortened college names, noted), `ml` build (PA Sangma Int. Medical College, every list scanned). Audit (audit.py: 50 random cutoffs per round, closing rank looked up on its source page): every text page found, scanned pages skipped (Claude reads) |
| 1.2.29 | Sikkim | three looks at SMIMS's lists (general, management, North-East; R1-R3): application number, name, result only, no rank | note `STATE:Sikkim` (no-data, with the reason) |
Coverage (coverage_now.py, the gate's own rule), 14 Dec 2026 ~09:50: 22 of 36 (19 data + Sikkim, Ladakh, Lakshadweep notes).
Still open: AP, Assam, Goa, MP, Manipur (scans being read), Mizoram, Nagaland, Odisha, Punjab, Rajasthan, Uttarakhand, A&N,
Chandigarh, DNH&DD. Orphan cutoff rows from three crashed builds (ml-20261214-092748, and the first tr / ar tries) have no build
record, so nothing reads them; kept (no deletion).


| 1.2.30 | Manipur 2026 (exampath mirror) | tabstate.py "mn": every list is a phone scan (Adobe Scan OCR text, not trusted), read from its pictures by Claude twice; short names mapped from the Round 1 seat matrix (RIMS, JNIMS, SAHS, CMC, "RDC, Guwahati") | covered: `mn-20261214-095645` (92 cutoffs; AIR printed; category = the candidate's own, the lists print no seat category: said on each row) |
- Readers fixed 14 Dec: Assam (each page's first selection sits in the heading cell; pdfplumber's rules stop short of a tall
  last row: vertical edges drawn full height), Odisha (rows whose application no. is on no merit list are counted on their
  group, `held_no_rank`, not ranked; gaps get round-missing notes), Rajasthan (compared fields = the build's; serials may
  be printed out of order), Karnataka (category moved up at the same course code counted apart).
- Uttarakhand: open. Its broadsheets' wrapped cells begin above the row rule; pdfplumber drops that line (institute names),
  a raised-cell variant both loses and gains lines: no second free reader agrees yet. Not built.
- Nagaland (dte.nagaland.gov.in answers): 2024 provisional selected (scan, marks + college, no AIR), 2025 provisional /
  revised selection (text, state rank + marks + course), 2026 nominated list (scan) in data/nl/pdf; seats are 1-2 per college
  across India (central pool nominations) + NIMSR 85. Not built yet (rank kind would be the state merit rank).
- Mizoram: dhte.mizoram.gov.in answers 403; archive has 2024 merit lists and a CSAB (engineering) list only; no MBBS
| 1.2.31 | A&N, Chandigarh, DNH&DD (unofficial) | an_unof.py (A&N: aggregator's 2026 UT-quota table by A&N category and round + its 2024 / 2025 PDF, two reads equal; 2025 scores on NTA's rank-to-marks band, 2024 scores on the line through their neighbours: Category 3A 2024 "AIR 501270, 242 marks" held out, its neighbours put it near 342) + ut_unof.py (Chandigarh, DNH&DD: aggregator's 2024 UT-quota table; 2025 / 2026 year-missing notes saying where they were looked for) | covered: `an-20261214-103224` (29 rows), `ch-20261214-103706`, `dn-20261214-103710` (2 rows each: thin). ANIIMS's NMC "students admitted 2025-26" list (data/an/pdf) mixes All India and UT seats unmarked: not used. (data/an/pdf/20250823903698405.pdf is a West Bengal list found by search: not A&N, unused) |
| 1.2.32 | Goa, Mizoram, Nagaland | DTE Goa: merit lists only (no UG allotment list, none archived); DHTE Mizoram: 403, archive holds merit lists / notices only; DTE Nagaland: lists print NEET marks (and a state merit rank without college), never a rank beside the college | notes `STATE:Goa`, `STATE:Mizoram`, `STATE:Nagaland` (no-data, each with the reason and where it was looked for) |
Coverage 14 Dec ~10:40: 28 of 36 (23 data, 5 notes + Goa / Mizoram / Nagaland / Sikkim / Ladakh / Lakshadweep... see coverage_now.py).
Still open: AP, Assam, MP, Odisha, Punjab, Rajasthan (readers running), Uttarakhand (second reader).

  allotment list found for 2024-2026.
| 1.2.33 | Gujarat, Karnataka, Rajasthan, J&K, Tripura 2024 / 2025 (unofficial) | ngg_unof.py (aggregator's state "Cutoff" page, data/ngg/<n>.json, two reads equal; college-wise tables only; every college matched by words + a hand-checked FIXED list, the full map in data/<st>/ngg_map.json; 2025 scores checked on NTA's rank-to-marks band, 2024 on NTA's 2024 points + neighbours) + ngg24.py (the aggregator's 2024 PDF, PyMuPDF vs pdfplumber, values compared after pairing; page frame rectangle dropped for pdfplumber) | `gj-20261214-115104` (2025: 130 values, private colleges only; 2024 note: the aggregator's "2024" PDF holds 2023 / 2018 college tables only), `ka-20261214-114938` (2025: 302, 2024: 211), `rj-20261214-115037` (2025: 402, 2024: 40), `jk-20261214-115413` (2025: 118 male / female, 2024: 18 category closers; NEET AIR, unlike JKBOPEE's UT rank of 2026), `tr-20261214-115414` (2025: 19). Held out as aggregator slips: KA 2025 Rampure GMP R3 1055818/460, KA 2024 Sapthagiri GMP R2 487252/348, RJ 2025 ESIC Alwar OBC 5759/556 and American Intl. SC 122805/127, JK 2025 Handwara OBC-F 237352/479; RJ 2024 JNU "1389253 OBG" left out. Word matches that were wrong and are now pinned: Mysore MC (not JSS), ESIC Gulbarga (not Rampure), RNT MC (not Geetanjali), Jaipur National University (not NIMS) |
- 14 Dec ~12:00 fixes: Punjab R1 page 7 (PyMuPDF joins roll no. + name headings: roll = the cell's leading digits); Punjab NRI row whose
  roll no. is on no published NRI merit list (13.08, 15.08, 2nd round): kept, no rank, left out of cut-offs and counted
  (`nri_rows_without_rank`); summaries re-read before each write in ap.py / pb.py / uk.py (parallel runs had overwritten
  each other's entries). Uttarakhand: pdfplumber's letters placed by their own baseline (the embedded Cambria's descent
  drops them ~10 pt): first 40 pages of 2024 R1 agree cell for cell; all 13 lists queued. AP: 2024 CQ MBBS R2's ten
  doubled rows were an older reader's (re-read: 3649 rows agree); college name printed between two tables (MQ BDS R1
  p22), heading "NEET" for the score (CQ BDS R3), seat code "B1--(1)". MCC 2024 marks: NTA gives 2024 no marks bands, so
  marks exist only for ranks <= 124 (715+): not a fault.
- 14 Dec ~13:30 national audit (audit_all.py: every authority's newest ok build, 50 random cutoffs per year + round, closing
  rank looked up in its source; results in wc_college_audits): HP's ranks come from AMRU merit lists by application no., so
  the audit follows that chain (application no. at the closing serial on the allotment page -> its merit-list row prints the
  rank): 411 + 49 printed + 1 one-seat scan list (fixed). Odisha 2025 the same chain without serials (an application no.
  whose merit-list row prints the rank is in the list); Odisha's four 2025 merit lists now kept as merit-list documents.
  UP 2026: the college pages are not kept (names), so the audit asks upneet.gov.in again: 203 of 203 rows print the rank
  (pages have moved on since, rows unchanged). WB 2026 R3 / Stray (Type3 fonts, no text layer) read through the checked
  glyph table: found. TN ranks with letters ("138A") compared as printed. Manipur / Meghalaya / part of J&K and Tripura are
  scans read by Claude: skipped by this audit (still to be checked another way). Builds that keep no page are checked in the
  whole document (weaker): MH, KL, KA, TN, TG, WB, UP (aggregator part), OD.
- Readers fixed: PyMuPDF's table finder asks a layout model first and drops a ruled table the model misses (UK 2024 R2
  page 86) or rebuilds it from words joining columns (AP 2025 MQ Special Stray): readhelp.mu_find / uk.a_tables fall back
  to the ruled lines. UK 2025 R1: two 4.2 pt lines 5.3 pt apart interleaved by PyMuPDF ("H Sim ciea nla ..."): such a cell
  is read again from the page's words. AP 2025: heading cells pdfplumber leaves out where rules are short (filled from the
  words in that column), headings printed over two rows ("NEET" / "RANK", "Local" / "Area") joined, heading printed twice,
  "SC1 / SC2 - CON" converted seats without gender. MP 2025 R1-first: a long name's clipped last letters in the AIR / score
  cells ("RATHOR" | "E 5494"): letters dropped, digits kept, counted (name_spilled_into_numbers).
- 14 Dec ~14:00: tesseract (free OCR, 300 dpi grey, sparse text, one thread; sideways scans turned) now checks the scanned
  rows Claude read: J&K 79 / 79, Meghalaya 18 / 18, Tripura 27 / 27 found on their pages; Manipur being re-checked
  (sideways Stray scan). Odisha 2025: 100 / 100 through the merit-list chain. AP reader A now takes PyMuPDF's ruled lines
  first (readhelp.mu_find), the layout model's tables only where a page has no ruled table: every AP list is read again
  with it (jobs_ap_again2.txt). AP 2026 MQ headings "RVSC - RVS,CHITTOOR - 2 - Private" (code first, no college word),
  NCC lists' "NCC Merit / Priority Order" column. Punjab R1 roll no. after a wrapped name. Punjab R3 re-read (an older
  reader had doubled every row).
- 14 Dec ~15:00 builds: Punjab `pb-20261214-145644` ok (1248 cutoffs, 44 colleges; 2026 R1-R5 lists + BFUHS 2024 / 2025
  final sheet, 556 cells). The sheet is a spreadsheet pivot (Max of NEET Rank / Min of NEET Marks) grouped on the typed
  label: 2024 Adesh Bathinda MBBS prints SC twice ("GOVT QUOTA SC", the only spaced label in the sheet, 1218168 / 153, and
  "GOVT_QUOTA_SC" 1164469 / 162): one category split by its typing, so its closing is the larger rank and the lower marks,
  both printed rows kept on the cut-off (printed_rows); the same label printed twice would still be held out.
  "Government" (R1's word) = GOVT. Uttarakhand `uk-20261214-145903` ok (1068 cutoffs; 2024's "ALL INDIA QUOTA SEATS" =
  2025's "ALL INDIA OPEN QUOTA SEATS", the same five private colleges -> UK-OPEN, printed quota kept; OBC(NCL)(OPEN) as
  printed). Andhra Pradesh `ap-20261214-145911` ok (14467 cutoffs, 55 colleges, 66592 rows; MQ lists' seats = B1, B2, C,
  CA-SF, CA-NRI and the "-L" seats). AP third look, 2024 CQ MBBS last-rank sheet: 247 of 271 cells equal the highest AIR of
  Phase I-III general seats; the other 24 all print a higher rank than R3 holds (e.g. ASRA BCE 155776 vs 147238): the
  Special Stray round, whose list is not posted (gap note), is the likely later seat. Earlier attempts (pb-..145125 /
  145322, ap-..145755 / 145831, uk-..145719 / 145757) kept, not ok.
- 14 Dec ~15:20 audits (audit_all.py, 50 random per year + round): Punjab 280 / 280 (R1's ranks via the merit list: merit
  no. on its page -> that merit-list row prints the rank; NRI: roll no.), AP 930 / 930 and Uttarakhand 541 / 541 found on
  their pages; HP 461 / 461 (412 by the application no. chain, the one-seat 2025 Stray-4 notice included); Delhi 2024 R2
  (scanned list) 25 / 25 by tesseract on its page (pages without text now go to OCR). Every authority's newest ok build
  now has no audit failure or skip. Punjab 2026 R6 (pending) is now a round-missing note like other states' pending rounds.
- 14 Dec ~15:30 Madhya Pradesh `mp-20261214-152900` ok (3535 cutoffs, 48 colleges, 2024-2026 R1 / R2 / MOP UP + 2025 court
  round; 35749 seat rows). Third look: all 3288 groups equal DME's own opening / closing tables, each table held to the one
  way it counts (read from the tables): "split" (every holder; 2025 MOP UP prints a group twice by need-to-report YES / NO)
  or "new" (2024 R2 / MOP UP, 2025 R2, 2026 R2 / MOP UP: the round's new seats only; 2026 prints NEED_TO_REPORT_STATUS
  = YES, now kept on the table rows). SN seats: DME's tables count every holder under domicile YES (a few holders print
  "NO"): quota MP-DOMICILE, candidate domicile kept on the cut-off. 2024 / 2025 tables print domicile Y / N. NOT
  ALLOTTED rows (Round 1 lists every candidate) left out. Audit 454 / 454 found on their pages.
- Coverage (coverage_now.py, the release gate's rule): MCC + 30 states / UTs with data, 6 by sourced notes, 0 gaps, 0 none.
  The app's five college tools stay SOON: CollegeSoon.tsx shows SOON for all five whatever the gate says (no change made
  to the app); the backend gate (tools_open) now reads complete. Open before any release: the inherited list below.
- 14 Dec ~15:45 Gujarat 2024 now official files: ACPUGMEC's own 2024 Crystal Reports files (host medadmgujarat.ncode.in
  unreachable, no Internet Archive copy) found unchanged in frenzet.com's uploads (wp-content/uploads/2024/08|09|10/):
  R1 + R2 merit-wise, R3 institute-wise, R1 institute-wise. gj.py: LISTS24 + read_inst (institute-wise: college heading
  line, PwD seats printed "PH" = GQ as the merit-wise lists and the count tables hold them; pdfplumber at x_tolerance
  1.5, its default joins "EWPH" + "PH"); both reads agree on every row of all four (6958 / 7792 / 7892 / 6958); R3 and
  R1-INST: serials and every college's own count table equal. gj_cut.py: 2024 R1 merit-wise = institute-wise (6958 of
  6958), score order holds; SILMED (2024 only, not in the 2026 matrix) named as printed. `gj-20261214-154236` (official,
  2024 + 2026) -> combined `gj-20261214-154253` ok (2291 cutoffs: 2024 R1-R3 1024, 2026 R1-R4 1137, 2025 aggregator 130);
  notes: 2024 "year-source" (which host, how checked), round-missing 2024 R4 / R5 / R6. Audit 400 / 400. 2025 files not
  found on frenzet (2025 / 2026 paths probed) or in the news pages that link them: 2025 stays the aggregator copy.
- 14 Dec ~15:55 Odisha 2024 (od24.py): found by search on OJEE's own file store (ojee.nic.in's S3WaaS CDN, not linked from
  its MBBS/BDS page): OJEE/0620 (03-11-2024) consolidated admitted list after the spot / stray round (NEET AIR, category,
  WEB / SPOT/STRAY; 1863 rows, both reads agree, serials per college, no AIR twice), whose 129 SPOT/STRAY rows equal OJEE/0619's
  own spot list row for row; its 06-11-2024 re-issue (3 seats out, 2 in) is kept but not used: its two reads differ (garbled
  DRIEMS cell, a missed row) - the groups it touches carry `reissue_differs`. Round 1 / 2 provisional lists kept as documents
  (state common rank only, no AIR). od_cut.py: 2024 "FINAL" (final admitted, all rounds) groups, categories as the 2024 list
  prints them (UR, UR_GC, SC_PC ...: `cat_scheme` for review against 2025-26's OPNO coding); 2024 R1-R3 notes say what was
  found. `od-20261214-155452` ok (1139 cutoffs).

- 14 Dec ~16:40 Odisha 2024 rounds 1-3 (od.py): the store's file names are dated (uploads/YYYY/MM/YYYYMMDDnn.pdf);
  trying every name over 26 Aug - 10 Nov 2024 (HEAD requests, one try each) found: R1 provisional 25-08 (2024082595),
  R2 provisional 24-09 (2024092459), R3 provisional OJEE/0566 16-10 (2024101663; 2024101645 the same with a title typo),
  R3 final OJEE/0587 23-10 "Final Allotted/Reported candidates after 3rd Round" (2024102359), and the state merit lists
  20-08 (2024082156, re-issue 2024082539), revised 11-09 OJEE/0481 (2024091180) and 10-10 (2024101043; its twin 2024101095
  prints names: not kept). The round lists print the state common rank only: the NEET AIR is the merit lists' for the same
  application no. (in memory), and the printed state rank must equal the same merit row's ("5160.1" ranks: candidates
  added on a revised list). Both reads agree on all four (1813 / 1809 / 1849 / 1838 rows), every application no. found,
  every state rank equal, no number with two AIRs. Cross-check: OJEE/0620 prints AIR itself: 1857 of its 1863 application
  nos. have the same AIR on the merit lists, 0 differ, 6 (spot round) on none.
  od_cut.py now keeps OJEE's three seat kinds apart: "State Quota", "State Quota (SGS)" (Govt.-school seats: quota "SGS",
  or "SG" in 2024 R2's own column) and "NRI Quota" (2025 / 2026 groups had mixed them under one category: fixed for all
  years). `od-20261214-163842` ok: 2072 cutoffs, 2024 R1-PROV / R2-PROV / R3 (final; R3-PROV kept, replaced) + FINAL,
  2025 R2 / R3-PROV, 2026 R1-R3 / SPOT / STRAY; only gap 2025 R1. The 2024 R1-R3 notes now say "list found" (kind
  "round-source", old text in history). Audit 468 / 468 (50 page, 250 merit-list chain, 168 document).
- 14 Dec ~16:47 AP third look 271 / 271 (was 247): the 24 differing sheet cells were all special seats converted to
  general ("... - PH - G - CON", 2024 R3) and the two minority seats (NIMR, FIMS). ap_cut.py now keys a converted seat
  apart ("BCE-PH-G-CON", not with the PH seats it was printed as) and the third look counts converted and minority
  seats as the sheet does. `ap-20261214-164721` ok (14,485 cutoffs); audit 930 / 930 found on their pages.
- 14 Dec ~16:50 Gujarat 2026 Round 5 (special stray): ACPUGMEC's Crystal Reports original found on omeducare.in
  (UG/images/1794211789.pdf); the same host's Round 3 copy is byte for byte exampath's Round 3. 91 rows, both reads agree,
  score order holds. `gj-20261214-165034` (official) -> combined `gj-20261214-165036` ok (2329 cutoffs); 2026 R5 note now
  "round-source". Still not found anywhere but the unreachable official host (no Internet Archive copy): 2026 R6 (BDS),
  2024 R4-R6, every 2025 list (cusmc.org has one college's 2025 Round 3 institute-wise page only, re-saved: not used).
  Audit 438 / 438.
- 14 Dec ~16:58 reviews: Punjab 2024 Adesh Bathinda SC: the cut-off sheet is a pivot on the typed label, so "GOVT QUOTA SC"
  (1218168 / 153) and "GOVT_QUOTA_SC" (1164469 / 162) are one category split in two; the cut-off keeps the larger rank /
  lower marks and both printed rows (`printed_rows`, `combined`): consistent (higher rank, lower marks). Meghalaya: the
  E11000 worry is closed: one build, every one of its 220 rows (R1 123, R2 48, R3 24, Stray 25) sits in one of its 18
  groups (held counts add up); only PA Sangma International Medical College's lists exist; "Sc/Ost" (R1) and "Sc/Ost
  Category" (R2) are the lists' own two labels for one group (for review). Delhi third look: 13 differences, all the
  report counting every seat allotted in the round vs the list showing holders after it (2026 R3 list is 09-11, report
  08-10); the report's numbers ride on those rows (`report`). exampath.in has 2026 files only (2024 / 2025: 404 for
  every state slug tried). Tripura's S3WaaS store has no dated 2024 names on the days tried.
- 14 Dec ~16:57 Assam 2025 Round 5 (BDS vacant seats, Internet Archive copy of DME Assam's file): assam.py now reads
  the 11-column layout (PWD and char area apart, remark "Newly Alloted" / "Retained" after the college name, kept on the
  row). 102 rows, both reads agree, checks clean; 2025 / 2026 Stray re-read unchanged. `as-20261214-165712` ok (426
  cutoffs); 2025 R5 note now "round-source"; audit 190 / 190. Other Archive files in data/as/wb checked: NEET PG,
  paramedical and pharmacy notices (not MBBS/BDS); 2025 R1-R4 still not archived.



- 14 Dec ~17:20 Manipur 2025 (and 2026's Round-5 special stray): DHS Manipur's own two sites hold the 2025-26 lists
  (manipurmc.mn.gov.in/media, manipurhealthdirectorate.mn.gov.in/uploads/news; kept in data/mn/pdf25, data/mn/dhs).
  tabstate.py now takes official entries per state (CFG["mn"]["official"]: year, file, pages, columns, order of the first
  column, quota fixed per list; claude.read_page takes a turn for a table scanned on its side). R1 State Govt quota is a
  text PDF: both code readers agree on 374 rows (the candidate's own category column is not kept: pdfplumber reads 2 of
  its cells with a stray letter; the seat category is used), state rank and AIR rise down the list. Scans (R1 SAHS
  Management / NRI, R2, R3 Govt / Management, Stray Govt / Management, Special Stray Govt / Management, 2nd Special
  Stray, 2026 Round-5): Claude read each of 15 pages twice, every pair equal (30 calls), merit / serial order and AIR
  order hold; tesseract (300 dpi) shows all 329 of those AIRs on their pages (mn_ocr_check.py -> ocr_check_2025.json).
  2025 groups keep the seat category, a special-category holder apart ("UR (PWD)", "OBC-M (DEFENCE)"). RDC Guwahati's
  college record now says Assam. `mn-20261214-171927` ok: 173 cutoffs (2025: 78, 2026: 95 = the 92 before + 3 Round-5
  BDS); 2025 note now "year-source"; gap noted: 2025 R2 SAHS Management (no list on either site). 2024 stays missing with
  the reason: counselling held in person, no allotment list published, no stray round (DHS notice 29-10-2024).
  Audit 173 / 173 (33 page, 140 OCR).
- 14 Dec ~17:30 Assam 2025 Round 1: DME Assam's selection list sits inside an Internet Archive copy misnamed
  "admission_notice_neet_ug_2025_1st_online_counsessling.pdf.pdf" (163 pages: a scanned notice, then the list "page 1 of
  162"); kept in data/as/wb. Both code readers agree on 3122 rows, checks clean. `as-20261214-173008` ok (537 cutoffs);
  audit 240 / 240 on their pages. Still missing: 2025 R2-R4 (not archived), 2024. One other Archive file was NEET PG: not used.
- 14 Dec ~17:33 Meghalaya 2026 state quota (DHSMER's own site, meghealth.gov.in/news.html): Round 1 nominations (5607, 8 pages)
  and the recounselling list (6101, 11 pages), 205 rows each (R1 156 seats / 49 waiting list; recounselling 150 / 55).
  Scans: Claude read each page twice (equal; third read where they differ). Waiting-list rows hold no seat (no cut-off);
  a rank twice counts only among seat holders of one course / college / category; the one AIR printed out of order
  (548305 at 312 above 545001 at 313) is the authority's own and kept. Seats lie in colleges all over India (state kept from
  the list; names cut at a page foot joined: RIMS Imphal, Dr V.M. Solapur, Darbhanga). `ml-20261214-173302` ok (169).
- 14 Dec ~17:55 second reader on every scan read by Claude (mn_ocr_check.py <st>, all scan entries incl. mirror copies;
  a page printed sideways is read in each turn): J&K 327 / 327, Tripura 435 / 435, Manipur 999 / 999 ranks seen by
  tesseract. Meghalaya 629 / 630: SQ Round 1's narrow rank cells wrap ("18927" over "9"); 139 seen whole, 14 as a wrapped
  cell, 52 seen to their first line only (tesseract cannot read the lone last digit: a printed 2 read as 9, so that pass
  is not used): 51 of those are whole, with the same score, in the recounselling list (205 / 205 seen whole). One stays
  unsettled (p5 #41, AIR 454485, 338, RIMS Imphal Garo): tabstate.py build now keeps out of the cut-offs every scan row
  whose rank no second reader confirms, and will not build a scan not checked at all. New builds (nothing removed):
  `jk-20261214-175520` 311, `tr-20261214-175521` 97, `ml-20261214-175522` 169 (1 row held), `mn-20261214-175523` 173.
  audit_all.py counts a wrapped / other-list confirmation apart. Audit: J&K 180, Manipur 173, Tripura 97, Meghalaya 118:
  all confirmed.
- 14 Dec ~18:48 Arunachal Pradesh 2024 and 2025 (and 2026's later rounds): DHTE Itanagar's own site (apdhte.nic.in,
  JEE_dhe_24/25/26.htm) holds every PCB-group list; kept in data/ar/dhte/24|25|26. The mirror's 2026 R1 / R2 files are
  byte for byte DHTE's R-1 / R-2; its "stray-2" file is DHTE's Stray Round-2 list of 12-10-2026. New ar_dhte.py:
  text lists read by both code readers (they agree); every row tied to the year's state merit list (Cat-I = APST,
  Cat-II = Non-APST, brochure 2025; both readers): its AIR must sit at its printed merit no. with its marks; 2025 Round 2
  prints no AIR: the merit list's at its state rank, marks agreeing; 2026's later lists number on the consolidated merit
  list; "(A)" numbers are the 2024 additional registrants (their own lists); decimals ("16.1") added later (category from
  the section). PWD: the list's own column (the seat: 2025 R1 leaves it blank for 2 PWD candidates on general seats in
  merit order), else the Round 1 seat, else the merit list. Scans (2024 spot / special / 25-10 allotment, 2026 spot and
  12-10 Stray-2): Claude reads only the pages tesseract shows with an MBBS / BDS seat (7 of their 12 pages; readings kept in
  data/ar/scan_reads), tesseract confirms every rank (mn_ocr_check.py ar). Short / town names ("RIMS", "Raigarh",
  "Lucknow") map to one college each (tabstate.ar_college) and must be colleges of the year's R1 / R2 lists or of DHTE's
  circular of 08-09-2025 adding seats (scan: tesseract shows each name). Held, not used: 2024 25-10 list #172 prints AIR
  302237, the merit list (and R1 / R2) 297284 for that merit no. 2026 category now APST / NON-APST (+ PWD) for every
  year (was GENERAL / PWD, mixing both), one code per college (R2 had split TRIHMS / RIMS / Agartala in two).
  Rounds: 2024 R1, R2, spot, special, 25-10; 2025 R1, R2, spot, stray, 30-11 (no MBBS/BDS); 2026 R1, R2, spot, Stray-1
  (none), Stray-2 (28-09 none, 12-10: 4 seats). `ar-20261214-184829` ok: 96 cutoffs, years 2024-2026, no gaps (old 2026
  STRAY_2 note now "round-source"). Audit 96 / 96 (69 page, 21 OCR, 6 merit list by state rank).

- 14 Dec ~19:13 J&K 2024 and 2025: JKBOPEE's notification index (Internet Archive copy, and jkinfo.in's copy of it for
  2025-26) gives each list's nid. 2024 (Internet Archive copies of JKBOPEE's own files, data/jk/wb): R1 (UG-NN-93, 1108
  rows), R2 (109-BOPEE, 201; its corrigendum of 16-09-2024, nid 16358, applied: #87, UT rank 1502, GMC-Doda not
  GMC-Handwara), 3rd/mop-up (144-BOPEE, 72), special stray (151-BOPEE, 12: no serial column, upgraded block only),
  BDS special stray (175-BOPEE, 6). nid 16297 (provisional merit list) is cut at 1 MiB in the Archive: not used. 2025: the
  site does not answer and the Archive kept nothing; copies of JKBOPEE's files on other sites (this state only): R3
  (157-BOPEE, edufever.com copy, letterhead / signature checked, 585 rows) used, its corrigendum (nid 17242) not found
  (said on each row); R1's found copy is the withdrawn list (100-BOPEE, collegedekho) and R2's the list replaced next day
  (135-BOPEE, edufever): both kept in data/jk/copies, unused; R1, R2, mop-up, stray noted as round-missing with reasons.
  One spelling per category (jk_category: "Om" = "OM", 2024 "ST-II/PWD" = "ST2-PWD", 2025 "OM-PWD-L" = "OM-PWD (L)",
  "P & B" = "P&B") and one code per college (2024 / 2025 short codes -> 2026 names: GDC-JMU, ASCOMS-JMU, GDC-SGR were
  split in two; SMVDIME Katra added, 2025 only). Ranks are JKBOPEE's UT rank throughout. `jk-20261214-191337` ok: 625
  cutoffs, 14 colleges, years 2024-2026. Audit 366 / 366 (287 page, 79 OCR).
  Note: tabstate.py lost its `_AR_COLLEGES = [` line in an edit; restored from the compiled copy (the list began with TRIHMS).
- 14 Dec ~19:23 Tripura 2025 (TRMCC's own files, data/tr/pdf; text tables after a scanned notice page): R1 (389), R2 (412),
  R3 (429, every holder), Special Round-3 (509, every candidate R1 to SR3), stray (29; its waiting list holds no seat: a
  heading without an institute column now ends the table). Stray #19: a long name spills into the category cell ("ASH UR"
  / "A UR"): that one-code column is cut to its last word (UR), said in the summary. Categories one spelling ("Ur Pwd" =
  "UR-PWD"; 2026's scan rows had split them); "OP WESM" is printed so (one candidate, three lists). `tr-20261214-192313` ok:
  222 cutoffs (2025: 125, 2026: 97), audit 222 / 222 (195 page, 27 OCR). 2024 still missing (not on TRMCC's site).

- 14 Dec ~19:44 Odisha 2025 Round 1 found on OJEE's own file store (ojee.nic.in's S3WaaS CDN, 2025/08/202508281363731418.pdf;
  edufever.com keeps the same bytes): No. OJEE/0465 of 26-08-2025, candidates who took provisional admission / reported
  after round 1 (application no., state rank, institute, course, quota, allotted category; no AIR). od.py: both reads agree
  on 1343 rows, checks clean; every application no. on the 2025 state merit lists (AIR from there, state rank agreeing).
  `od-20261214-194422` ok: 2242 cutoffs, no gaps (2025 R1 note now "round-source"). Audit 518 / 518 (50 page, 300 by
  application no. -> merit list, 168 in document).
- 14 Dec ~19:50 Assam 2025 R2 / R3: DME Assam's files are named (admission_notice_after_2nd_round_online_counselling_
  session_2025.pdf, admission_notice_result-_after_3rd_round_online_counselling_session2025.pdf) but the site does not
  answer, the Internet Archive has neither, and no copy was found (edufever / shiksha pages carry pictures only): gaps stay.
  Gujarat 2024 R4-R6 / 2026 R6: ACPUGMEC's archive page (medadmgujarat.org/ug/Archive_MD_2024.aspx) answers and names the
  files, but they sit on medadmgujarat.ncode.in (no answer, nothing archived): gaps stay. Delhi's 13 report differences
- 14 Dec ~19:54 Tripura 2024: DME Tripura's own files (dme.tripura.gov.in, no answer from here), Internet Archive copies
  found by listing the Archive's captures of its 2024-08..12 upload folders: Round 1 (29-08-2024, 383 rows), Round 2
  (26-09-2024, 143: the round's new seats and upgrades), stray (02-11-2024, 104). PyMuPDF's layout model found tables on a
  few pages only; tabstate.py now reads with readhelp.mu_find (ruled lines first), and every J&K / Tripura text list was
  re-read: all unchanged, both readers agree. 2024 cells wrap inside words ("Governm ent"): one code per college for every
  year (tr_college), the college's own state kept (RIMS Manipur, RDC Assam, KGDC Uttar Pradesh). The 2024 lists name two seat
  kinds in the institute cell: Santiniketan's seats at the Government Medical College fee and seats for other states'
  domicile: kept as category suffixes GOVT-FEE / NON-DOMICILE (2025-26 lists do not split them); "Persons With
  Disabilities" = PWD; "Ex-serviceman" kept as printed. `tr-20261214-195427` ok: 292 cutoffs, 7 colleges, years 2024-2026,
  no gaps. Audit 292 / 292 (265 page, 27 OCR).

  stay as reviewed (report = every seat allotted in the round; list = holders after it; both kept on the row).
- 14 Dec ~20:15 Gate: `wc_college.tools_open` said True (coverage counts sourced year/round-missing notes as whole, and the owner
  switch defaulted to on). The app still showed SOON (CollegeSoon is fixed in the tabs), but the pack API would have served
  with NEET on. Now the five tools open only when coverage is complete AND the owner has turned them on (default closed);
  control room text says so. tests/test_wc_college.py: 6 passed (own test database). Live: complete True, tools_open False.
- 15 Dec ~21:18 Chhattisgarh 2026 Round 9 (Special Stray Round-5): CGDME notice 2400 (14 Dec 2026, Drive file) is the
  allotment list: one MBBS seat, RIMS Raipur, Mgmt, UR-NC, NEET rank 137105 (notices 2399 / 2401: that seat's schedule and
  last date). cg.py both reads agree (1 row). `cg-20261215-211808` ok: 1596 cutoffs, no gaps; the "not out yet" note is
  now kind round-source (its old text kept in `before`; cg_cut.py now does this for any pending round once read).
  Audit 545 / 545. Re-checked 15 Dec: Uttarakhand 2026 SSTRAY2 / BDS-R6 (merit lists only), AP 2026 MQ second stray
  (notifications only), Bihar SSTRAY-2 (advertisements only) still not out; BFUHS answers 403 now.
- 15 Dec ~21:25 Integrity look at every authority's newest ok build: stored cut-offs = the build's own count everywhere it
  reports one; no open > close. Bihar's 583 "same key" pairs are its FEMALE / GENERAL seat types (field seat_type), not
  doubles. Tamil Nadu stores ranks as printed text ("138A": 56 of 9566 carry letters): compared as numbers, open <= close
  everywhere; the college tools must compare TN ranks as numbers (the letter is a tie mark), never as text.
- 15 Dec ~21:23 Jharkhand 2024 Round 2 found on JCECEB's own site (jceceb.jharkhand.gov.in/download/1574.pdf; not on the
  portal or the blob storage): 9 pages, 183 rows (145 MBBS/BDS), both reads agree, checks clean. jh.py takes a full address
  for such a file (src / local). `jh-20261215-212305` ok: 622 cutoffs, no gaps; the 2024 R2 note is now round-source (old
  text kept). Third look (Board's 2025-26 table) 151 / 151 same. Audit 480 / 480.
- 15 Dec ~21:25 Assam 2024 found in the Internet Archive (listing its captures of DME Assam's folder): Round 1
  (admission_notice-1st_counseling_neet-ug2024, 162 pages), 3rd round (21-10-2024, 129), Stray (29-10-2024, 37), extra
  Stray (29); Round 2's selection list not kept (notices only). Same layout as 2025-26 (2024's 11-column lists print no
  remark: the reader takes them without one). Reading.
- 15 Dec ~21:57 Assam: 2024 lists read (both readers agree): R1 3098 rows, 3rd round 2784, Stray 691, extra Stray 600
  (round STRAY2). Two reader fixes, all 11 Assam lists re-read (all agree): (1) the last row of a page has vertical rulings
  that stop short: read A now cuts PyMuPDF's table at its own column edges full height (a_tables), as read B already did;
  (2) a candidate's "Withheld" may sit in the NEET cell. MEANING FIX: a selection printed "EWS --> UR (112) UR -->EWS
  <college>" is, by DME Assam's admission rules, a reserved-category candidate holding this seat on merit as UR (and a UR
  seat of college 112 goes to that category): counted as UR now (field on_merit_from keeps the printed category). Before,
  the first category was taken: 2025 R1 (165 seats) and 2026 R1 (210) sat under EWS / OBC / SC / ST; 2024 R1 77, R3 18.
  `as-20261215-215725` ok: 846 cutoffs, 19 colleges, years 2024-2026; gaps 2024 R2 (not archived), 2025 R2-R4 (not
  archived). Audit 388 / 388.
- 15 Dec ~22:05 After testing agent iteration 236 (gate OK: 6/6 tests, live tools_open False, pack 410/423, never 200):
  backend reads a number's page as src.page or src.page_of_close (wc_college.src_page; no page -> the document link without
  #page, never a crash); POST owner college/tools on=true while coverage is incomplete -> 409 (never armed early; test added,
  6 passed). Odisha: od_cut.py keeps each closing row's page: `od-20261215-220238` ok, 2242 cutoffs, all with page_of_close;
  audit 518 / 518 (218 page, 300 by application no.). Tamil Nadu: tn_cut.py stores open / close as numbers (a rank printed
  with a letter keeps open_printed / close_printed). STILL TO DO before the tools open: the closing row's page in Kerala
  (sl_of_close), Maharashtra (sr_of_close), Tamil Nadu (sno_of_close), Telangana / West Bengal (rank_of_close), UP (row /
  page_row), Karnataka / Rajasthan / Gujarat table rows, Punjab's 556 cut-off-sheet rows (url), A&N / Chandigarh aggregator rows.
- 15 Dec ~22:10 Uttarakhand: the counselling page's two new files (UploadDocs/splstrayround2.pdf, BDSround86.pdf; kept in
  data/uk/pdf) are procedure notices: MBBS Special Stray Round-2 and BDS Round-6 seats were allotted in person at HNBUMU
  (16-11 / 26-11-2026); no allotment list posted. Notes now say so (old text in history): `uk-20261215-221034` ok, 1068.
  Bihar 2026 SSTRAY-2: still only the application notices (Adv. 2026/20, /21). AP drntr and Punjab BFUHS answer 403.
  Gujarat ncode / Assam 2025 R2-R4: no archived copies. J&K 2025: lists only on jkbopee.gov.in (no answer).
- 15 Dec ~22:25 Closing row's page for the states that kept only a serial or rank (owner: every number traceable to its
  document and page). Each list read again from its copy kept in object storage (docs.local; same fingerprint), both
  reads; a list is rewritten only when its rows come out exactly as before (readhelp.again_stored; mh.py / kl.py inline;
  "python3 <state>.py stored"); copies of the old rows kept in data/<state>_before_pages_20261215/. Every list: rows
  unchanged, both reads agree, page added. Builds (all ok, every cut-off with src.page_of_close), audit all "on its page":
  Maharashtra `mh-20261215-221545` 28850 (941 / 941), Kerala `kl-20261215-221927` 7594 (670; kl_cut.py now opens CEE's
  last-rank tables through docs.local, not /tmp), Telangana `tg-20261215-222248` 11977 (733), West Bengal
  `wb-20261215-222249` 3627 (790), Tamil Nadu `tn-20261215-222250` 9566 (825; ranks numbers, printed letter kept).
- 15 Dec ~22:38 Punjab: pb_cut.py keeps the cut-off sheet's page: `pb-20261215-222454` ok, 1248 / 1248 with page, audit
  280 (230 on page + 50 by merit no.). UP: up_ngg24.py keeps each 2024 row's page (702 rows, both reads agree, rows as
  before); up_unof.py copied the WHOLE previous build as "2026 official" (that build was itself an up_unof build): its
  unofficial rows collided (E11000) twice -> runs `up-20261215-222614` / `-222720` stopped before their build record;
  their rows are kept, marked "unusable" (never served: no build record). Fixed: copies only rows whose source is not
  unofficial. DGME UP added a Second Stray Round today (rows dated 15/12/2026, inserted by rank, so later serials moved:
  the audit's 14 "row differs" on the old build). up.py read B now joins "Second Stray Round" + its category cell (private
  colleges leave the cell open); up_cut.py knows it (STRAY2) and takes UP's Round 1 seat matrix from object storage
  (docs.local) when /tmp has none. Re-read all 120 college pages: 15274 rows, both reads agree (old pages kept in
  data/up/2026_before_20261215/). `up-20261215-223803` (2026 official) ok; `up-20261215-223810` ok 2731 cut-offs
  (2026 official 1393, 2024 unofficial 699 with page, 2025 unofficial 639 by table / row); audit 665: 201 on page, 247 in
  document, 217 on the official page asked again, 0 not found.
- 15 Dec ~22:41 Unofficial 2024 PDFs (ngg24.py both reads now carry each value's page; ngg_unof.py keeps it in src):
  Karnataka `ka-20261215-224007` ok 7827 (audit 374 on page + 197 in document), Rajasthan `rj-20261215-224020` ok 3884
  (241 + 59); counts as before (513 / 443 unofficial values). Left without a page, by nature: web pages (UP's own college
  pages: college code + row; the aggregator's HTML tables: table + row; Gujarat's 130, KA / RJ / UP 2025) and A&N /
  Chandigarh / DNH-DD aggregator rows (doc + year + category).
