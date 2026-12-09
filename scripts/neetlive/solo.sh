#!/bin/bash
# NeetLive TEST-ONLY lock: ONE isolated suite, bridge or chain at a time. A second start WAITS for the lock (SOLO_WAIT_S, default 3600 s), then runs; it never runs alongside.
# Same lock file as backend/tests/runners/solo.sh (that one refuses instead of waiting), so both interlock.
# Install: mkdir -p /root/p2 && cp /app/scripts/neetlive/solo.sh /root/p2/solo.sh
# Use: cd /app/backend && bash /root/p2/solo.sh python -u tests/X.py
WAIT_S="${SOLO_WAIT_S:-3600}"
mkdir -p /root/p2
exec 9> /root/p2/suite.lock
if ! flock -n 9; then
  echo "WAITING $(date -u +%T): another suite or chain holds /root/p2/suite.lock"
  flock -w "$WAIT_S" 9 || { echo "REFUSED $(date -u +%T): lock still held after ${WAIT_S}s"; exit 75; }
  echo "GOT LOCK $(date -u +%T)"
fi
# Only a process that IS python running a test (its command line starts with python), e.g. an orphan of an earlier chain.
for _ in $(seq 1 "$WAIT_S"); do
  pgrep -f "^([^ ]*/)?python[0-9.]*( -u)? tests/" > /dev/null || break
  echo "WAITING $(date -u +%T): a suite is still running"; sleep 5
done
pgrep -f "^([^ ]*/)?python[0-9.]*( -u)? tests/" > /dev/null && { echo "REFUSED $(date -u +%T): a suite is still running"; exit 75; }
# The preview mongod starts with 1024 open files and aborts above that; raised here for the running process only.
prlimit --pid "$(pgrep -x mongod | head -n1)" --nofile=65536:1048576 2>/dev/null || echo "WARNING: mongod open-file limit not raised"
cd /app/backend || exit 1
echo "START $(date -u +%T): $*"
"$@"
