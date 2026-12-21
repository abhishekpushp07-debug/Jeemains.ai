#!/bin/bash
# Phase 90 dev-only: run the Match tune table in parallel (one process per chapter x band x policy). $0, headless.
#   GAMES=1000 bash scripts/match-tune-par.sh   -> /tmp/witcards/tune_par/*.log
cd /app/frontend
OUT=/tmp/witcards/match-test; D=/tmp/witcards/tune_par; mkdir -p $D; rm -f $D/*.log
node_modules/.bin/tsc --ignoreConfig --outDir $OUT --module commonjs --target es2020 --ignoreDeprecations 6.0 --moduleResolution node \
  --strict --esModuleInterop --skipLibCheck --types node src/match/engine/test/run.ts || exit 1
echo '{"type":"commonjs"}' > $OUT/package.json
for ch in jee-phy-11-laws-of-motion jee-chem-11-chemical-bonding-and-molecular-structure; do
  for b in 0 1 2 3; do for pol in random greedy; do
    env MATCH_GAMES=${GAMES:-1000} MATCH_BANDS="[$b]" MATCH_POLICY=$pol ${ICE:+MATCH_ICE=$ICE} \
      node $OUT/test/run.js --tune /tmp/witcards/$ch.json > $D/${ch:4:4}_${b}_$pol.log 2>&1 &
  done; done
done
wait
grep -h "^\[tune\]" $D/*.log | sed 's/^\[tune\] [^{]*//'
grep -h "FAIL\|TUNE DONE" $D/*.log | sort | uniq -c
