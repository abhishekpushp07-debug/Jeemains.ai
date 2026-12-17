// Phase 59 (Q-561): fit a card's title (<= 2 lines) and core (<= 4 lines) into the text half without clipping.
// The width of a line is estimated from the font (Geist) and the words are wrapped the way a text box wraps them.
// The core keeps whole sentences that fit; whatever does not fit goes to the Power sheet ("More"), never cut.
import type { WitCard } from "./data";

const AVG = { regular: 0.52, semibold: 0.58 }; // Geist's average glyph width per em (measured 0.47 / 0.46), a little wide on purpose

export const PAD = 16; // the card's inner padding (both sides)

function lines(text: string, cpl: number) {
  let n = 1, used = 0;
  for (const word of text.split(/\s+/).filter(Boolean)) {
    const len = word.length;
    if (!used) used = len;
    else if (used + 1 + len <= cpl) used += 1 + len;
    else { n += 1; used = len; }
    while (used > cpl) { n += 1; used -= cpl; } // a word longer than a line breaks
  }
  return n;
}

const TITLE = [{ size: 26, line: 32 }, { size: 24, line: 30 }, { size: 22, line: 28 }, { size: 20, line: 26 }, { size: 18, line: 24 }]; // Phase 60: 18 for the longest titles at 340
const CORE = [{ size: 18, line: 26 }, { size: 17, line: 25 }, { size: 16, line: 24 }, { size: 15, line: 22 }, { size: 14, line: 20 }, { size: 13, line: 19 }]; // Phase 61: 13 so a 160-char gist fits whole at 340
const CHROME = 14 + 14 + 14 + 16 + 6; // the text half: padding (top + bottom), the eyebrow row, two gaps, the words box padding

export type Fit = { title: { size: number; line: number }; core: { size: number; line: number }; shown: string; more: string; lines?: number };

/** `textH`: the height of the card's text half. The biggest sizes that fit win; the core shows as many whole sentences
 *  as fit in 4 lines (and in the height left under the title), the rest goes to "More". */
export function fitCard(card: Pick<WitCard, "title" | "core">, cardW: number, textH = 240, maxLines = 4): Fit {
  const box = cardW - PAD * 2;
  const cpl = (size: number, k: number) => Math.floor(box / (size * k));
  const title = TITLE.find((t) => lines(card.title, cpl(t.size, AVG.semibold)) <= 2 && t.line * 2 + CORE[CORE.length - 1].line * 4 + CHROME <= textH) ?? TITLE[TITLE.length - 1];
  const tl = Math.min(2, lines(card.title, cpl(title.size, AVG.semibold)));
  const room = textH - CHROME - tl * title.line;
  const sentences = card.core.split(/(?<=[.!?])\s+(?=[A-Z0-9(])/);
  let best: Fit | null = null;
  for (const c of CORE) {
    const max = Math.min(maxLines, Math.floor(room / c.line)); // Phase 61: a gist may use a 5th line when the height allows
    if (max < 2) continue;
    const k = cpl(c.size, AVG.regular);
    let take = 0;
    while (take < sentences.length && lines(sentences.slice(0, take + 1).join(" "), k) <= max) take += 1;
    if (take === sentences.length) return { title, core: c, shown: card.core, more: "", lines: max };
    if (take && (!best || take > best.shown.split(/(?<=[.!?])\s+(?=[A-Z0-9(])/).length)) best = { title, core: c, shown: sentences.slice(0, take).join(" "), more: sentences.slice(take).join(" ") };
  }
  if (best) return best;
  // the first sentence alone is longer than 4 lines: keep whole clauses
  const c = CORE[CORE.length - 1], k = cpl(c.size, AVG.regular);
  const clauses = sentences[0].split(/(?<=[,;:])\s+/);
  let take = 1;
  while (take < clauses.length && lines(clauses.slice(0, take + 1).join(" ") + " …", k) <= 4) take += 1;
  const shown = clauses.slice(0, take).join(" ");
  return { title, core: c, shown: lines(shown, k) <= 4 ? `${shown.replace(/[,;:]$/, "")} …` : sentences[0].slice(0, k * 4 - 6) + " …", more: card.core };
}
