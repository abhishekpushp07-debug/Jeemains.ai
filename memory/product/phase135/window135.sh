#!/bin/bash
# Phase 135 measurement window: pause wc_postgate + wc_vrepass, run the given command, restart them; load average logged.
# Usage: nohup window135.sh <name> <command...> &   -> /app/memory/product/phase135/runs/window_<name>.log
NAME=$1; shift
LOG=/app/memory/product/phase135/runs/window_$NAME.log
echo "start $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg)" > "$LOG"
sudo supervisorctl stop wc_postgate wc_vrepass >> "$LOG" 2>&1
sleep 20; echo "lanes paused, load $(cut -d' ' -f1-3 /proc/loadavg)" >> "$LOG"
"$@" >> "$LOG" 2>&1
echo "end $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg)" >> "$LOG"
sudo supervisorctl start wc_postgate wc_vrepass >> "$LOG" 2>&1
echo done >> "$LOG"
