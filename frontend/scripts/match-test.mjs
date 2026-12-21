// Phase 90: dev-only runner for the Match engine's headless checks (no new runtime library: uses the project's tsc).
//   node scripts/match-test.mjs [--record] [content.json ...]
import { execFileSync } from "node:child_process";
import { mkdirSync, writeFileSync } from "node:fs";

const out = "/tmp/witcards/match-test";
mkdirSync(out, { recursive: true });
execFileSync("node_modules/.bin/tsc", ["--ignoreConfig", "--outDir", out, "--module", "commonjs", "--target", "es2020", "--ignoreDeprecations", "6.0", "--moduleResolution", "node",
  "--strict", "--esModuleInterop", "--skipLibCheck", "--types", "node", "src/match/engine/test/run.ts"], { stdio: "inherit" });
writeFileSync(`${out}/package.json`, '{"type":"commonjs"}');
execFileSync("node", [`${out}/test/run.js`, ...process.argv.slice(2)], { stdio: "inherit" });
