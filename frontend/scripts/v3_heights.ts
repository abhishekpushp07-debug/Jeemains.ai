// @ts-nocheck -- Phase 42a test tool (backend tests/test_phase42a_v3.py): stdin = [{key, tab}] checked college.v3 tabs;
// stdout = the phone's height estimate of each, as the viewer would draw it (fields.ts readV3 → tabs.ts tabHeight).
// node --experimental-strip-types --import ./scripts/ts-resolve.mjs scripts/v3_heights.ts < tabs.json
import { readV3 } from "../src/colleges/viewer/fields.ts";
import { tabHeight } from "../src/colleges/viewer/tabs.ts";

let raw = "";
for await (const chunk of process.stdin) raw += chunk;
const out = JSON.parse(raw).map(({ key, tab }) => tabHeight({ id: "x", ...readV3({ key, title: key, status: "published", from: "owner", pictures: [], data: { format: "college.v3", tabs: [tab] } })[0] }));
process.stdout.write(JSON.stringify(out));
