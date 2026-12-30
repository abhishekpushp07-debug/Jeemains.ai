// Phase 137 (JRN-13710): dev-only runner for the headless level-change check, plus the worklet check (a worklet calling an
// ordinary function closes the installed Android app; the Match level slider did exactly that).
//   node scripts/level-test.mjs
import { execFileSync } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";

const out = "/tmp/witcards/level-test";
mkdirSync(out, { recursive: true });
execFileSync("node_modules/.bin/tsc", ["--ignoreConfig", "--outDir", out, "--module", "commonjs", "--target", "es2020", "--ignoreDeprecations", "6.0", "--moduleResolution", "node",
  "--strict", "--esModuleInterop", "--skipLibCheck", "--types", "node", "src/match/engine/test/level137.ts"], { stdio: "inherit" });
writeFileSync(`${out}/package.json`, '{"type":"commonjs"}');
execFileSync("node", [`${out}/test/level137.js`], { stdio: "inherit" });
execFileSync("node", ["scripts/check-worklets.js"], { stdio: "inherit" });
