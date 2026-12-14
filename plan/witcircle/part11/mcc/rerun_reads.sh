#!/bin/bash
# Phase 1.1 pocket 21: bring back any missing read (B fast, then A one document at a time, low priority), compare each.
cd /app/plan/witcircle/part11/mcc
IDS=$(python3 -c "
import sys; sys.path.insert(0,'.')
from docs import db
print(' '.join(d['_id'] for d in db().wc_college_docs.find({'authority':'MCC','kind':'result'},{'_id':1}).sort([('year',1),('round',1)])))")
for id in $IDS; do [ -f data/rows_b/$id.jsonl.gz ] || python3 -W ignore read_b.py $id; done
for id in $IDS; do
  [ -f data/rows/$id.jsonl.gz ] || nice -n 15 python3 -W ignore read.py $id
  python3 compare.py $id
done
echo ALL_DONE
