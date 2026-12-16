// Phase 41: the ONE mapping layer between stored college data and the tab templates. Templates (tabs.ts) read only this
// Model; Phase 42 (college.v3) changes this file and nothing else. Today it reads college.v2 stories (and v1 mapped to v2).
// Phase 42a (REQ-1008): a college.v3 section is already split into tabs: readV3 reads it natively (the same conversion
// as the checker's v3.display, so the checker's height estimate sees what the phone shows). v1 / v2 stories still go
// through readSection + the tab templates (tabs.ts fromV2), unchanged.
import type { LeadData } from "../medical/Lead";
import type { College, Picture, Story } from "../api";
import { day, host, inr, inrShort, isNA, num, str } from "./format";

export type Fact = { label: string; value: string | null }; // null → "Not available" in quiet text
export type Aspect = { title: string; points: string[] };
export type CutLink = { exam: string; college: string; branch: string; category: string; close?: number }; // Phase 56: a JoSAA row -> Rank
export type Row = { label: string; sub?: string; value?: string | null; chip?: string; link?: CutLink };
/** Phase 56 (REQ-1225): one segment card: icon, title, 2-4 fact chips, its source line (a college claim says so). */
export type Segment = { key: string; icon: string; title: string; chips: string[]; sources: { url: string; label: string }[]; claim?: boolean; claim_label?: string };
export type GridTile = { key: string; icon: string; label: string; on: boolean };
export type LinkItem = { icon: "bell" | "news" | "phone" | "mail" | "globe" | "pin"; label: string; sub?: string; chip?: string; url: string | null; testID: string };
export type Model = {
  key: string; title: string; stream: "engineering" | "medical";
  pictures: Picture[]; cover: Picture | null;
  sources: { host: string; url: string }[]; checked: string | null;
  summary: string | null;
  notes: string[]; // campus: one note per photo (landmarks)
  aspects: Aspect[]; // photo-led sections: clubs / fests / sports …, hostels / mess …, research / startups …
  glance: Fact[]; special: string[]; // about
  ranks: (Row & { url?: string })[];
  courses: Row[]; seats: { total: number; aiq: number | null; state: number | null } | null;
  route: string[]; cutoffs: Row[]; cutoffNote: string | null; quotas: { quota: string; rows: Row[] }[];
  fees: Fact[]; feeHead: { label: string; value: string } | null; byQuota: Fact[]; bond: string | null | undefined; stipend: string | null | undefined;
  scholarships: Row[]; extraTables: { title: string; rows: Fact[] }[];
  numbers: Fact[]; numbersTitle: string | null; chips: { title: string; items: string[] } | null; year: string | null;
  news: LinkItem[]; updates: LinkItem[]; contact: LinkItem[];
  shared: V3Tab[]; // Phase 42c: the stream's exam Updates feed, after the college's own notices
};

/** A college.v3 tab as the phone draws it (tabs.ts Tab without its id / backdrop plumbing). */
export type V3Tab = {
  kind: "photo" | "band" | "text" | "points" | "tiles" | "ranks" | "list" | "route" | "big" | "chips" | "seats" | "links" | "lead" | "segments" | "grid"; lead?: LeadData; segments?: Segment[]; grid?: GridTile[];
  title?: string; text?: string; caption?: string; note?: string; year?: string | null; points?: string[]; facts?: Fact[]; rows?: Row[]; steps?: string[];
  chips?: string[]; chipOn?: number; seats?: Model["seats"]; links?: LinkItem[]; head?: { label: string; value: string } | null; pic?: Picture | null;
  sources?: { host: string; url: string }[]; checked?: string | null; tid?: string;
};
const V3_TID: Record<string, string> = { rankings: "college-story-rankings", fees: "college-story-fees", admission: "college-story-cutoffs", courses: "college-story-programs",
  placements: "college-story-placements", clinical: "college-story-clinical" };
const LINK_TID: Record<string, string> = { bell: "college-story-update", news: "college-story-news", phone: "college-story-call", mail: "college-story-mail", globe: "college-story-web", pin: "college-story-address" };
/** A checked v3 value → the phone's words (null → quiet "Not available"). */
const v3Value = (v: any): string | null => (isNA(v) ? null : typeof v === "number" ? num(v) : typeof v === "string" ? v
  : "inr" in v ? inr(v.inr) : "lpa" in v ? `${v.lpa} LPA` : `${v.percent}%`);
const v3Sources = (srcs: string[] = []) => [...new Map(srcs.map((u) => [host(u), u])).entries()].slice(0, 2).map(([h, u]) => ({ host: h, url: u }));

/** Phase 42c (REQ-1030): the shared exam feed of an Updates section (server-checked v3 links tabs), with its own testIDs. */
export function sharedTabs(s: Story): V3Tab[] {
  if (s.key !== "updates" || !s.shared?.tabs?.length) return [];
  let n = 0;
  return readTabs(s.shared.tabs, "").map((t) => ({ ...t, links: t.links?.map((l) => ({ ...l, testID: `college-story-shared-update-${n++}` })) }));
}

/** REQ-1008: a college.v3 section's tabs, as stored (null: not a v3 section); an Updates section ends with the shared feed. */
export function readV3(s: Story): V3Tab[] | null {
  const d: any = s.data;
  if (d?.format !== "college.v3") return null;
  // Phase 50: a medical section comes presented by the server (data.lead: template sentences + numbers + a visual)
  if (Array.isArray(d.lead)) return d.lead.map((t: any, i: number) => t.kind === "lead" ? leadTab(t) : readTabs([t], i ? "" : V3_TID[s.key])[0]);
  return [...readTabs(d.tabs, V3_TID[s.key]), ...sharedTabs(s)];
}

function leadTab(t: any): V3Tab {
  const links = t.links ? readTabs([{ kind: "links", links: t.links }], "")[0].links : undefined;
  return { kind: "lead", title: t.title, sources: v3Sources(t.sources), checked: day(t.checked_on), ...(t.tid ? { tid: t.tid } : {}), ...(links ? { links } : {}),
    lead: { headline: t.headline, lines: t.lines ?? [], big: t.big ?? [], visual: t.visual, seeAll: t.see_all ?? null, seeLabel: t.see_label ?? "", stateQuota: t.state_quota ?? null } };
}

function readTabs(tabs: any[], first: string | undefined): V3Tab[] {
  let tid = first;
  const count: Record<string, number> = {};
  return tabs.map((t, ti) => {
    const kind = t.kind === "table" || t.kind === "quota" ? "list" : t.kind;
    const out: V3Tab = { kind, ...(t.title ? { title: t.title } : {}), ...(t.note ? { note: t.note } : {}), ...(t.year ? { year: String(t.year) } : {}),
      sources: v3Sources(t.sources), checked: day(t.checked_on) };
    if (t.kind === "photo") Object.assign(out, { caption: t.caption, ...(t.text ? { text: t.text } : {}) });
    if (t.kind === "text") out.text = t.text;
    if (t.pic) out.pic = t.pic;
    if (t.kind === "band" || t.kind === "points") out.points = t.points;
    if (t.kind === "tiles" || t.kind === "big" || t.kind === "table") out.facts = t.facts.map((f: any) => ({ label: f.label, value: v3Value(f.value) }));
    if (t.head) out.head = { label: t.head.label, value: inrShort(t.head.value.inr)! };
    if (t.kind === "ranks") out.rows = t.rows.map((r: any) => ({ label: r.type, value: r.rank === "Not ranked" || isNA(r.rank) ? null : `#${r.rank}`, chip: r.year ? String(r.year) : undefined }));
    if (t.kind === "list" || t.kind === "quota") out.rows = t.rows.map((r: any) => ({ label: r.label, ...(r.sub ? { sub: r.sub } : {}), ...(r.value !== undefined ? { value: v3Value(r.value) } : {}), ...(r.link ? { link: r.link } : {}) }));
    if (t.kind === "segments") out.segments = t.segments; // Phase 56: engineering v2 (server templates)
    if (t.kind === "grid") out.grid = t.grid; // a row with no value (a name: alumni, founder) shows no "Not available"
    if (t.kind === "quota") Object.assign(out, { chips: t.quotas, chipOn: t.on });
    if (t.kind === "route") out.steps = t.steps;
    if (t.kind === "chips") out.chips = t.chips;
    if (t.kind === "seats") out.seats = t.seats;
    if (t.kind === "links") out.links = t.links.map((l: any, i: number) => {
      const base = LINK_TID[l.icon], n = (count[base] = (count[base] ?? -1) + 1);
      return { icon: l.icon, label: l.label, sub: l.sub ?? (l.date && /^https?:/.test(l.url ?? "") ? `${day(l.date)} · ${host(l.url)}` : undefined), chip: l.chip, url: l.url ?? null,
        testID: l.icon === "bell" || l.icon === "news" ? `${base}-${n}` : n ? `${base}-${ti}-${i}` : base };
    });
    if (tid && ["ranks", "list", "big"].includes(kind)) { out.tid = tid; tid = ""; }
    return out;
  });
}

const cards = (d: any): any[] => d?.cards ?? [];
const pointsOf = (d: any, re: RegExp) => cards(d).filter((c) => re.test(c.title ?? "") && (c.points ?? []).length).flatMap((c) => c.points as string[]);

export function readSection(s: Story, c: College): Model {
  const d: any = s.data ?? {};
  const medical = (c.stream ?? "engineering") === "medical";
  const srcs: string[] = d.sources ?? [];
  const m: Model = {
    key: s.key, title: s.title, stream: medical ? "medical" : "engineering", pictures: s.pictures ?? [],
    cover: c.hero ?? c.stories?.find((x) => x.key === "campus")?.pictures[0] ?? null,
    sources: [...new Map(srcs.map((u) => [host(u), u])).entries()].slice(0, 2).map(([h, u]) => ({ host: h, url: u })),
    checked: day(d.checked_on), summary: str(d.summary), notes: [], aspects: [], glance: [], special: [], ranks: [], courses: [], seats: null,
    route: [], cutoffs: [], cutoffNote: null, quotas: [], fees: [], feeHead: null, byQuota: [], bond: undefined, stipend: undefined,
    scholarships: [], extraTables: [], numbers: [], numbersTitle: null, chips: null, year: d.year ? String(d.year) : null, news: [], updates: [], contact: [], shared: sharedTabs(s),
  };
  const pointCards = cards(d).filter((x) => (x.points ?? []).length);
  if (s.key === "campus") m.notes = pointCards.flatMap((x) => x.points);
  else if (["campus_life", "hostel_life", "opportunities", "placements", "clinical"].includes(s.key))
    m.aspects = pointCards.filter((x) => !/scholar/i.test(x.title)).map((x) => ({ title: x.title, points: x.points }));
  // other point cards of these sections still get their own tabs (nothing in the data is silently left out)
  if (["rankings", "fees", "updates", "contact"].includes(s.key)) m.aspects = pointCards.filter((x) => !/scholar/i.test(x.title)).map((x) => ({ title: x.title, points: x.points }));
  if (s.key === "about") {
    const facts: Record<string, unknown> = Object.assign({}, ...cards(d).filter((x) => x.facts).map((x) => x.facts));
    const est = facts.Established ?? facts.established;
    m.glance = [
      { label: "Established", value: str(est) },
      { label: "Type", value: str(facts.Type ?? c.type) },
      { label: "City", value: [c.city, c.state].filter((x) => !isNA(x)).join(", ") || null },
      { label: "Campus", value: str(facts["Campus size"] ?? facts.Campus ?? facts.campus_acres) },
      ...(medical ? [{ label: "Hospital", value: str(facts["Attached hospital"] ?? facts.Hospital) }] : []),
      ...Object.entries(facts).filter(([k]) => !/^(established|type|campus size|campus|attached hospital|hospital|campus_acres)$/i.test(k)).map(([k, v]) => ({ label: k, value: str(v) })),
    ];
    m.special = pointsOf(d, /special|why|highlight/i);
    m.aspects = pointCards.filter((x) => !/special|why|highlight/i.test(x.title)).map((x) => ({ title: x.title, points: x.points }));
  }
  if (s.key === "rankings") m.ranks = (d.items ?? []).map((r: any) => ({ label: r.type, value: r.rank === "Not ranked" || isNA(r.rank) ? null : `#${r.rank}`, chip: r.year ? String(r.year) : undefined, url: r.source }));
  if (s.key === "courses") {
    m.courses = (d.programs ?? []).map((p: any) => ({ label: p.name, sub: !isNA(p.duration_years) ? `${p.duration_years} yr` : undefined, value: p.seats?.total != null ? `${num(p.seats.total)} seats` : null }));
    const named = new Set(m.courses.map((r) => r.label.toLowerCase()));
    const generic = /^(courses|programmes|programs|branches)$/i; // a card titled like the section adds nothing as a subtitle
    pointCards.forEach((x) => x.points.forEach((pt: string) => { if (![...named].some((n) => n.includes(pt.toLowerCase()))) m.courses.push({ label: pt, sub: generic.test(x.title) ? undefined : x.title }); }));
    const mbbs = (d.programs ?? []).find((p: any) => /mbbs/i.test(p.name) && typeof p.seats?.total === "number");
    if (medical && mbbs) m.seats = { total: mbbs.seats.total, aiq: typeof mbbs.seats.aiq === "number" ? mbbs.seats.aiq : null, state: typeof mbbs.seats.state === "number" ? mbbs.seats.state : null };
  }
  if (s.key === "admission") {
    // Phase 42a: the section brings our Rank data's rows (rank_rows); the full page (older cache) had them in sections.cutoffs
    const rows: any[] = s.cutoffs_from === "rank_data" ? s.rank_rows ?? c.sections?.cutoffs?.data?.rows ?? [] : d.rows ?? [];
    const couns = [...new Set(rows.map((r) => r.counselling).filter(Boolean))];
    const COUNS = /^(josaa|csab|mcc|comedk|kea|state counselling)/i; // some exam lists name the counselling: shown as counselling
    const exams: string[] = d.exams ?? [];
    const allCouns = [...new Set([...exams.filter((e) => COUNS.test(e)), ...couns])];
    m.route = [...exams.filter((e) => !COUNS.test(e)).map((e) => `Exam: ${e}`), ...allCouns.map((x) => `Counselling: ${x}`), ...pointsOf(d, /step|how|process|route/i)];
    if (medical) {
      const by = new Map<string, Row[]>();
      rows.forEach((r) => { const q = r.quota ?? "Other"; by.set(q, [...(by.get(q) ?? []), { label: r.category, sub: [r.round, r.counselling].filter(Boolean).join(" · "), value: num(r.closing_rank) ?? str(r.closing_score), chip: String(r.year ?? "") }]); });
      m.quotas = [...by.entries()].map(([quota, rs]) => ({ quota, rows: rs }));
    } else {
      const first = rows[0]?.category;
      m.cutoffs = rows.filter((r) => r.category === first).slice(0, 8).map((r) => ({ label: r.branch ?? r.quota ?? r.program ?? "—", sub: [r.category, r.round].filter(Boolean).join(" · "), value: num(r.closing_rank) ?? str(r.closing_score), chip: String(r.year ?? "") }));
      m.cutoffNote = s.cutoffs_from === "rank_data" ? "Closing ranks from Wit Cards Rank data" : null;
    }
    m.aspects = pointCards.filter((x) => !/step|how|process|route/i.test(x.title)).map((x) => ({ title: x.title, points: x.points }));
  }
  if (s.key === "fees") {
    if (d.by_quota) {
      m.byQuota = Object.entries({ govt: "Govt quota", management: "Management", nri: "NRI" }).map(([q, l]) => ({ label: `${l} / yr`, value: inr(d.by_quota[q]) }));
      const g = inrShort(d.by_quota.govt);
      if (g) m.feeHead = { label: "Govt quota tuition / yr", value: g };
    } else if (inrShort(d.tuition_per_year_inr)) m.feeHead = { label: "Tuition / yr", value: inrShort(d.tuition_per_year_inr)! };
    m.fees = [
      // the tuition is the headline (lakh) when there is one, so it is not repeated as a row (iteration_52 note)
      ...(d.by_quota || inrShort(d.tuition_per_year_inr) ? [] : [{ label: "Tuition / yr", value: inr(d.tuition_per_year_inr) }]),
      ...(d.hostel_mess_per_year_inr !== undefined ? [{ label: "Hostel & mess / yr", value: inr(d.hostel_mess_per_year_inr) }] : []),
      ...(d.hostel_per_year_inr !== undefined ? [{ label: "Hostel / yr", value: inr(d.hostel_per_year_inr) }] : []),
      ...(d.mess_per_year_inr !== undefined ? [{ label: "Mess / yr", value: inr(d.mess_per_year_inr) }] : []),
      { label: "One-time", value: inr(d.one_time_inr) },
    ];
    if (d.bond !== undefined) m.bond = d.bond === "No bond" ? "No bond" : d.bond?.years ? `${d.bond.years} yr · ${inrShort(d.bond.penalty_inr) ?? "penalty not available"}` : null;
    if (d.stipend_per_month_inr !== undefined) m.stipend = inr(d.stipend_per_month_inr);
    m.scholarships = pointsOf(d, /scholar/i).map((pt) => { const [a, ...b] = pt.split(/:\s+| — | - /); return b.length ? { label: a, sub: b.join(" · ") } : { label: pt }; });
    m.extraTables = cards(d).filter((x) => x.facts).map((x) => ({ title: x.title, rows: Object.entries(x.facts).map(([k, v]) => ({ label: k, value: typeof v === "number" ? inr(v) : str(v) })) }));
  }
  if (s.key === "placements") {
    m.numbersTitle = "Placements";
    m.numbers = [{ label: "Median", value: isNA(d.median_lpa) ? null : `${d.median_lpa} LPA` }, { label: "Highest", value: isNA(d.highest_lpa) ? null : `${d.highest_lpa} LPA` }, { label: "Placed", value: typeof d.percent_placed === "number" ? `${d.percent_placed}%` : null }];
    if ((d.top_recruiters ?? []).length) m.chips = { title: "Top recruiters", items: d.top_recruiters };
  }
  if (s.key === "clinical") {
    m.numbersTitle = str(d.hospital_name) ?? "Hospital";
    m.numbers = [{ label: "Beds", value: num(d.beds) }, { label: "Daily OPD", value: num(d.daily_opd) }];
    if ((d.specialities ?? []).length) m.chips = { title: "Specialities", items: d.specialities };
  }
  if (s.key === "placements" || s.key === "clinical")
    m.news = (d.news ?? []).slice(0, 3).map((n: any, i: number) => ({ icon: "news", label: n.headline, sub: `${day(n.date) ?? ""} · ${host(n.source)}`, url: n.source, testID: `college-story-news-${i}` }));
  if (s.key === "updates") m.updates = (d.items ?? []).slice(0, 5).map((u: any, i: number) => ({ icon: "bell", label: u.title, chip: String(u.kind ?? "update").replace("_", " "), sub: `${day(u.date) ?? ""} · ${host(u.link)}`, url: u.link, testID: `college-story-update-${i}` }));
  if (s.key === "contact") {
    const map = d.map ? `https://www.google.com/maps/search/?api=1&query=${d.map.lat},${d.map.lng}` : null;
    const tel = isNA(d.phone) ? null : String(d.phone).replace(/[^\d+]/g, "");
    const addr = isNA(d.address) ? null : `${d.address}${isNA(d.pincode) ? "" : ` · ${d.pincode}`}`;
    const addrMap = addr ? map ?? `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${d.address} ${isNA(d.pincode) ? "" : d.pincode}`.trim())}` : null;
    m.contact = [
      { icon: "pin", label: addr ?? "Address", sub: addr ? "Address" : undefined, url: addrMap, testID: "college-story-address" },
      { icon: "phone", label: str(d.phone) ?? "Phone", sub: tel ? "Call" : undefined, url: tel ? `tel:${tel}` : null, testID: "college-story-call" },
      { icon: "mail", label: str(d.email) ?? "Email", sub: isNA(d.email) ? undefined : "Email", url: isNA(d.email) ? null : `mailto:${d.email}`, testID: "college-story-mail" },
      { icon: "globe", label: isNA(d.website) ? "Website" : host(d.website), sub: isNA(d.website) ? undefined : "Website", url: str(d.website), testID: "college-story-web" },
      { icon: "pin", label: "Map par dekho", sub: d.map ? `${d.map.lat}, ${d.map.lng}` : undefined, url: map, testID: "college-story-map" },
    ];
  }
  return m;
}
