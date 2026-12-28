// Phase 131 (REQ-13104 / 13105): the one band rule, used everywhere in "Meri chances". Bands only between the same rank type.
export type Item = { tag: "AIQ" | "State"; kind: "official" | "andaza"; name: string; page: string | null; city: string | null; type: string | null; course: string;
  quota: string; cat: string; rt: string; close?: number; low?: number; high?: number; single?: boolean; final: string; rounds?: [string, string, number | null][];
  source?: string; chip?: string; tap?: string; tier?: string; sites?: string[]; air_low?: number; air_high?: number; air_label?: string };
export type Band = "Safe" | "Possible" | "Reach";
export type Ranks = Partial<Record<string, number | null>>; // rank type -> the student's own rank of that type

/** Official single value c: Safe r <= 0.9c, Possible <= 1.1c, Reach <= 1.3c, else not listed.
 *  Andaza low/high: Safe r < low, Possible low..high, Reach <= 1.3 x high; one printed value: Possible <= 1.1v, Reach <= 1.3v (no invented low). */
export function bandOf(it: Item, ranks: Ranks): { band: Band; andaza: boolean; via?: string } | null {
  let r = ranks[it.rt] ?? null;
  let lo = it.low, hi = it.high, via: string | undefined;
  if (it.kind === "andaza" && !r && it.air_low && it.air_high && ranks.AIR) { r = ranks.AIR; lo = it.air_low; hi = it.air_high; via = "converted AIR"; }
  if (!r) return null;
  if (it.kind === "official") {
    const c = it.close!;
    const b: Band | null = r <= 0.9 * c ? "Safe" : r <= 1.1 * c ? "Possible" : r <= 1.3 * c ? "Reach" : null;
    return b ? { band: b, andaza: false } : null;
  }
  if (it.single) {
    const b: Band | null = r <= 1.1 * hi! ? "Possible" : r <= 1.3 * hi! ? "Reach" : null;
    return b ? { band: b, andaza: true, via } : null;
  }
  const b: Band | null = r < lo! ? "Safe" : r <= hi! ? "Possible" : r <= 1.3 * hi! ? "Reach" : null;
  return b ? { band: b, andaza: true, via } : null;
}

/** REQ-13114: the share card never shows the exact rank - only a band like "AIR 20k–25k". */
export function rankBand(r: number): string {
  const step = r < 10_000 ? 1_000 : r < 100_000 ? 5_000 : 25_000;
  const a = Math.floor(r / step) * step, b = a + step;
  const k = (n: number) => (n >= 1000 ? `${n / 1000}k` : String(n));
  return `AIR ${k(Math.max(a, 1))}–${k(b)}`;
}
