# A4. MongoDB collections (generated)

**119 collections** named in the code, and the modules that use each.
NeetLive starts with an EMPTY database of its own; never copy JeeLive students, attempts or audits into it.

| Collection | Used by |
|---|---|
| `tejas_abhyaas_pairs` | abhyaas |
| `tejas_abhyaas_reals` | abhyaas |
| `tejas_abhyaas_runs` | abhyaas, yaad_read |
| `tejas_account_deletions` | account_delete |
| `tejas_ai_daily` | astra, ceo, db |
| `tejas_ai_limits` | astra, db |
| `tejas_ai_settings` | astra, smart_imports |
| `tejas_ai_solutions` | ai_solutions, db, mock_solutions, smart_imports |
| `tejas_analysis` | analysis_api, class_stats, db |
| `tejas_attempt_drafts` | attempt_papers |
| `tejas_attempt_timeline` | analysis_api, class_stats, db, timeline |
| `tejas_attempts` | account_delete, attempt_papers, db, phone, pyq, shift_papers |
| `tejas_audits` | db |
| `tejas_bank_pairs` | bank_match, bank_removed, card_join |
| `tejas_bank_reals` | bank_match |
| `tejas_bank_removed` | bank_view |
| `tejas_bank_summaries` | bank_match |
| `tejas_book_allowances` | book_ai, book_imports, book_store, book_worker, db |
| `tejas_book_cuts` | book_cuts, db |
| `tejas_book_mocks` | attempt_papers, book_delete, book_imports, book_replace, book_store, book_worker, chapter_split, db, draft_preview, duplicates, hc_pdf, high_chance, library, live_series, master, question_records, series_admin, structure |
| `tejas_book_page_history` | book_imports |
| `tejas_book_pages` | book_ai, book_delete, book_imports, book_store, book_worker, chapter_split, db |
| `tejas_book_parts` | book_imports, book_store, book_worker, db, master |
| `tejas_book_replace_parts` | book_replace |
| `tejas_book_replace_sources` | book_replace |
| `tejas_book_supplements` | book_ai |
| `tejas_books` | attempt_papers, book_delete, book_imports, book_publish, book_store, book_worker, chapter_split, db, draft_preview, duplicates, hc_pdf, hc_tagbank, high_chance, library, live_series, machine, master, question_records, series_admin, source_repaint, step_guard, storage_health, storage_move, structure |
| `tejas_catalog_exams` | book_imports, book_publish, chapter_split, structure, written |
| `tejas_catalog_sections` | master, structure |
| `tejas_chapter_books` | chapter_books, db, library, master, storage_health, storage_move, structure |
| `tejas_chapter_class` | class_levels |
| `tejas_chapter_stats` | db, misfire |
| `tejas_chapter_uploads` | chapter_books, db |
| `tejas_choice_days` | choice, high_chance |
| `tejas_choice_papers` | choice, db, yaad_fill, yaad_read, yaad_sync |
| `tejas_choice_settings` | choice |
| `tejas_class_entries` | class_stats, db, qa_cleanup |
| `tejas_class_stats` | class_stats, qa_cleanup |
| `tejas_cohort_entries` | cohorts, db, integrity, qa_cleanup |
| `tejas_cohort_snapshots` | cohorts |
| `tejas_cohorts` | cohorts, integrity, qa_cleanup |
| `tejas_content_transfers` | jee_transfer, pyq_import |
| `tejas_cron_receipts` | jobs, machine, seo_indexnow |
| `tejas_draft_previews` | book_delete, draft_preview |
| `tejas_events` | activity, ceo, db |
| `tejas_exam_cards` | exam_cards |
| `tejas_exam_settings` | exam_cards |
| `tejas_files` | db, storage_move |
| `tejas_guides` | db, guides |
| `tejas_hc_ai_daily` | hc_ai_read, hc_switch |
| `tejas_hc_held` | hc_whole, high_chance |
| `tejas_hc_items` | bank_api, db, high_chance, yaad_fill, yaad_read, yaad_sync |
| `tejas_hc_memory` | hc_cw |
| `tejas_hc_pages` | hc_whole |
| `tejas_hc_pdf_removals` | hc_pdf |
| `tejas_hc_settings` | high_chance, levels, yaad_sync |
| `tejas_hc_sheet_marks` | hc_sheet |
| `tejas_hc_sorted` | hc_ai_read |
| `tejas_imports` | db, hc_pdf, high_chance, imports, library, storage_health, storage_move, structure |
| `tejas_integrity_archive` | db, integrity |
| `tejas_invite_contacts` | account_delete, ceo, contacts, db |
| `tejas_jobs` | ai_solutions, book_worker, ceo, db, library, mock_solutions, smart_imports, storage_health |
| `tejas_learnings` | analysis_api, db |
| `tejas_ledgers` | attempts, cohorts, corrections, db, integrity, misfire |
| `tejas_level_settings` | levels |
| `tejas_login_limits` | auth, db, rapid_fire_link |
| `tejas_manual_solves` | db, manual_solutions |
| `tejas_matched_` | matched_store |
| `tejas_matched_reals` | one_solution, seo_pyq |
| `tejas_migrations` | chapter_time, class_stats, library, shift_papers |
| `tejas_misfire_mock_results` | choice, misfire_mock |
| `tejas_misfire_sync` | db, misfire |
| `tejas_misfires` | db, misfire |
| `tejas_mock_books` | mock_books |
| `tejas_my_details` | account_delete, rank_details |
| `tejas_operations` | book_replace, integrity, jobs, levels, machine, master, pictures, question_records, source_repaint, storage_move |
| `tejas_packs` | packs |
| `tejas_phone_limits` | db, names, phone |
| `tejas_phone_profiles` | account_delete, analysis_api, auth, ceo, db, jl_track, me_prefs, names, phone, qa_cleanup, rapid_fire_link, series_board, students, test_accounts, test_pass |
| `tejas_picture_proofs` | master, picture_proof |
| `tejas_preflight` | attempts, choice, db |
| `tejas_profiles` | profiles |
| `tejas_publish_progress` | book_delete, book_publish, master |
| `tejas_question_records` | db, levels, matched_ai, matched_intake, matched_store, question_records, question_tags |
| `tejas_question_reports` | ceo, db, master, question_reports, structure |
| `tejas_question_solutions` | mock_solutions |
| `tejas_question_versions` | question_records |
| `tejas_reviews` | db, reviews |
| `tejas_rf_codes` | db, rapid_fire_link |
| `tejas_rf_links` | db, rapid_fire_link |
| `tejas_saved_tests` | db, exam_navigation, my_tests |
| `tejas_score_versions` | attempts, corrections, db |
| `tejas_section_previews` | structure |
| `tejas_series` | levels, library, question_records, series_admin |
| `tejas_series_board` | db, series_board |
| `tejas_series_board_meta` | series_board |
| `tejas_sessions` | db, integrity, phone, rapid_fire_link, students |
| `tejas_sets` | abhyaas, book_store, ceo, db, exam_cards, hc_chapters, hc_pdf, high_chance, jee_transfer, matched_ai, matched_engine, one_solution, pyq, pyq_import, seo_pyq, storage_health, yaad_sync |
| `tejas_shift_levels` | shift_papers |
| `tejas_site_flags` | app_first, card_student, one_solution, rapid_fire_link, seo_indexnow, seo_pyq |
| `tejas_smart_imports` | db, smart_imports |
| `tejas_smart_keys` | smart_imports |
| `tejas_smart_papers` | db, smart_imports |
| `tejas_smart_questions` | db, smart_imports |
| `tejas_solution_opens` | db, solution_rules |
| `tejas_solution_requests` | manual_solutions |
| `tejas_solution_settings` | solution_rules |
| `tejas_step_hangs` | db, machine, step_guard |
| `tejas_storage_state` | storage_health |
| `tejas_t200_` | t200_store |
| `tejas_t200_banks` | question_tags |
| `tejas_t200_items` | question_tags |
| `tejas_users` | ceo, class_stats, cohorts, db, series_board |
| `tejas_versions` | content |
| `tejas_yaad_cards` | bank_match, bank_removed, card_join, card_student, exam_cards, yaad_edit, yaad_fill, yaad_padhai, yaad_read, yaad_sheet, yaad_sync |
| `tejas_yaad_daily` | yaad_read |
| `tejas_yaad_joins` | card_join, yaad_sync |
| `tejas_yaad_runs` | yaad_fill, yaad_padhai |
| `tejas_yaad_settings` | abhyaas, bank_api, bank_match, bank_view, exam_cards, yaad_fill, yaad_padhai, yaad_sync |
