#!/bin/bash
# TEST-ONLY iteration 324: the four High Chance browser walks, one after another (each brings its own bridge up and down)
cd /app/backend || exit 1
OUT=/root/p2/ui_reg324.log
: > $OUT
bash tests/runners/hc_ui_label324.sh; echo "ui324: $(grep -E '^TOTAL' /root/p2/ui324.log | tail -1)" >> $OUT
bash tests/runners/hc_ui.sh; echo "ui277: $(grep -E '^TOTAL' /root/p2/ui277.log | tail -1)" >> $OUT
bash tests/runners/hc_ui_remove318.sh; echo "ui318: $(grep -E '^TOTAL' /root/p2/ui318.log | tail -1)" >> $OUT
bash tests/runners/hc_ui_whole_t1_323.sh; echo "ui323: $(grep -E '^TOTAL' /root/p2/ui323.log | tail -1)" >> $OUT
echo "UIREGDONE $(date -u +%T)" >> $OUT
