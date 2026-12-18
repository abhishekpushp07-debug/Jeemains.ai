"""Executable route catalogue built from actual FastAPI routes/dependencies.

No per-request database/global-catalogue dependency. Every mounted API operation
must have a reviewed local contract entry; unknown operations fail startup.
"""
from dataclasses import dataclass
from fastapi.routing import APIRoute
from .request_contracts import MODELS, EmptyPayload

# owner boundary, workload tier, current idempotency behavior
SPEC = {
    **{f'book_imports.{name}': ('book_owner_private_source', tier, mode) for name,tier,mode in (
        ('listing','normal','read'),('create','control','owner_source_hash_edition'),('read','normal','read'),
        ('part','control','immutable_part_hash'),('complete','control','leased_completion'),
        ('page_list','normal','read'),('page_detail','normal','read'),('page_image','batch','read'),
        ('repair_page','control','lease_page_revision'),('mock_detail','normal','read'),('rules','control','lease_mock_revision'),('confirm_all','control','lease_mock_revision'),
        ('control','control','lease_book_revision'),('allowance','control','owner_explicit_bounded_request_receipt'),
        ('preview_crop','batch','owner_source_region_only'),('map_range','control','lease_range_mapping'))},
    'book_imports.series_list': ('current_released_series_metadata_only','normal','read'),
    'structure.student_exams': ('current_profile_visible_exam_metadata','normal','read'),
    'structure.student_exam': ('current_profile_visible_section_metadata','normal','read'),
    'structure.admin_catalog': ('owner_only_catalogue_structure','normal','read'),
    'structure.create_exam': ('owner_only_hidden_new_exam','control','unique_exam_name'),
    'structure.update_exam': ('owner_only_custom_exam_settings','control','replace_fields_audited'),
    'structure.create_section': ('owner_only_new_section','control','not_idempotent_audited'),
    'structure.update_section': ('owner_only_section_settings','control','replace_fields_audited'),
    'structure.order_sections': ('owner_only_section_order','control','full_set_replace'),
    'structure.admin_section_tests': ('owner_only_section_test_metadata','normal','read'),
    'structure.admin_unplaced': ('owner_only_unplaced_test_metadata','normal','read'),
    'structure.order_tests': ('owner_only_test_order','control','full_set_replace'),
    'structure.update_test': ('owner_only_test_placement_no_content_change','control','replace_fields_audited'),
    'structure.overview': ('owner_only_publishing_overview','normal','read'),
    'integrity.report': ('owner_only_integrity_counts_no_personal_data','normal','read'),
    'integrity.start_run': ('owner_only_integrity_run','control','single_flight_audited'),
    'structure.held_mocks': ('staff_held_mock_reasons_only','normal','read'),
    'structure.waiting': ('owner_only_ready_to_publish_metadata','normal','read'),
    'structure.publish_ready_items': ('owner_only_publish_ready_items','control','per_mock_request_flag_audited'),
    'book_imports.mock_problems': ('owner_any_reviewer_held_mocks_only','normal','read'),
    'book_imports.fix_question': ('owner_any_reviewer_held_mocks_only','control','lease_mock_revision'),
    'book_imports.cut_question': ('owner_any_reviewer_held_mocks_only','control','lease_mock_revision'),
    'book_imports.mock_page': ('owner_any_reviewer_held_mocks_only','batch','read'),
    'library.library': ('owner_only_library_metadata','normal','read'),
    'master.summary': ('owner_only_publishing_counts','normal','read'),
    'master.fix_list': ('staff_mocks_to_fix_metadata','normal','read'),
    'master.type_mocks': ('owner_only_type_mock_metadata','normal','read'),
    'master.change_status': ('owner_only_mock_status','control','per_item_state_audited'),
    'master.dismiss_upload': ('owner_only_upload_to_library','control','idempotent_flag_audited'),
    'master.retry_pictures': ('owner_only_picture_proof_retry','control','idempotent_recheck_audited'),
    'book_delete.delete_facts': ('owner_only_upload_delete_counts_no_paths','normal','read'),
    'book_delete.delete_upload': ('owner_only_never_published_upload_permanent_delete','control','typed_confirm_idempotent_audited'),
    'chapter_split.read_chapters': ('owner_only_chapter_upload_metadata','normal','read'),
    'chapter_split.page_thumb': ('owner_only_chapter_page_image','batch','read'),
    'chapter_split.save_details': ('owner_only_chapter_names_subjects','control','lease_book_revision_audited'),
    'chapter_split.save_starts': ('owner_only_chapter_starts','control','lease_book_revision_audited'),
    'chapter_split.clear_starts': ('owner_only_chapter_starts','control','lease_book_revision_audited'),
    'draft_preview.open_preview': ('owner_or_reviewer_drafts_owner_live_copy','control','content_fingerprint_private_copy'),
    'draft_preview.preview_status': ('owner_or_reviewer_drafts_owner_live_copy','normal','read'),
    'written.create_written': ('owner_only_new_draft_mock','control','not_idempotent_audited'),
    'written.read_written': ('owner_any_reviewer_flagged_drafts_only','normal','read'),
    'written.update_written': ('owner_only_written_mock_details','control','revision_CAS_audited'),
    'written.save_question': ('staff_written_question','control','revision_CAS_audited'),
    'written.delete_question': ('staff_written_question','control','revision_CAS_audited'),
    'written.upload_image': ('staff_written_mock_photo','control','new_file_each_upload'),
    'written.read_image': ('staff_written_mock_photo','batch','read'),
    'written.paste': ('staff_written_mock_paste','control','revision_CAS_audited'),
    'written.excel': ('owner_only_written_mock_excel_rows','control','revision_CAS_audited'),
    'key_import.import_key': ('owner_only_written_key_import','control','revision_CAS_audited'),
    'key_import.decide': ('owner_only_written_key_decision','control','revision_CAS_audited'),
    'series_admin.public_list': ('public_series_schedule_metadata_only','normal','read'),
    'series_admin.public_schedule': ('public_series_schedule_metadata_only','normal','read'),
    'series_admin.public_history': ('own_series_attempts_only','normal','read'),
    'series_admin.owner_view': ('owner_series_schedule_only','normal','read'),
    'series_admin.update_config': ('owner_future_days_only','control','opened_days_unchanged_audited'),
    'series_admin.assign': ('owner_future_day_only','control','unique_series_day'),
    'series_admin.unassign': ('owner_future_day_only','control','idempotent_clear'),
    'series_admin.fill': ('owner_future_days_only','control','free_days_in_order_audited'),
    'series_admin.clear': ('owner_future_days_only','control','idempotent_clear'),
    'library.archive': ('owner_only_library_move','control','idempotent_flag_audited'),
    'library.restore': ('owner_only_library_restore','control','idempotent_flag_audited'),
    'library.delete': ('owner_only_library_permanent_delete','control','typed_confirm_idempotent_audited'),
    'series_admin.paper_live': ('owner_series_paper_only','control','idempotent_flag_audited'),
    'library.export': ('owner_only_library_export','batch','read'),
    'live_series.fill': ('owner_future_days_only','control','free_days_in_order_audited'),
    'live_series.clear': ('owner_future_days_only','control','revision_CAS'),
    'live_series.unassign_book_mock': ('owner_future_day_only','control','idempotent_clear'),
    'structure.timed_tests': ('owner_only_schedule_metadata','normal','read'),
    'structure.preview_link_status': ('owner_only_section_preview_link_metadata','normal','read'),
    'structure.create_preview_link': ('owner_only_section_preview_link','control','rotates_previous_link_audited'),
    'structure.revoke_preview_link': ('owner_only_section_preview_link','control','idempotent_revoke_audited'),
    'structure.section_preview': ('public_unguessable_expiring_token_titles_order_status_only','normal','read'),
    'reviewers.list_reviewers': ('owner_reviewer_administration','normal','read'),
    'book_imports.series_detail': ('current_released_series_metadata_only','normal','read'),
    'pyq.catalogue': ('authenticated_pyq_metadata_own_attempts_only', 'normal', 'read'),
    'pyq_import.import_status': ('owner_only_pyq_import_status', 'normal', 'read'),
    'pyq_import.import_step': ('owner_only_verified_insert_only_pyq_import', 'heavy', 'leased_resumable_content_append'),
    'attempt_status.status_attempt': ('attempt_owner_header_only', 'live', 'read_conditional_database_time_expiry'),
    'engineering.runtime_status': ('staff_bounded_process_metrics_no_identifiers', 'normal', 'read'),
    'server.ready': ('public_database_readiness_only', 'normal', 'read'),
    'jee_transfer.transfer_status': ('owner_scoped_transfer_counts_only', 'normal', 'read'),
    'jee_transfer.transfer_step': ('owner_fixed_verified_bundle_only', 'batch', 'insert_only_hash_conflict_stop_durable_lease'),
    'series_streak.progress': ('own_live_series_streak_only', 'normal', 'read'),
    'series_streak.my_days': ('own_released_live_day_ranks_only', 'normal', 'read'),
    'series_streak.compare': ('signed_in_own_and_one_board_student_day_scores_names_only_no_phone', 'normal', 'read'),

    'live_series.catalogue': ('public_schedule_metadata_only', 'normal', 'read'),
    'series_days.public_days': ('public_series_days_and_date_words_only_no_personal_data', 'normal', 'read'),
    'series_days.editor': ('owner_series_dates_and_audit', 'control', 'read'),
    'series_days.save': ('owner_future_days_only', 'control', 'audited_one_source_of_truth'),
    'live_series.history': ('own_series_attempts_only', 'normal', 'read'),
    'series_insights.insights': ('own_series_attempts_plus_closed_day_class_totals', 'normal', 'read'),
    'live_series.series_rank': ('attempt_owner_rank_after_day_close', 'normal', 'read'),
    'live_series.studio_schedule': ('owner_schedule_only', 'normal', 'read'),
    'live_series.assign': ('owner_published_fresh_paper_future_day', 'control', 'revision_CAS_unique_date'),
    'live_series.unassign': ('owner_future_day_only', 'control', 'revision_CAS'),
    'learning_progress.journey': ('attempt_owner_original_released_progress', 'normal', 'read'),
    'bitsat_branches.branch_matches': ('authenticated_score_lookup_no_private_record', 'normal', 'read_official_cutoff_snapshot'),
    'historical_rank.historical_rank': ('attempt_owner_released_evidence_gate', 'normal', 'read_no_invented_rank'),
    'my_tests.save_state': ('own_saved_paper_only', 'normal', 'read'),
    'my_tests.save_paper': ('current_published_visible_test_own_bookmark', 'normal', 'unique_user_set_no_attempt'),
    'my_tests.remove_saved': ('own_saved_paper_only', 'normal', 'idempotent_delete'),
    'my_tests.my_tests': ('private_user_filtered_history_and_saves', 'normal', 'read_no_start'),
    'my_tests.compare': ('both_attempts_owned_released_identical_paper_basis', 'normal', 'read'),
    'question_reports.report_priorities': ('staff_distinct_profile_issue_priority', 'normal', 'read'),
    'question_reports.report_group': ('staff_same_question_version_issue_details', 'normal', 'read'),
    'manual_solutions.solve_tests': ('owner_test_selection_only', 'normal', 'read'),
    'manual_solutions.solve_status': ('owner_test_solution_progress', 'normal', 'read_no_dispatch'),
    'manual_solutions.request_solve': ('owner_explicit_selected_test_only', 'bulk', 'request_receipt_and_question_content_identity'),
    'question_reports.my_reports': ('attempt_owner_private_report_receipts', 'normal', 'read'),
    'question_reports.report_wrong': ('attempt_owner_available_question_only', 'normal', 'one_report_per_attempt_question'),
    'question_reports.report_list': ('staff_editorial_issue_review', 'normal', 'read'),
    'question_reports.review_report': ('staff_issue_triage_no_regrade', 'normal', 'idempotent_status_update_audited'),
    'exam_navigation.catalogue': ('current_profile_exam_metadata', 'normal', 'read'),
    'mock_books.list_mock_books': ('staff_mock_metadata', 'normal', 'read'),
    'mock_solutions.attempt_solutions': ('attempt_owner_completed_released', 'normal', 'read'),
    'mock_solutions.review_list': ('staff_ai_review_metadata', 'normal', 'read'),
    'mock_solutions.review_image': ('staff_ai_review_source_crop', 'normal', 'read'),
    'mock_solutions.review_action': ('staff_ai_review_tag', 'normal', 'tag_update_audited'),
    'attempts.unlock_bonus': ('attempt_owner_active_deadline_all_main_answered', 'live', 'set_once_server_seq_CAS'),
    'cohorts.read': ('attempt_owner_released_original_peer_comparison', 'normal', 'read_with_materialization'),
    'cohorts.air_scenario': ('attempt_owner_released_full_jee_scenario', 'normal', 'pure_calculation'),
    'ai_solutions.read': ('attempt_owner_released_question', 'normal', 'read'),
    'ai_solutions.request_solution': ('attempt_owner_released_question', 'bulk', 'deterministic_question_solution_job'),
    'smart_imports.listing': ('owner_only', 'normal', 'read'),
    'smart_imports.set_daily_budget': ('owner_only_explicit_ai_usage_consent', 'critical', 'idempotent_budget_setting'),
    'smart_imports.upload': ('owner_only_rights_confirmed', 'bulk', 'owner_idempotency_key_and_source_hash'),
    'smart_imports.read': ('upload_owner_only', 'normal', 'read_with_bounded_dispatch'),
    'smart_imports.question_list': ('upload_owner_only', 'normal', 'read'),
    'smart_imports.source': ('upload_owner_only', 'bulk', 'read'),
    'smart_imports.clarify': ('upload_owner_only_private_paper', 'critical', 'explicit_rule_clarification'),
    'smart_imports.repair': ('upload_owner_only_private_paper', 'critical', 'source_repair_requires_note_and_recheck'),
    'smart_imports.budget': ('upload_owner_only_ai_work_consent', 'critical', 'idempotent_work_budget'),
    'smart_imports.retry': ('upload_owner_only', 'bulk', 'resume_existing_job_progress'),
    'exam_navigation.history': ('attempt_owner_exam_history', 'normal', 'read_with_expiry_side_effect'),
    'chapter_books.list_books': ('staff_chapter_metadata', 'normal', 'read'),
    'chapter_books.upload_book': ('owner_private_chapter_source', 'batch', 'source_hash_and_request_receipt'),
    'chapter_books.read_book': ('staff_chapter_metadata', 'normal', 'read'),
    'chapter_books.retry_book': ('owner_chapter_processing', 'batch', 'lease_CAS'),
    'chapter_books.preview_chapter': ('staff_chapter_content', 'normal', 'read'),
    'chapter_books.chapter_asset': ('staff_private_chapter_source', 'normal', 'read'),
    'chapter_books.publish_book': ('owner_verified_chapter_publication', 'control', 'per_set_once_same_validity'),
    'chapter_books.chapter_live': ('owner_chapter_admission', 'control', 'revision_CAS'),
    'chapter_books.public_exams': ('public_chapter_metadata', 'normal', 'read'),
    'chapter_books.my_exams': ('current_profile_chapter_metadata', 'normal', 'read'),
    'imports.template': ('staff_template', 'normal', 'read'),
    'imports.list_imports': ('staff_imports', 'normal', 'read'),
    'imports.create_import': ('owner_private_sources', 'batch', 'request_uuid_fingerprint'),
    'imports.read_import': ('staff_imports', 'normal', 'read'),
    'imports.retry_import': ('owner_imports', 'batch', 'lease_CAS'),
    'imports.error_report': ('staff_imports', 'normal', 'read'),
    'imports.import_asset': ('staff_imports', 'normal', 'read'),
    'imports.schedule_import': ('owner_immutable_import_publication', 'control', 'insert_or_revision_CAS'),
    'imports.toggle_live': ('owner_import_admission', 'control', 'revision_CAS'),
    'reviews.save_review': ('attempt_owner_private_post_release_notes', 'normal', 'question_version_revision_CAS_body_receipt'),
    'reviews.expected_value': ('attempt_owner_released_rules_only', 'normal', 'stateless_hypothetical'),
    'attempts.solution_consulted': ('attempt_owner_released_solutions', 'normal', 'set_membership_idempotent'),
    'timeline.flush_timeline': ('attempt_owner_active_or_10_minutes_after_close', 'live', 'device_cursor_append_once'),
    'analysis_api.read_analysis': ('attempt_owner_released_totals_of_others_only', 'normal', 'read_with_materialization'),
    'analysis_api.analysis_questions': ('attempt_owner_released', 'normal', 'read'),
    'analysis_api.report_pdf': ('attempt_owner_released', 'batch', 'read_stored_per_analysis'),
    'analysis_api.share_image': ('attempt_owner_released_no_phone_or_name', 'batch', 'read_stored_per_analysis'),
    'analysis_api.compare_learner': ('own_released_attempt_vs_leaderboard_totals_only', 'normal', 'read'),
    'analysis_api.leaderboard': ('attempt_owner_released_names_scores_totals_only', 'normal', 'read'),
    'analysis_api.save_learnings': ('attempt_owner_private_notes', 'normal', 'replace_field'),
    'names.set_display_name': ('authenticated_own_student_only', 'normal', 'replace_field_3_per_day'),
    'names.remove_display_name': ('owner_only_remove_student_display_name', 'control', 'repeatable_delete_audited'),
    'competitions.catalogue': ('authenticated_competition_metadata', 'normal', 'read'),
    'competitions.leaderboard': ('anonymous_cohort_after_close', 'normal', 'read'),
    'server.health': ('public_liveness_only', 'normal', 'read'),
    'auth.register': ('removed_endpoint', 'normal', 'gone'),
    'auth.login': ('staff_password_session', 'normal', 'new_session'),
    'auth.session': ('cookie_identity', 'normal', 'read_refresh_side_effect'),
    'auth.me': ('current_identity', 'normal', 'read'),
    'auth.refresh': ('current_refresh_session', 'normal', 'session_refresh'),
    'auth.logout': ('current_cookie_sessions_only', 'normal', 'repeatable_delete'),
    'auth.preferences': ('current_profile_only', 'normal', 'replace_field'),
    'phone.access': ('student_phone_pin_credentials', 'normal', 'verified_pin_new_session'),
    'phone.signup': ('new_student_phone_pin_only', 'normal', 'unique_phone_no_existing_profile_claim'),
    'phone.change_pin': ('authenticated_own_student_only', 'normal', 'pin_version_CAS_session_revocation'),
    'phone.reset_pin': ('public_forgot_pin_by_number', 'normal', 'pin_version_CAS_session_revocation_new_session'),
    'phone.owner_reset_pin': ('owner_only_existing_student_pin_reset', 'normal', 'pin_version_CAS_audited_no_student_session'),
    'students.list_students': ('owner_only_student_phone_projection', 'normal', 'read'),
    'students.block_student': ('owner_only_student_block_flag_sessions_off', 'control', 'idempotent_flag_audited'),
    'students.unblock_student': ('owner_only_student_block_flag_sessions_off', 'control', 'idempotent_flag_audited'),
    'machine.status': ('owner_only_machine_status_counts_no_personal_data', 'normal', 'read'),
    'server.openapi_spec': ('owner_only_route_description', 'normal', 'read'),
    'qa_cleanup.remove_test_accounts': ('owner_only_qa_test_account_removal', 'control', 'typed_confirm_idempotent_audited'),
    'content.catalogue': ('public_published_audience', 'normal', 'read'),
    'content.set_detail': ('public_published_audience', 'normal', 'read'),
    'content.studio_sets': ('authorized_editorial_workspace', 'control', 'read'),
    'content.create_set': ('authorized_editorial_workspace', 'control', 'not_idempotent'),
    'content.studio_set': ('authorized_editorial_workspace', 'control', 'read'),
    'content.update_set': ('authorized_editorial_workspace', 'control', 'legacy_unfenced_edit'),
    'content.upload': ('authorized_private_source', 'batch', 'HELD'),
    'content.source_page': ('authorized_private_source', 'batch', 'HELD'),
    'content.source_text': ('authorized_private_source', 'batch', 'HELD'),
    'content.source_download': ('authorized_private_source', 'normal', 'read'),
    'content.extract': ('authorized_editorial_workspace', 'batch', 'HELD'),
    'content.add_question': ('authorized_editorial_workspace', 'control', 'not_idempotent'),
    'content.edit_question': ('authorized_editorial_workspace', 'control', 'legacy_unfenced_edit'),
    'content.approve_question': ('authorized_editorial_workspace', 'control', 'revision_CAS'),
    'content.publish': ('owner_publication_rights', 'control', 'HELD'),
    'content.withdraw': ('owner_publication_rights', 'control', 'repeatable_state_change_audit_each_call'),
    'content.subset': ('authorized_editorial_workspace', 'control', 'not_idempotent'),
    'content.preview_asset': ('authorized_private_source', 'batch', 'HELD'),
    'answers.save_answer': ('attempt_owner_active_deadline', 'live', 'stored_request_receipt_CAS'),
    'attempts.my_sets': ('current_profile_audience', 'normal', 'read'),
    'attempts.my_set': ('current_profile_audience', 'normal', 'read'),
    'attempts.preflight': ('current_profile_audience_or_staff_preview', 'normal', 'upsert_preflight'),
    'attempts.start': ('current_profile_audience_or_staff_preview', 'live', 'start_key_and_body_receipt_resume_alias'),
    'attempts.history': ('attempt_owner', 'normal', 'read_with_expiry_side_effect'),
    'attempts.read_attempt': ('attempt_owner', 'live', 'read_with_expiry_side_effect'),
    'attempts.begin': ('attempt_owner', 'live', 'ready_until_CAS_idempotent'),
    'attempts.asset_pack': ('attempt_owner_active_question_assets', 'live', 'read'),
    'attempts.asset_links': ('attempt_owner_active_signed_question_picture_links', 'live', 'read'),
    'media.media_pack': ('public_signed_expiring_question_pictures_no_answers', 'batch', 'read_immutable_cdn_cacheable'),
    'media.media_probe': ('public_fixed_bytes_cdn_check', 'batch', 'read_immutable_cdn_cacheable'),
    'storage_health.health': ('staff_storage_status_no_paths_no_keys', 'normal', 'read_cached_60s'),
    'storage_health.retry': ('owner_only_storage_recheck_wakes_waiting_jobs', 'normal', 'recheck_idempotent'),
    'storage_health.run_big_test': ('owner_only_big_file_route_test_own_test_file_removed', 'control', 'single_flight_lease'),
    'storage_move.status': ('owner_only_old_file_copy_progress_no_paths', 'normal', 'read'),
    'storage_move.start': ('owner_only_old_file_copy_single_run_never_deletes', 'control', 'single_flight_lease_resumes'),
    'storage_move.stop': ('owner_only_old_file_copy_stop', 'control', 'idempotent_stop'),
    'source_repaint.status': ('owner_only_source_line_repaint_progress_no_paths', 'normal', 'read'),
    'source_repaint.start': ('owner_only_source_line_repaint_single_run_never_deletes', 'control', 'single_flight_lease_resumes'),
    'source_repaint.stop': ('owner_only_source_line_repaint_stop', 'control', 'idempotent_stop'),
    'question_records.status': ('owner_only_question_record_counts_no_student_data', 'normal', 'read'),
    'question_records.run': ('owner_only_question_records_rebuild_own_collection_only', 'control', 'single_flight_lease'),
    'question_records.show': ('owner_only_chapter_names_in_series_analysis_switch', 'control', 'idempotent_flag_audited'),
    'misfire.summary': ('own_graded_released_attempts_only', 'normal', 'read_lazy_index_own_attempts'),
    'misfire.listing': ('own_graded_released_attempts_only', 'normal', 'read_lazy_index_own_attempts'),
    'misfire.chapters': ('own_graded_released_attempts_only', 'normal', 'read_lazy_index_own_attempts'),
    'misfire.try_answer': ('own_misfire_question_key_hidden_until_try', 'normal', 'counter_increment'),
    'misfire.done': ('own_misfire_question_after_correct_try', 'normal', 'idempotent_state'),
    'misfire.reopen': ('own_misfire_question', 'normal', 'idempotent_state'),
    'duplicates.mock_duplicates': ('staff_same_section_text_match', 'normal', 'read_cached_60s'),
    'attempts.visit_question': ('attempt_owner_active_deadline', 'live', 'set_membership'),
    'attempts.submit': ('attempt_owner', 'live', 'atomic_seal_receipt'),
    'attempts.results': ('attempt_owner_and_solution_release', 'normal', 'read_grade_enqueue_side_effect'),
    'attempts.asset': ('attempt_owner_and_solution_release', 'normal', 'read_with_expiry_side_effect'),
    'attempts.retry': ('attempt_owner_frozen_grade', 'normal', 'retry_body_receipt_resume_alias'),
    'attempts.report': ('attempt_owner_and_report_rights', 'batch', 'versioned_report_job'),
    'jobs.status': ('job_owner_or_staff_set_scope', 'normal', 'read_dispatch_side_effect'),
    'jobs.retry_job': ('job_owner_or_staff_set_scope', 'batch', 'job_state_retry'),
    'jobs.download': ('job_owner_and_report_rights', 'normal', 'read'),
    'jobs.cron': ('cron_secret_dependency', 'batch', 'maintenance_replay'),
    'reviewers.update_access': ('owner_reviewer_administration', 'control', 'role_replace'),
    'profiles.profiles': ('authorized_editorial_workspace', 'control', 'read'),
    'corrections.regrade': ('owner_scoring_successor', 'batch', 'HELD'),
    'corrections.key_picker': ('owner_key_picker_metadata', 'normal', 'read'),
    'corrections.save_key_corrections': ('owner_scoring_successor', 'batch', 'HELD'),
    'engineering.capacity_profile': ('staff_engineering_only', 'normal', 'read'),
    'engineering.safety_status': ('staff_engineering_only', 'normal', 'read'),
    'app_connect.rank_get': ('public_app_server_rank_relay_no_personal_data', 'normal', 'read'),
    'app_connect.rank_post': ('public_app_server_rank_relay_no_personal_data', 'normal', 'read'),
    'app_connect.mission_me': ('own_session_app_server_mission_relay', 'normal', 'read'),
    'app_connect.dream_read': ('own_session_app_server_dream_relay', 'normal', 'read_sends_own_released_mocks'),
    'app_connect.dream_save': ('own_session_app_server_dream_relay', 'normal', 'revision_CAS_merge'),
    'app_connect.dream_mocks': ('own_session_app_server_dream_relay', 'normal', 'replace_by_id'),
    'app_connect.dream_cheered': ('own_session_app_server_dream_relay', 'normal', 'add_to_set'),
    'app_connect.share_link': ('public_redirect_to_app_server_counter', 'normal', 'redirect_only'),
    **{f'ceo.{name}': ('ceo_dashboard_key_owner_metrics', 'normal', 'read') for name in (
        'summary', 'daily', 'funnel', 'retention', 'aits', 'content', 'health', 'alerts', 'students', 'student', 'contact_list', 'event_counts')},
    'activity.record_event': ('own_or_visitor_usage_event_ids_only', 'normal', 'append_only_rate_limited'),
    'contacts.list_contacts': ('own_student_picked_contacts', 'normal', 'read'),
    'contacts.save_contacts': ('own_student_picked_contacts_consented', 'normal', 'upsert_by_phone'),
    'contacts.remove_contact': ('own_student_picked_contacts', 'normal', 'idempotent_delete'),
    'choice.bank': ('any_session_switches_only_no_personal_data', 'normal', 'read'),
    'choice.status': ('any_session_switches_only_no_personal_data', 'normal', 'read'),
    'choice.chapter_questions': ('any_session_live_chapter_questions_no_options_keys_or_solutions', 'normal', 'read'),
    'choice.choice_picture': ('public_signed_expiring_question_piece_no_options_keys_or_solutions', 'batch', 'read_immutable_cdn_cacheable'),
    'choice.make_paper': ('own_student_paper_daily_quota', 'normal', 'idempotent_by_request_key'),
    'choice.home': ('own_student_choice_page', 'normal', 'read'),
    'choice.owner_view': ('owner_student_choice_settings', 'normal', 'read'),
    'choice.owner_save': ('owner_student_choice_settings', 'normal', 'revision_checked_update'),
    'misfire_mock.mocks': ('own_student_misfire_mocks', 'normal', 'read'),
    'misfire_mock.mock_home': ('own_graded_released_attempts_only', 'normal', 'read_lazy_index_own_attempts'),
    'me_prefs.preferences': ('own_student_profile', 'normal', 'read'),
    'me_prefs.analytics': ('own_student_profile', 'normal', 'own_profile_field_update'),
    'me_prefs.marketing_consent': ('own_student_profile', 'normal', 'own_profile_field_update'),
    'me_prefs.referral': ('own_student_profile', 'normal', 'read_then_cache_own_profile'),
    'dreams.celebration': ('own_released_attempt_scores_only', 'normal', 'read'),
}


@dataclass(frozen=True)
class RouteContract:
    route: APIRoute
    key: str
    owner: str
    tier: str
    idempotency: str
    roles: tuple[str, ...]
    body_limit: int
    model: type | None
    json_body: bool


def roles(dependant):
    names = set()
    def visit(dep):
        names.add(getattr(dep.call, '__name__', ''))
        for child in dep.dependencies:
            visit(child)
    visit(dependant)
    if 'owner' in names:
        return ('owner',)
    if 'staff' in names:
        return ('owner', 'reviewer')
    if 'current' in names:
        return ('authenticated_profile',)
    return ('public_or_handler_checked',)


def install_contracts(app):
    from fastapi.routing import iter_route_contexts
    from .request_contracts import rank_models
    from .matched_api import CONTRACTS as MATCHED, MODELS as MATCHED_MODELS, LIMITS as MATCHED_LIMITS
    from .attempt_papers import CONTRACTS as ATTEMPT, MODELS as ATTEMPT_MODELS
    from .levels import CONTRACTS as LEVELS, MODELS as LEVEL_MODELS
    from .test_accounts import CONTRACTS as TESTS
    from .series_board import CONTRACTS as BOARD
    from .account_delete import CONTRACTS as GONE, MODELS as GONE_MODELS
    from .question_tags import CONTRACTS as TAGS
    from .class_levels import CONTRACTS as CLASSES, MODELS as CLASS_MODELS
    from .rank_details import CONTRACTS as DETAILS, MODELS as DETAIL_MODELS
    from .high_chance import CONTRACTS as HIGH, MODELS as HIGH_MODELS
    from .hc_pdf import CONTRACTS as HC_PDF, MODELS as HC_PDF_MODELS
    from .hc_chapters import CONTRACTS as HC_CH, MODELS as HC_CH_MODELS
    from .hc_sheet import CONTRACTS as HC_SHEET, MODELS as HC_SHEET_MODELS
    from .hc_switch import CONTRACTS as HC_SW, MODELS as HC_SW_MODELS
    from .hc_cw import CONTRACTS as HC_CW, MODELS as HC_CW_MODELS
    from .hc_gaps import CONTRACTS as HC_GAPS, MODELS as HC_GAPS_MODELS
    from .hc_coverage import CONTRACTS as HC_COV, MODELS as HC_COV_MODELS
    from .hc_mine import CONTRACTS as HC_MINE, MODELS as HC_MINE_MODELS
    from .hc_label import CONTRACTS as HC_LABEL, MODELS as HC_LABEL_MODELS
    from .hc_tagbank import CONTRACTS as HC_TAGBANK, MODELS as HC_TAGBANK_MODELS
    from .solution_live import CONTRACTS as SOL_LIVE, MODELS as SOL_LIVE_MODELS
    from .bank_api import CONTRACTS as BANK_API, MODELS as BANK_API_MODELS
    from .card_api import CONTRACTS as CARD_API, MODELS as CARD_API_MODELS
    from .one_solution import CONTRACTS as ONE_SOL, MODELS as ONE_SOL_MODELS
    from .card_student import CONTRACTS as CARD_STU, MODELS as CARD_STU_MODELS
    from .exam_cards import CONTRACTS as EXAM_CARDS, MODELS as EXAM_CARDS_MODELS
    from .card_join import CONTRACTS as CARD_JOIN, MODELS as CARD_JOIN_MODELS
    from .hc_fix import CONTRACTS as HC_FIX, MODELS as HC_FIX_MODELS
    from .question_versions import CONTRACTS as VERSIONS, MODELS as VERSION_MODELS
    from .shift_papers import CONTRACTS as SHIFT
    from .matched_publish import CONTRACTS as PUBLISH, MODELS as PUBLISH_MODELS
    from .ceo_signups import CONTRACTS as SIGNUPS
    from .final_check import CONTRACTS as FINAL
    from .book_replace import CONTRACTS as REPLACE, MODELS as REPLACE_MODELS
    from .t200_admin import CONTRACTS as T200A, MODELS as T200A_MODELS
    from .t200_student import CONTRACTS as T200S, MODELS as T200S_MODELS
    from .test_pass import CONTRACTS as PASS
    from .app_first import CONTRACTS as FIRST, MODELS as FIRST_MODELS
    from .brand_page import CONTRACTS as BRAND
    from .feed_api import CONTRACTS as FEED, MODELS as FEED_MODELS
    from .witcircle_relay import CONTRACTS as WREL, MODELS as WREL_MODELS
    from .content_check import CONTRACTS as CCHECK, MODELS as CCHECK_MODELS
    from .owner_desk import CONTRACTS as DESK
    from .app_keys import CONTRACTS as APP_KEYS
    from .launch_switches import CONTRACTS as LAUNCH
    from .guides import CONTRACTS as GUIDES, MODELS as GUIDE_MODELS
    from .seo_pyq import CONTRACTS as SEO_PYQ, MODELS as SEO_PYQ_MODELS
    from .seo_pyq_neet import CONTRACTS as SEO_NEET, MODELS as SEO_NEET_MODELS
    from .seo_indexnow import CONTRACTS as INDEXNOW
    from .student_pack import CONTRACTS as STUDENT_PACK
    from .answer_batch import CONTRACTS as ANSWER_BATCH, MODELS as ANSWER_BATCH_MODELS
    from .board_live import CONTRACTS as BOARD_LIVE
    from .live_day import CONTRACTS as LIVE_DAY, MODELS as LIVE_DAY_MODELS
    from .seo_students import CONTRACTS as SEO_STUDENTS
    from .rapid_fire_link import CONTRACTS as RAPID_FIRE, MODELS as RAPID_FIRE_MODELS
    from .request_contracts import CronEnvelope
    SPEC.update(INDEXNOW)
    SPEC.update(SEO_STUDENTS)
    SPEC.update(RAPID_FIRE)
    MODELS.update(RAPID_FIRE_MODELS)
    MODELS['seo_indexnow.cron_indexnow'] = CronEnvelope
    SPEC.update(SEO_PYQ)
    MODELS.update(SEO_PYQ_MODELS)
    SPEC.update(SEO_NEET)
    SPEC.update(STUDENT_PACK)
    SPEC.update(ANSWER_BATCH)
    SPEC.update(BOARD_LIVE)
    SPEC.update(LIVE_DAY)
    from .infra import CONTRACTS as INFRA
    SPEC.update(INFRA)
    MODELS.update(LIVE_DAY_MODELS)
    MODELS.update(ANSWER_BATCH_MODELS)
    MODELS.update(SEO_NEET_MODELS)
    SPEC.update(GUIDES)
    MODELS.update(GUIDE_MODELS)
    SPEC.update(FIRST)
    SPEC.update(BRAND)
    SPEC.update(FEED)
    MODELS.update(FEED_MODELS)
    SPEC.update(WREL)
    MODELS.update(WREL_MODELS)
    SPEC.update(CCHECK)
    MODELS.update(CCHECK_MODELS)
    SPEC.update(DESK)
    SPEC.update(APP_KEYS)
    SPEC.update(LAUNCH)
    MODELS.update(FIRST_MODELS)
    SPEC.update(PASS)
    SPEC.update(T200A)
    MODELS.update(T200A_MODELS)
    SPEC.update(T200S)
    MODELS.update(T200S_MODELS)
    SPEC.update(REPLACE)
    MODELS.update(REPLACE_MODELS)
    SPEC.update(SIGNUPS)
    SPEC.update(FINAL)
    SPEC.update(PUBLISH)
    MODELS.update(PUBLISH_MODELS)
    SPEC.update(SHIFT)
    SPEC.update(VERSIONS)
    MODELS.update(VERSION_MODELS)
    SPEC.update(HIGH)
    MODELS.update(HIGH_MODELS)
    SPEC.update(HC_PDF)
    MODELS.update(HC_PDF_MODELS)
    for c, m in ((HC_CH, HC_CH_MODELS), (HC_SHEET, HC_SHEET_MODELS), (HC_SW, HC_SW_MODELS), (HC_CW, HC_CW_MODELS), (HC_GAPS, HC_GAPS_MODELS), (HC_COV, HC_COV_MODELS), (HC_MINE, HC_MINE_MODELS), (HC_LABEL, HC_LABEL_MODELS), (HC_TAGBANK, HC_TAGBANK_MODELS), (SOL_LIVE, SOL_LIVE_MODELS), (BANK_API, BANK_API_MODELS), (CARD_API, CARD_API_MODELS), (ONE_SOL, ONE_SOL_MODELS), (CARD_STU, CARD_STU_MODELS), (EXAM_CARDS, EXAM_CARDS_MODELS), (CARD_JOIN, CARD_JOIN_MODELS), (HC_FIX, HC_FIX_MODELS)):
        SPEC.update(c)
        MODELS.update(m)
    SPEC.update(DETAILS)
    MODELS.update(DETAIL_MODELS)
    SPEC.update(TAGS)
    SPEC.update(CLASSES)
    MODELS.update(CLASS_MODELS)
    SPEC.update(GONE)
    MODELS.update(GONE_MODELS)
    SPEC.update(TESTS)
    SPEC.update(BOARD)
    MODELS.update(rank_models())
    SPEC.update(MATCHED)
    MODELS.update(MATCHED_MODELS)
    SPEC.update(ATTEMPT)
    MODELS.update(ATTEMPT_MODELS)
    SPEC.update(LEVELS)
    MODELS.update(LEVEL_MODELS)
    from .series_days import DatesIn
    MODELS['series_days.save'] = DatesIn
    registry = []
    for ctx in iter_route_contexts(app.routes):
        route = ctx.route
        if not isinstance(route, APIRoute) or not route.path.startswith('/api/'):
            continue
        module = route.endpoint.__module__.split('.')[-1]
        key = module + '.' + route.endpoint.__name__
        if key not in SPEC:
            raise RuntimeError('API route lacks an explicit local contract: ' + key)
        owner, tier, idem = SPEC[key]
        writes = bool(route.methods & {'POST', 'PUT', 'PATCH', 'DELETE'})
        upload = key in ('content.upload', 'imports.create_import', 'chapter_books.upload_book', 'smart_imports.upload', 'book_imports.part', 'book_replace.source_part', 'written.upload_image', 'written.excel', 'matched_api.part', 't200_admin.part', 'high_chance.tags_sheet', 'hc_tagbank.tag_bank', 'question_versions.new_sheet', 'shift_papers.level_sheet', 'guides.docx_text', 'card_api.sheet_in')
        model = (MODELS.get(key, EmptyPayload) if writes and not upload else None)
        if writes and not upload and route.body_field and key not in MODELS:
            raise RuntimeError('Body-bearing route lacks an explicit input model: ' + key)
        limit = 64 * 1024 if key in ('smart_imports.repair', 'smart_imports.clarify', 'hc_cw.review', 'hc_cw.make_chapterwise') else 256 * 1024 if key == 'content.edit_question' else 64 * 1024 if key in ('content.create_set', 'content.update_set', 'content.subset') else 4096
        if key == 'app_connect.rank_post':
            limit = 16 * 1024
        elif key == 'guides.save':
            limit = 160 * 1024   # one article's text (up to 120,000 characters)
        elif key in ('app_connect.dream_save', 'app_connect.dream_mocks', 'app_connect.dream_cheered'):
            limit = 64 * 1024
        elif key == 'rapid_fire_link.check':
            limit = 32 * 1024   # up to 500 Rapid Fire link ids
        elif key in ('contacts.save_contacts', 'choice.make_paper', 'high_chance.make_paper', 'high_chance.order'):
            limit = 48 * 1024 if key != 'high_chance.order' else 128 * 1024
        elif key == 'question_versions.mark':
            limit = 96 * 1024   # up to 300 addresses, each with the copies the owner saw
        elif key == 'card_api.card_edit':
            limit = 16 * 1024   # one card: 10 tags of up to 400 characters, the scores, the path
        if key == 'book_imports.repair_page':
            limit = 512 * 1024
        elif key in ('book_imports.rules', 'book_imports.allowance'):
            limit = 128 * 1024
        elif key in ('structure.order_tests', 'structure.order_sections', 'master.change_status', 'chapter_split.save_starts', 'chapter_split.save_details', 'library.restore', 'library.delete'):
            limit = 128 * 1024
        elif key == 'book_imports.fix_question':
            limit = 64 * 1024
        elif key in ('written.save_question', 'written.paste'):
            limit = 512 * 1024
        elif key in ('timeline.flush_timeline', 'answers.save_answer', 'attempts.submit', 'answer_batch.save_batch', 'answer_batch.answer_audit'):
            limit = 48 * 1024  # an answer save or submit may carry up to 200 time events
        limit = MATCHED_LIMITS.get(key, limit)
        if not writes or upload:
            limit = 0
        registry.append(RouteContract(route, key, owner, tier, idem, roles(route.dependant), limit, model, writes and not upload))
    app.state.route_contracts = tuple(registry)
    original = app.openapi
    def openapi():
        spec = original()
        components = spec.setdefault('components', {}).setdefault('schemas', {})
        for c in registry:
            for method in c.route.methods:
                operation = spec['paths'].get(c.route.path, {}).get(method.lower())
                if not operation:
                    continue
                operation.update({'x-owner-policy': c.owner, 'x-role-scope': list(c.roles),
                    'x-workload-tier': c.tier, 'x-idempotency-mode': c.idempotency,
                    'x-body-limit-bytes': c.body_limit, 'x-contract-stage': 'pilot_ingress_not_qualified_live_cell'})
                if c.model:
                    schema = c.model.model_json_schema(ref_template='#/components/schemas/{model}')
                    components.update(schema.pop('$defs', {}))
                    components[c.model.__name__] = schema
                    operation['requestBody'] = {'required': bool(c.route.body_field and getattr(c.route.body_field, 'required', True)),
                        'content': {'application/json': {'schema': {'$ref': '#/components/schemas/' + c.model.__name__}}}}
                operation['x-known-gaps'] = ['MongoDB is canonical; replica/failover/load evidence and remaining legacy response DTO coverage are unqualified']
        return spec
    app.openapi = openapi
    return tuple(registry)
