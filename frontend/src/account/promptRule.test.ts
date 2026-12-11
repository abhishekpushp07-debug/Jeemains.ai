// @ts-nocheck -- run directly by Node (type stripping needs the .ts extension in the import)
// Unit test for the sign-in pop-up rule. Run: node --experimental-strip-types src/account/promptRule.test.ts
import assert from "node:assert/strict";

import { promptAfterGame, START, type PromptState } from "./promptRule.ts";

let s: PromptState = START;
const shown: boolean[] = [];
const game = (signedIn = false) => { const r = promptAfterGame(s, { signedIn }); s = r.next; shown.push(r.show); };

game(); // 1st finished game as a guest: shows
assert.equal(shown.at(-1), true);
s = { skip: 3 }; // "Not now"
game(); game(); game(); // next 3 games: quiet
assert.deepEqual(shown.slice(-3), [false, false, false]);
game(); // 4th: shows again
assert.equal(shown.at(-1), true);
s = START;
game(true); // signed in: never
assert.equal(shown.at(-1), false);
console.log("promptRule: 5 checks passed");
