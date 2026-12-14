#!/bin/bash
# Runs reader jobs at most $P at a time (default 3): each line of $1 is "<script> <doc id>", log in logs/q_<doc>.log.
# Several big PDF readers at once outgrow the server's 8 GB (processes were killed without a trace on 14 Dec 2026).
cd "$(dirname "$0")"
P=${P:-3}
grep -v '^#' "$1" | xargs -P "$P" -L 1 sh -c 'python3 -W ignore "$0" "doc=$1" > "logs/q_$1.log" 2>&1'
echo ALL_DONE
