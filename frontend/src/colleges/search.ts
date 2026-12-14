// Phase 32: college search over the cached index (offline, no network). Pure, so node can test it (search.test.mjs).
// Matching ignores case, spaces and punctuation ("rv" → "R V College…", "iitb", "nitt"); the index's `aliases` carry the
// initials and well-known short forms (RVCE, BMSCE, IITB, NITK, BITS…). Ranking: exact or acronym (3) > prefix: of the joined
// name (2.5), then of every word (2) > substring (1). Single-letter words only count as part of the joined query ("r v").

export type Searchable = { short: string; name: string; city: string; aliases?: string[] };
type Keys = { joins: string[]; acr: string[]; words: string[]; hay: string };

const fold = (s: string) => s.toLowerCase().normalize("NFKD");
const join = (s: string) => fold(s).replace(/[^a-z0-9]/g, "");
const words = (s: string) => fold(s).split(/[^a-z0-9]+/).filter(Boolean);
const cache = new WeakMap<object, Keys>();

function keys(c: Searchable): Keys {
  let k = cache.get(c);
  if (!k) {
    const main = c.name.split(/(?<=\S)-/)[0]; // COMEDK names end "-Basavanagudi, Bengaluru"
    const joins = [...new Set([join(c.short), join(main), join(c.name)])];
    k = { joins, acr: c.aliases ?? [], words: [...new Set([...words(c.short), ...words(c.name), ...words(c.city)])], hay: [...joins, join(c.city)].join("|") };
    cache.set(c, k);
  }
  return k;
}

/** 0 = no match; higher is better. An empty query matches everything (1). */
export function score(c: Searchable, q: string): number {
  const qj = join(q);
  if (!qj) return 1;
  const k = keys(c);
  if (k.acr.includes(qj) || k.joins.includes(qj)) return 3;
  if (k.joins.some((j) => j.startsWith(qj)) || k.acr.some((a) => a.startsWith(qj))) return 2.5; // the whole query leads the name: "r v coll…"
  const toks = words(q).filter((t) => t.length > 1);
  if (toks.length && toks.every((t) => k.words.some((w) => w.startsWith(t)))) return 2;
  if (qj.length > 1 && (k.hay.includes(qj) || (toks.length > 1 && toks.every((t) => k.hay.includes(t))))) return 1;
  return 0;
}

/** The rows matching `q`, best first; ties keep the index order (type, then name). */
export function rank<T extends Searchable>(rows: T[], q: string): T[] {
  if (!join(q)) return rows;
  const hit: [number, number, T][] = [];
  rows.forEach((c, i) => { const s = score(c, q); if (s) hit.push([s, i, c]); });
  return hit.sort((a, b) => b[0] - a[0] || a[1] - b[1]).map((h) => h[2]);
}
