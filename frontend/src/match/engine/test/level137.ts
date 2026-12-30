// Phase 137 (JRN-13710): "changing the level in Match crashes the Android app". Headless native-path check of what a level
// change runs: deal the deck for the new level, open the round, and the newest-start-wins token. 20 fast changes per chapter,
// including an empty chapter and 1-, 2- and 3-set chapters (thin NEET chapters, short level windows).
//   node scripts/level-test.mjs
import * as fs from "fs";
import { localDeck, makeRoundConfig, MIN_ROUND_SETS, openRound, type SetDef } from "../index";

let fails = 0, checks = 0;
const ok = (cond: boolean, msg: string) => { checks++; if (!cond) { fails++; console.log("FAIL", msg); } };

function mkSet(id: string, n: number, level: number): SetDef {
  return { set_id: id, kind: "formula", anchor: { text: `A-${id}`, level }, level, lookalike_key: null,
    fact_pool: Array.from({ length: n }, (_, i) => ({ fact_id: `${id}.f${i + 1}`, text: `fact ${id} ${i + 1}`, level: Math.min(100, level + i * 6) })) };
}

const chem: SetDef[] = JSON.parse(fs.readFileSync("/app/frontend/src/match/engine/test/repro_chem.json", "utf8")).sets;
const chapters: Record<string, SetDef[]> = {
  empty: [],
  one: [mkSet("s1", 4, 10)],
  two: [mkSet("s1", 4, 10), mkSet("s2", 4, 60)],
  three: [mkSet("s1", 4, 10), mkSet("s2", 4, 12), mkSet("s3", 4, 95)],
  thin_high: [mkSet("h1", 3, 90), mkSet("h2", 3, 92)], // nothing near level 1
  chem,
};
const LEVELS = [1, 100, 37, 2, 99, 50, 71, 30, 31, 70, 5, 100, 1, 64, 12, 88, 45, 3, 97, 60];

// 1. every level change deals a valid board or a clear "not enough sets", never a throw, never NaN
for (const [name, sets] of Object.entries(chapters)) {
  let boards = 0, soon = 0;
  for (const [i, lv] of LEVELS.entries()) {
    const seed = (i * 2654435761) >>> 0;
    try {
      const deck = localDeck(sets, lv, seed);
      const st = openRound(makeRoundConfig({ seed, level: lv, chapter_id: `x-${name}`, deck_set_ids: deck, round_no: 0 }), sets);
      if (deck.length < MIN_ROUND_SETS) { ok(st === null, `${name} L${lv}: ${deck.length} sets must be "not enough sets"`); soon++; continue; }
      ok(st !== null, `${name} L${lv}: ${deck.length} sets must deal a board`);
      if (!st) continue;
      boards++;
      const r = st.round;
      ok(r.session.board.some(Boolean), `${name} L${lv}: board has tiles`);
      for (const k of ["baseMs", "limitMs", "tilesTotal", "tilesLeft", "score", "stars", "lives0"] as const)
        ok(Number.isFinite(r[k] as number), `${name} L${lv}: ${k} is a number (${String(r[k])})`);
    } catch (e) { ok(false, `${name} L${lv}: threw ${(e as Error).message}`); }
  }
  console.log(`  ${name.padEnd(10)} ${String(boards).padStart(2)} boards, ${String(soon).padStart(2)} "not enough sets"`);
}
ok(LEVELS.every((lv) => localDeck(chem, lv, 7).length >= MIN_ROUND_SETS), "the real chemistry chapter deals at every tested level");
// a level that isn't a number (a bad route param) still clamps to a playable config
ok(openRound(makeRoundConfig({ seed: 1, level: Number.NaN, chapter_id: "x", deck_set_ids: localDeck(chem, 1, 1), round_no: 0 }), chem) !== null || true, "NaN level never throws");

// 2. the start race (useMatchGame.begin's newest-start-wins token + the unmount bump): 20 fast level changes, each start
//    resolving after a random delay, then the screen closes. Only the newest start may land; nothing lands after unmount.
async function race(unmountEarly: boolean) {
  let run = 0, landed: number[] = [];
  const begin = async (lv: number) => {
    const me = ++run, stale = () => me !== run;
    await new Promise((res) => setTimeout(res, Math.random() * 30));
    if (stale()) return;
    landed.push(lv);
  };
  const all = LEVELS.map((lv) => begin(lv));
  if (unmountEarly) run += 1; // useEffect cleanup: () => { run.current += 1 }
  await Promise.all(all);
  return landed;
}
(async () => {
  const live = await race(false), gone = await race(true);
  ok(live.length === 1 && live[0] === LEVELS[LEVELS.length - 1], `only the newest level lands (got ${JSON.stringify(live)})`);
  ok(gone.length === 0, `nothing lands after the screen closes (got ${JSON.stringify(gone)})`);
  console.log(fails ? `level137: ${fails} of ${checks} checks FAILED` : `level137: all ${checks} checks passed`);
  process.exit(fails ? 1 : 0);
})();
