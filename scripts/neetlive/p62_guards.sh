#!/bin/bash
# TEST-ONLY (NeetLive Phase 54): every guard suite, one at a time (each under its own disposable DB), with a one-line result each.
# Use: cd /app/backend && bash /root/p2/solo.sh bash /app/scripts/neetlive/p62_guards.sh > /root/p2/p62_guards.log 2>&1
cd /app/backend || exit 1
export EMERGENT_LLM_KEY=TEST_STUB_NO_SPEND
LIST=$(cut -f1,2 /app/memory/neetlive/REGRESSION_SET.txt | sed 's#^backend/##')
EXTRA="tests/chapter_neet_iso36.py	main
tests/picture_cache_iso36.py	main
tests/sections_neet_iso22.py	main
tests/chapters_iso182.py	main
tests/book_publishing_ext170.py	main
tests/book_publishing_rules_iso170.py	main
tests/book_reader_regressions178.py	main
tests/key_table_split190.py	main
tests/reread_iso179.py	main
tests/solution_head300.py	main
tests/media_cdn_iso198.py	main
tests/media_four_qa216.py	main
tests/pyq_write_iso37.py	main
tests/pyq_live_iso37.py	main
tests/shift_iso279.py	main
tests/attempt_iso264.py	main
tests/written_live244.py	main
tests/master_iso181.py	main
tests/mcq_iso26.py	main
tests/replace_neet_iso38.py	main
tests/library_neet_iso38.py	main
tests/one_paper_lock_iso38.py	main
tests/option_e_neet_iso38.py	main
tests/series_dates_iso187.py	main
tests/one_paper_restore_t1_iso38.py	main
tests/t1_one_paper_restore2_iso398.py	main
tests/pdf_seal_iso39.py	main
tests/upload_neet_iso39.py	main
tests/big_neet_iso39.py	main
tests/reader_neet_iso33.py	main
tests/cutter_neet_iso34.py	main
tests/storage_root_iso34.py	main
tests/matched_machine_iso280.py	main
tests/matched_intake_iso266.py	main
tests/hc_whole322.py	main
tests/t1_upload_iso39.py	main
tests/t1_pdf_seal_probe_iso39.py	main
tests/t1_pdf_seal_wall_iso39.py	main
tests/t1_stalled_dismiss_restore_iso400.py	main
tests/key_latest_iso46.py	main
tests/replace_iso300.py	main
tests/replace_shared_t1_249.py	main
tests/library_aits_iso180.py	main
tests/upload_delete234.py	main
tests/storage_root_iso34.py	main
tests/one_paper_restore_t1_iso38.py	main
tests/master_jee_series_iso181.py	main
tests/series_dates_iso55.py	main
tests/series_window_iso55.py	main
tests/rush_iso55.py	main
tests/series_neet_iso30.py	main
tests/pin_scan_iso62.py	main"
printf '%s\n%s\n' "$LIST" "$EXTRA" | while IFS=$'\t' read -r t kind; do
  [ -z "$t" ] && continue
  s=$(date +%s)
  if [ "$kind" = "pytest" ]; then
    out=$(timeout 1500 python -m pytest -q -p no:cacheprovider -n 0 "$t" 2>&1 | tail -3 | tr '\n' ' ')
  else
    full=$(timeout 1500 python -u "$t" 2>&1)
    out=$(echo "$full" | grep -E "^TOTAL|passed|failed" | tail -1 | tr '\n' ' ')
    fails=$(echo "$full" | grep -aE "^FAIL " | cut -c1-300)
  fi
  echo "$t | $(( $(date +%s) - s ))s | ${out:0:600}"
  [ -n "$fails" ] && echo "$fails" | sed 's/^/    /'; fails=""
done
