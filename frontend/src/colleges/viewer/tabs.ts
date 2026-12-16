// Phase 40 + 41: college story model and tab templates. One story = one SECTION; each section has 1–6 TABS, each one
// aspect, each fitting one screen at 340×720 with the header visible (no vertical scrolling anywhere).
// Phase 41: every section has its own templates (REQ-984..999). They read only the Model from fields.ts (the one
// mapping layer that Phase 42 will point at college.v3). A fit guard estimates each tab's height at the narrowest
// content width (340 px screen → 272 px of text) with the real type sizes; anything too long moves to a "(contd.)" tab.
import type { College, Picture, Story } from "../api";
import type { LeadData } from "../medical/Lead";
import { readSection, readV3, type Aspect, type Fact, type GridTile, type LinkItem, type Model, type Row, type Segment } from "./fields";
import { NA } from "./format";
import LIMITS from "./limits.json"; // Phase 42a: the same file the college.v3 checker reads

export type Link = LinkItem;
export type Tab = {
  id: string; // `${section}-${n}`
  kind: "photo" | "band" | "text" | "points" | "tiles" | "ranks" | "list" | "route" | "big" | "chips" | "seats" | "links" | "end" | "lead" | "skeleton" | "segments" | "grid"; // skeleton: Phase 54, a medical section still loading; segments / grid: Phase 56
  lead?: LeadData; // Phase 50: a presented medical tab (headline, big numbers, one visual)
  segments?: Segment[]; grid?: GridTile[]; // Phase 56: engineering v2
  title?: string;
  text?: string; // text tab body; photo note
  points?: string[];
  facts?: Fact[]; // tiles, big numbers, fee breakdown (list of facts)
  rows?: Row[]; // list / ranks
  steps?: string[]; // route
  chips?: string[]; chipOn?: number; // chips tab, quota chips above a list
  seats?: Model["seats"];
  links?: Link[];
  head?: { label: string; value: string } | null; // fees headline (lakh)
  note?: string; // a quiet line under the content
  year?: string | null; // year chip next to the title
  pic?: Picture | null; // photo / band: the photo; info tabs: the dimmed backdrop
  caption?: string;
  sources?: { host: string; url: string; official?: boolean }[]; // official: the college's own site (Phase 43a)
  checked?: string | null;
  tid?: string; // the content's testID (kept from 39b: college-story-fees, -rankings …)
  retry?: boolean; // Phase 42a: a section that could not be fetched: the glass error with Retry
};
export type Section = { key: string; title: string; tabs: Tab[]; trimmed: number };

export const MAX_TABS = LIMITS.max_tabs, MAX_POINTS = LIMITS.per_tab.points, MAX_ROWS = LIMITS.per_tab.list;
const CAP = LIMITS.per_tab;
/** The tallest an info tab's glass may be (px) on a 340×720 screen once the header and both insets are taken. */
export const FIT_PX = LIMITS.fit_px; // 720 − header (88 + a 24 px status bar) − 40 px bottom inset/margin − 88 px slack
/** The tallest the lower glass band of a photo tab may be: the photo stays the hero. */
export const BAND_PX = LIMITS.band_px; // at most about half the 720 px screen

// ---- the height estimate (272 px of text at 340 px; type sizes from theme.type) ----
const lines = (s: string | null | undefined, perLine: number) => Math.max(1, Math.ceil((s ?? NA).length / perLine));
const sum = <T,>(xs: T[] | undefined, f: (x: T) => number) => (xs ?? []).reduce((a, x) => a + f(x), 0);
export function tabHeight(t: Tab): number {
  const head = (t.title ? lines(t.title, 22) * 24 + 14 : 0) + (t.kind === "photo" ? 0 : 30 + 14) /* the source chip line, added after templating */ + (t.note ? lines(t.note, 40) * 16 + 14 : 0);
  const body = (() => {
    switch (t.kind) {
      case "band": case "points": return sum(t.points, (p) => lines(p, 34) * 20 + 10);
      case "text": return lines(t.text, 34) * 22;
      case "tiles": { let h = 0; for (let i = 0; i < (t.facts ?? []).length; i += 2) h += Math.max(...t.facts!.slice(i, i + 2).map((f) => 38 + lines(f.value, 13) * 20)) + 10; return h; }
      case "ranks": return sum(t.rows, (r) => Math.max(64, lines(r.label, 18) * 20 + 24) + 8);
      case "list": return (t.head ? 64 : 0) + (t.chips ? 46 : 0) + sum(t.rows, (r) => Math.max(48, lines(r.label, 22) * 20 + (r.sub ? lines(r.sub, 30) * 16 : 0) + 20)) + sum(t.facts, (f) => Math.max(44, lines(f.label, 18) * 20 + 22));
      case "route": return sum(t.steps, (s) => lines(s, 28) * 20 + 22);
      case "big": return sum(t.facts, (f) => 30 + lines(f.value, 14) * 34 + 10);
      case "chips": { let w = 0, r = 1; (t.chips ?? []).forEach((c) => { const cw = c.length * 7.6 + 30; if (w + cw > 272) { r++; w = 0; } w += cw + 8; }); return r * 42; }
      case "seats": return 120;
      case "links": return sum(t.links, (l) => Math.max(52, lines(l.label, 24) * 20 + (l.sub || !l.url ? lines(l.sub, 30) * 16 : 0) + 20) + 8 + (l.chip ? 30 : 0));
      case "lead": { const L = t.lead!; const v = L.visual;
        const vis = v.kind === "chips" ? Math.ceil(v.items.length / 3) * (v.items.some((x) => x.sub) ? 62 : 48) : v.kind === "bar" ? 24 + Math.ceil(Math.min(4, v.parts.length) / 2) * 18 : v.kind === "spark" ? 100 : Math.ceil(v.items.length / 2) * 44;
        return lines(L.headline, 26) * 24 + sum(L.lines, (l) => lines(l, 34) * 20 + 10) + 92 + bigExtra(L) + vis + (L.stateQuota ? 54 : 0) + (L.seeAll ? 54 : 0) + 30
          + sum(t.links, (l) => Math.max(52, lines(l.label, 24) * 20 + 20) + 8); }
      case "segments": return sum(t.segments, segHeight) + Math.max(0, (t.segments ?? []).length - 1) * 10;
      case "grid": return Math.ceil((t.grid ?? []).length / 2) * 52;
      default: return 0;
    }
  })();
  return 36 + head + body;
}
/** Phase 56: a segment card's height at 340 px: padding, the icon + title row, the chip rows (240 px of chips), the source line. */
export function segHeight(g: Segment): number {
  let w = 0, r = 1;
  g.chips.forEach((c) => { const cw = Math.min(240, c.length * 7.4 + 24); if (w + cw > 240) { r++; w = 0; } w += cw + 6; });
  let sw = 0, sr = 1; // Phase 58: one source link per page, the line may wrap
  (g.sources ?? []).forEach((x) => { const lw = x.label.length * 6.6 + 24; if (sw + lw > 240) { sr++; sw = 0; } sw += lw; });
  return 28 + 32 + 8 + r * 34 + 26 + (sr - 1) * 22;
}
/** Phase 51 (iteration_67): long amounts do not fit 3 tiles a row at 340 px: "₹7,00,000" two a row, "₹21,95,000" one a row. */
export const bigWraps = (lead: { big: { value: string }[] }): "row" | "half" | "full" =>
  lead.big.length > 1 && lead.big.some((b) => b.value.length >= 9) ? "full" : lead.big.length === 3 && lead.big.some((b) => b.value.length >= 7) ? "half" : "row";
const bigExtra = (lead: { big: { value: string }[] }) => ({ row: 0, half: 66, full: (lead.big.length - 1) * 66 })[bigWraps(lead)];
export const fits = (t: Tab) => t.kind === "photo" || t.kind === "end" || tabHeight(t) <= (t.kind === "band" ? BAND_PX : FIT_PX);

/** Splits a list across tabs: at most `max` items each, and fewer when the tab would not fit. */
function chunk<T>(items: T[], max: number, make: (part: T[], k: number) => Tab): Tab[] {
  const out: Tab[] = [];
  let part: T[] = [];
  const flush = () => { if (part.length) { out.push(make(part, out.length)); part = []; } };
  items.forEach((it) => {
    if (part.length >= max || (part.length && !fits(make([...part, it], out.length)))) flush();
    part.push(it);
  });
  flush();
  return out;
}
function sentences(s: string, max = 230): string[] {
  if (s.length <= max) return [s];
  const out: string[] = [];
  let cur = "";
  s.split(/(?<=[.!?])\s+/).forEach((x) => { if (cur && (cur + " " + x).length > max) { out.push(cur); cur = x; } else cur = cur ? `${cur} ${x}` : x; });
  if (cur) out.push(cur);
  // never a tab with a scrap of text: a piece under 60 characters joins its neighbour
  return out.reduce<string[]>((acc, x) => { if (acc.length && (x.length < 60 || acc[acc.length - 1].length < 60)) acc[acc.length - 1] += ` ${x}`; else acc.push(x); return acc; }, []);
}
const contd = (t: string, k: number) => (k ? `${t} (contd.)` : t);
const T = (t: Omit<Tab, "id">): Tab => ({ id: "", ...t });

/** The section's templates (REQ-985..999), in order. Photo tabs get the section's photos; info tabs get backdrops. */
function templates(m: Model): Tab[] {
  const out: Tab[] = [];
  const add = (ts: Tab[]) => ts.forEach((t) => out.push(t));
  const aspects = (as: Aspect[], kind: "band" | "points", photos: Picture[]) => as.forEach((a, i) =>
    add(chunk(a.points, kind === "band" ? CAP.band : MAX_POINTS, (part, k) => T({ kind, title: contd(a.title, k), points: part, pic: kind === "band" ? photos[(i + 1) % photos.length] : undefined }))));
  const pics = m.pictures;
  const led = ["campus", "campus_life", "hostel_life", "about", "opportunities", "placements", "clinical"].includes(m.key) && pics.length > 0;
  switch (m.key) {
    case "campus": // REQ-985: each tab one full-bleed photo, landmark caption, a one-line note, the credit
      pics.forEach((p, i) => out.push(T({ kind: "photo", pic: p, caption: p.caption, text: m.notes[i] ?? (i === 0 ? m.summary ?? undefined : undefined) })));
      if (!pics.length) { if (m.summary) out.push(T({ kind: "text", title: m.title, text: m.summary })); aspects([{ title: "Landmarks", points: m.notes }].filter((a) => a.points.length), "points", []); }
      break;
    case "campus_life": case "hostel_life": case "opportunities": // REQ-986/987/997: an opening photo, then one aspect per tab on a soft lower band
      if (led) out.push(T({ kind: "photo", pic: pics[0], caption: pics[0].caption, text: m.summary ?? undefined }));
      else if (m.summary) out.push(T({ kind: "text", title: m.title, text: m.summary }));
      aspects(m.aspects, led ? "band" : "points", pics);
      break;
    case "about": // REQ-988
      if (led) out.push(T({ kind: "photo", pic: pics[0], caption: pics[0].caption, text: m.summary && m.summary.length <= 140 ? m.summary : undefined }));
      add(chunk(m.glance, CAP.tiles, (part, k) => T({ kind: "tiles", title: contd("At a glance", k), facts: part })));
      if (m.summary && !(led && m.summary.length <= 140)) sentences(m.summary).forEach((t, k) => out.push(T({ kind: "text", title: k ? undefined : m.title, text: t })));
      add(chunk(m.special, MAX_POINTS, (part, k) => T({ kind: "points", title: contd("Why it's special", k), points: part })));
      aspects(m.aspects, "points", []);
      break;
    case "rankings": // REQ-989: big numerals, year chips; ≥ 3 types on tab 1
      add(chunk(m.ranks, CAP.ranks, (part, k) => T({ kind: "ranks", title: contd("Rankings", k), rows: part, tid: k ? undefined : "college-story-rankings" })));
      aspects(m.aspects, "points", []);
      break;
    case "courses": // REQ-990
      if (m.seats) out.push(T({ kind: "seats", title: "MBBS seats", seats: m.seats }));
      add(chunk(m.courses, MAX_ROWS, (part, k) => T({ kind: "list", title: contd(m.stream === "medical" ? "Courses" : "Programmes", k), rows: part, tid: k ? undefined : "college-story-programs" })));
      break;
    case "admission": // REQ-991/992: the route first, then closing ranks (Rank data first) / quota chips
      if (m.route.length) add(chunk(m.route, CAP.route, (part, k) => T({ kind: "route", title: contd("How you get in", k), steps: part })));
      add(chunk(m.cutoffs, MAX_ROWS, (part, k) => T({ kind: "list", title: contd("Closing ranks", k), rows: part, note: m.cutoffNote ?? undefined, tid: k ? undefined : "college-story-cutoffs" })));
      m.quotas.forEach((q, qi) => add(chunk(q.rows, CAP.quota_rows, (part, k) => T({ kind: "list", title: contd(q.quota, k), chips: m.quotas.map((x) => x.quota), chipOn: qi, rows: part, tid: qi || k ? undefined : "college-story-cutoffs" }))));
      aspects(m.aspects, "points", []);
      break;
    case "fees": // REQ-993/994
      add(chunk(m.fees, MAX_ROWS, (part, k) => T({ kind: "list", title: contd("Yearly fees", k), head: k ? null : m.feeHead, facts: part, year: m.year, tid: k ? undefined : "college-story-fees" })));
      if (m.byQuota.length) out.push(T({ kind: "list", title: "By quota", facts: m.byQuota, year: m.year }));
      if (m.bond !== undefined || m.stipend !== undefined) out.push(T({ kind: "big", title: "Bond & stipend", facts: [...(m.bond !== undefined ? [{ label: "Bond", value: m.bond }] : []), ...(m.stipend !== undefined ? [{ label: "Internship stipend / month", value: m.stipend }] : [])] }));
      m.extraTables.forEach((x) => add(chunk(x.rows, MAX_ROWS, (part, k) => T({ kind: "list", title: contd(x.title, k), facts: part, year: m.year }))));
      add(chunk(m.scholarships, CAP.points, (part, k) => T({ kind: "list", title: contd("Scholarships", k), rows: part })));
      aspects(m.aspects, "points", []);
      break;
    case "placements": case "clinical": // REQ-995/996
      if (led) out.push(T({ kind: "photo", pic: pics[0], caption: pics[0].caption, text: m.summary ?? undefined }));
      out.push(T({ kind: "big", title: m.numbersTitle ?? m.title, facts: m.numbers, year: m.year, tid: m.key === "placements" ? "college-story-placements" : "college-story-clinical" }));
      if (m.chips) add(chunk(m.chips.items, CAP.chips, (part, k) => T({ kind: "chips", title: contd(m.chips!.title, k), chips: part })));
      add(chunk(m.news, CAP.news, (part, k) => T({ kind: "links", title: contd("News", k), links: part })));
      aspects(m.aspects, led ? "band" : "points", pics);
      break;
    case "updates": // REQ-998
      add(chunk(m.updates, CAP.links, (part, k) => T({ kind: "links", title: contd("Updates", k), links: part })));
      aspects(m.aspects, "points", []);
      m.shared.forEach((t) => out.push(T(t))); // Phase 42c: the stream's exam feed, already split into tabs by the server
      break;
    case "contact": // REQ-999
      out.push(T({ kind: "links", title: "Contact", links: m.contact }));
      aspects(m.aspects, "points", []);
      break;
    default:
      if (m.summary) sentences(m.summary).forEach((t, k) => out.push(T({ kind: "text", title: k ? undefined : m.title, text: t })));
      aspects(m.aspects, "points", []);
  }
  return out;
}

/** REQ-1008: a v1 / v2 story as v3 tabs (the Phase 41 templates on the fields.ts Model). */
export const fromV2 = (s: Story, c: College) => templates(readSection(s, c));

export function toSection(s: Story, c: College): Section {
  // Phase 42a (REQ-1012): a section not fetched yet shows one quiet "Loading…" tab (its id is no real tab's, so it is never
  // "seen"); one that could not be fetched (offline) shows the glass error with Retry (REQ-980)
  if (s.lazy) return { key: s.key, title: s.title, trimmed: 0, tabs: [{ id: `${s.key}-loading`, kind: "text", title: s.title, pic: s.pictures?.[0] ?? c.hero ?? null,
    ...(s.failed ? { retry: true, text: "Internet nahi mil raha. Net check karke Retry dabao." } : { text: "Loading…" }) }] };
  const m = readSection(s, c);
  const v3 = readV3(s);
  const all = v3 ? v3.map((t) => T(t)) : templates(m);
  const kept = all.slice(0, MAX_TABS);
  const backdrops = m.pictures.length ? m.pictures : m.cover ? [m.cover] : [];
  const tabs: Tab[] = kept.map((t, n) => ({
    ...t, id: `${s.key}-${n}`,
    pic: t.kind === "photo" || t.kind === "band" ? t.pic ?? backdrops[0] ?? null : backdrops.length ? backdrops[n % backdrops.length] : null,
    ...(t.kind === "photo" ? {} : { sources: t.sources ?? m.sources, checked: t.checked ?? m.checked }), // a v3 tab has its own
  }));
  if (!tabs.length) tabs.push({ id: `${s.key}-0`, kind: "text", title: s.title, text: NA, pic: backdrops[0] ?? null, sources: m.sources });
  return { key: s.key, title: s.title, tabs, trimmed: all.length - kept.length };
}

/** Phase 43a (REQ-1048): the college's official website, from its Contact section (v1/v2 `website`, the cover's quick
 * `website`, or a v3 Contact tab's globe link); null when it is not known. */
export function officialSite(stories: Story[]): string | null {
  const d: any = stories.find((s) => s.key === "contact")?.data ?? {};
  if (typeof d.website === "string" && /^https?:\/\//.test(d.website)) return d.website;
  return (d.tabs ?? []).flatMap((t: any) => t.links ?? []).find((l: any) => l.icon === "globe" && /^https?:\/\//.test(l.url ?? ""))?.url ?? null;
}
const hostOf = (u: string) => u.replace(/^https?:\/\/(www\.)?/, "").split("/")[0];
/** Every tab of a published section gets the "Official website" chip on its source line (a source already on that site is relabelled). */
function withSite(sec: Section, site: string | null, keepHosts = false): Section {
  if (!site) return sec;
  const h = hostOf(site);
  return { ...sec, tabs: sec.tabs.map((t) => t.id.endsWith("-loading") || t.kind === "end" ? t : {
    ...t, sources: !keepHosts && (t.sources ?? []).some((x) => hostOf(x.url) === h) ? t.sources!.map((x) => (hostOf(x.url) === h ? { ...x, official: true } : x))
      : [...(t.sources ?? []), { host: "Official website", url: site, official: true }] }) };
}

export function toSections(stories: Story[], c: College): Section[] {
  const site = officialSite(stories);
  // Phase 53: a medical Updates tab always names each admissions source by its domain (+ the Official website chip), one label for every college
  const out = stories.map((s) => withSite(toSection(s, c), site, c.stream === "medical" && s.key === "updates"));
  const last = out[out.length - 1];
  if (last) {
    if (last.tabs.length >= MAX_TABS) last.trimmed += 1;
    last.tabs = [...last.tabs.slice(0, MAX_TABS - 1), { id: `${last.key}-end`, kind: "end", pic: null }]; // REQ-977
  }
  return out;
}
