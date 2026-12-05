// My Tests' row of kind chips ("Sab · Chapter-wise · Student Choice · Score 200 · PYQ…") with the website's own numbers
// (5 Dec 2026: GET /api/my/tests → `kind_counts`). The website counts each kind under the same tab, exam and search as
// the list, but not the kind, so every chip shows its number at once; a kind it does not send has 0. A website that sends
// no `kind_counts` keeps today's row, counted from the rows on the phone. Pure: checked by tests/my_tests_kinds_check.js.

/** The kinds the website counts and narrows its own list to (`kind=`), as its KINDS; "mock" = the owner's mocks. */
export const SITE_KINDS = ["chapter", "pyq", "series", "choice", "high_chance", "matched", "shift", "misfire", "full", "score200", "mock"];
/** Always in the row when the website counts, in its order after "Sab". */
const FIXED = ["chapter", "choice", "score200", "pyq"];
/** An Offline Misfire made on this phone: counted here, never by the website. */
export const OFFLINE = "offline";

export type KindChip = { key: string; count?: number };

/** The website's numbers ({all, chapter: 2, …}, only kinds with tests); null when it sent none, or not numbers. */
export function readKindCounts(data: any): Record<string, number> | null {
  const kc = data?.kind_counts;
  if (!kc || typeof kc !== "object" || Array.isArray(kc) || !Number.isInteger(kc.all) || kc.all < 0) return null;
  const out: Record<string, number> = { all: kc.all };
  for (const k of SITE_KINDS) if (Number.isInteger(kc[k]) && kc[k] > 0) out[k] = kc[k];
  return out;
}

/** The website narrows the list itself only to a kind it counted tests of: then "Chapter-wise 5" opens those 5, past its first page. */
export const siteKind = (kind: string, kc: Record<string, number> | null) => !!kc && SITE_KINDS.includes(kind) && (kc[kind] || 0) > 0;

/** Kinds in the list the website does not count (a row without a kind is "other"; a kind new to the app): their chips have no number. */
export const uncountedKinds = (keys: string[]) => keys.filter((k) => !SITE_KINDS.includes(k) && k !== OFFLINE);

/** My Tests' own read of a tab's first page (before a kind): the website's query and the phone's cache key. Home warms the
 *  same key before the tap (plan_speed.md, S3), so the two can never drift apart. */
export const testsSearch = (tab: string, query = "", exam = "") => new URLSearchParams({ tab, page: "1", q: query, status: "all", exam }).toString();
export const testsKey = (uid: string, search: string) => `u.${uid}.tests.${search}`;

/** "Sab"'s number and the chips after it, the chosen one first (as before). `rows` = the kinds of the rows on the phone with
 *  how many; `offline` = the Offline Misfires in the list; `listed` = every row on the phone; `seen` = uncounted kinds seen
 *  in the whole list for these filters (kept while the website's narrowed list, which has none of them, is open). */
export function kindChips(kind: string, kc: Record<string, number> | null, rows: Map<string, number>, offline: number, listed: number, seen: string[] = []) {
  if (!kc) {
    const keys = (kind ? [kind] : []).concat([...rows.keys()].filter((k) => k !== kind));
    return { all: listed, chips: keys.map((k): KindChip => ({ key: k, count: rows.get(k) || 0 })), show: rows.size > 1 || !!kind };
  }
  const counted = SITE_KINDS.filter((k) => !FIXED.includes(k) && (kc[k] || 0) > 0);
  const uncounted = uncountedKinds([...new Set([...rows.keys(), ...seen])]);
  const order = [...FIXED, ...counted, ...(offline > 0 ? [OFFLINE] : []), ...uncounted];
  const keys = (kind ? [kind] : []).concat(order.filter((k) => k !== kind));
  const count = (k: string) => (SITE_KINDS.includes(k) ? kc[k] || 0 : k === OFFLINE ? offline : undefined);
  const all = kc.all + offline;
  return { all, chips: keys.map((k): KindChip => ({ key: k, count: count(k) })), show: all > 0 || !!kind };
}
