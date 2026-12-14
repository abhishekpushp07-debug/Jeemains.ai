// Phase 41 (REQ-1001, 1002): shared formats for the college tabs. ₹ in Indian grouping, lakh / crore in headlines,
// years as chips, dates as "12 Mar 2026", and "Not available" (quiet text, never blank or 0).
export const NA = "Not available"; // = api.NA (kept local so the adapter runs in plain Node for its tests)
export const isNA = (v: unknown) => v === undefined || v === null || v === "" || v === NA || (Array.isArray(v) && !v.length);
const group = (n: number) => Math.round(n).toLocaleString("en-IN");
/** ₹1,25,000 (rows). */
export const inr = (v: unknown): string | null => (typeof v === "number" ? `₹${group(v)}` : null);
/** ₹2.1 lakh / ₹1.2 crore at ≥ 1 lakh (headlines); smaller amounts in full. */
export function inrShort(v: unknown): string | null {
  if (typeof v !== "number") return null;
  // 2 decimals under 10 (₹1.25 lakh, never rounded up to ₹1.3), 1 above (₹21.5 lakh)
  // (+1e-6: 1.15 is 1.1499999… in binary; without it ₹1,15,000 would read ₹1.14 lakh)
  const t = (x: number) => (x < 10 ? Math.floor(x * 100 + 1e-6) / 100 : Math.floor(x * 10 + 1e-6) / 10).toString();
  if (v >= 1e7) return `₹${t(v / 1e7)} crore`;
  if (v >= 1e5) return `₹${t(v / 1e5)} lakh`;
  return `₹${group(v)}`;
}
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
/** "2026-03-12" → "12 Mar 2026"; "2025-06" → "Jun 2025". */
export function day(s: unknown): string | null {
  const m = typeof s === "string" ? /^(\d{4})-(\d{2})(?:-(\d{2}))?/.exec(s) : null;
  if (!m) return isNA(s) ? null : String(s);
  const mon = MONTHS[Number(m[2]) - 1] ?? m[2];
  return m[3] ? `${Number(m[3])} ${mon} ${m[1]}` : `${mon} ${m[1]}`;
}
export const host = (u: string) => u.replace(/^https?:\/\/(www\.)?/, "").split("/")[0];
export const num = (v: unknown): string | null => (typeof v === "number" ? group(v) : null);
export const str = (v: unknown): string | null => (isNA(v) ? null : String(v));
