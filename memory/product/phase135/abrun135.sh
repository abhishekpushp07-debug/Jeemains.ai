#!/bin/bash
# Phase 135 interleaved A/B: <n> rounds of (A one run, B one run) through j135.mjs, same backend, same hour.
# APORT / BPORT: a different backend per side (default API_PORT for both).
# Usage: abrun135.sh <name> <dirA> <dirB> <n> [journeys]   (inside window135.sh)  -> runs/<name>_A<i>.json, runs/<name>_B<i>.json
NAME=$1; A=$2; B=$3; N=$4; ONLY=${5:-}
cd /app/memory/product/phase135
for i in $(seq 1 "$N"); do
  if [ $((i % 2)) -eq 1 ]; then ORDER="A B"; else ORDER="B A"; fi   # alternate who goes first
  for side in $ORDER; do
    DIR=$A; PORT_API=${APORT:-${API_PORT:-8001}}; [ "$side" = B ] && DIR=$B && PORT_API=${BPORT:-${API_PORT:-8001}}
    API_PORT=$PORT_API timeout 280 node j135.mjs "$DIR" "${NAME}_${side}${i}" 1 $ONLY 2>&1 | grep -v "^ \|Call log\|waiting for" | tail -1
  done
done
