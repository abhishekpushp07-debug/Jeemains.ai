// TS engine vs server replay: start a real 2.0.0 session, play seeded moves with the TS engine on the sets the
// server returned (100 ms apart, real wall time respected), finish, and compare the TS result with the server's.
// Build the engine first: npx tsc src/match/engine/index.ts --ignoreConfig --outDir /tmp/eng --module commonjs --target es2020 --skipLibCheck
const E = require('/tmp/eng/index.js');
const B = process.env.API || 'http://localhost:8001/api/match/v1';
const LV = Number(process.env.LV || 1), N = Number(process.env.N || 60), SEED = Number(process.env.SEED || 7);
const H = { 'Content-Type': 'application/json', 'X-Guest-Id': require('crypto').randomUUID() };
(async () => {
  const st = await (await fetch(`${B}/sessions`, { method: 'POST', headers: H, body: JSON.stringify({ chapter_id: 'jee-phy-11-laws-of-motion', level: LV, rules_version: '2.0.0' }) })).json();
  const c = E.deckContent(st.config, st.sets);
  let { round } = E.startRound(st.config, st.sets), x = SEED, moves = '', ms = [];
  for (let i = 0; i < N && !round.over; i++) {
    x = (Math.imul(x, 1664525) + 1013904223) >>> 0; const m = 'UDLR'[x >>> 30];
    round = E.step(round, m, 100, c).round; moves += m; ms.push(100);
  }
  const fin = round.over ? round : E.finishRound(round, 0);
  const log = { rules_version: '2.0.0', config: st.config, moves, ms, tail_ms: 0, timeouts: [] };
  await new Promise((r) => setTimeout(r, ms.length * 100 + 600)); // the server checks round clock <= wall clock
  const res = await fetch(`${B}/sessions/${st.session_id}/finish`, { method: 'POST', headers: H, body: JSON.stringify({ log }) });
  const srv = await res.json();
  const ts = { over: fin.over, score: fin.score, stars: fin.stars, tilesLeft: fin.tilesLeft, n: moves.length };
  console.log(JSON.stringify({ level: LV, seed: SEED, http: res.status, ts, server: srv, agree: res.status === 200 && srv.score === ts.score && srv.cleared === (ts.over === 'cleared') }));
})();
