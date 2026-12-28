// Phase 130b (REQ-13053..13061): the owner's research ranges ("andaza"), shown only where no official value exists, always with the
// "Andaza · official nahi" chip, tier + site names, a dashed outline and no official source line. Bands are computed from low/high
// and labelled "andaza"; a TN state-rank range is compared only with a typed TN merit rank, its AIR conversion (the doc's own) only
// with the AIR and labelled as converted. Plus the marks -> AIR table: official printed points first, the doc's ranges between them.
import React, { useEffect, useState } from "react";
import { ActivityIndicator, StyleSheet, View } from "react-native";

import { Press, T } from "@/src/jl/components/ui";
import { rankColors as colors } from "@/src/jl/theme";
import { fmtRank } from "./neetApi";

export type Andaza = { kind: "andaza"; college: string; code: string | null; course: string; quota: string; round: string; category: string; cats: string[];
  low: number; high: number; rank_type: string; rank_label: string; tier: string; conf: string; sites: string[]; chip: string; tap: string;
  air_low?: number; air_high?: number; air_label?: string; single?: boolean };

// P131 REQ-13104: the one andaza rule (same as chances/band.ts): Safe < low, Possible low..high, Reach <= 1.3 x high, else none
const band = (rank: number | null, lo: number, hi: number) => (!rank ? null : rank < lo ? "Safe" : rank <= hi ? "Possible" : rank <= 1.3 * hi ? "Reach" : null);
const band1 = (rank: number | null, v: number) => (!rank ? null : rank <= 1.1 * v ? "Possible" : rank <= 1.3 * v ? "Reach" : null); // one printed value: never Safe
const CONF: Record<string, string> = { H: "High", M: "Medium", L: "Low" };

// The chip toggles its explanation; the text is rendered by the parent on its own full-width line (iteration 118: it ran off-screen)
function Chip({ c, id, open, toggle }: { c: Pick<Andaza, "chip">; id: string; open: boolean; toggle: () => void }) {
  return <Press testID={`neet-andaza-chip-${id}`} hitSlop={8} accessibilityState={{ expanded: open }} onPress={toggle} style={[styles.chip, { borderColor: colors.warning }]}>
    <T size={11.5} w="medium" color={colors.warning}>{c.chip}</T>
  </Press>;
}
const Tap = ({ id, text }: { id: string; text: string }) => <T testID={`neet-andaza-tap-${id}`} size={12} color={colors.onSurface}>{text}</T>;

/** Andaza rows: air = the student's NEET AIR, tn = a typed TN merit rank (never mixed). */
export function AndazaRows({ cells, air, tn, testID = "neet-andaza" }: { cells: Andaza[]; air: number | null; tn: number | null; testID?: string }) {
  const [more, setMore] = useState(false);
  const [openId, setOpenId] = useState<string | null>(null);
  if (!cells.length) return null;
  const sorted = [...cells].sort((a, b) => a.high - b.high); // iteration 124: by the value shown
  return <View testID={testID} style={styles.gap8}>
    {sorted.slice(0, more ? undefined : 30).map((c, i) => {
      const id = `${i}`;
      const own = c.rank_type === "TN_MERIT" ? tn : c.rank_type === "AIR" ? air : null;
      const b = c.single ? band1(own, c.high) : band(own, c.low, c.high); // one value: no invented low -> no "Safe"
      const b2 = c.air_low && c.air_high ? (c.air_low === c.air_high ? band1(air, c.air_high) : band(air, c.air_low, c.air_high)) : null;
      return <View key={`${c.college}-${c.category}-${c.round}-${i}`} testID={`neet-andaza-row-${i}`} style={[styles.row, { borderColor: colors.border }]}>
        <View style={styles.top}>
          <View style={styles.flex}>
            <T size={13.5} w="medium" numberOfLines={2}>{c.college}</T>
            <T size={11.5} color={colors.muted}>{c.course} · {c.quota} · {c.cats.join(" / ")} · {c.round} · tier {c.tier} · confidence {CONF[c.conf] ?? c.conf}</T>
          </View>
          <View style={styles.right}>
            <T size={11} color={colors.muted}>{c.rank_label}</T>
            <T testID={`neet-andaza-range-${i}`} size={14} w="bold">{c.single ? `≈ ${fmtRank(c.high)}` : c.low === c.high ? fmtRank(c.low) : `${fmtRank(c.low)} – ${fmtRank(c.high)}`}</T>
          </View>
        </View>
        {c.single ? <T testID={`neet-andaza-single-${i}`} size={12} color={colors.warning}>{`≈ ${fmtRank(c.high)} · andaza (ek hi value mili)`}</T> : null}
        {c.air_low && c.air_high ? <T testID={`neet-andaza-air-${i}`} size={12} color={colors.muted}>{`${c.air_label}: ${fmtRank(c.air_low)} – ${fmtRank(c.air_high)}`}</T> : null}
        {b ? <T testID={`neet-andaza-band-${i}`} size={12} w="medium" color={colors.onSurface}>{`andaza · ${b}`}</T> : null}
        {b2 ? <T testID={`neet-andaza-band-air-${i}`} size={12} w="medium" color={colors.onSurface}>{`andaza (converted AIR) · ${b2}`}</T> : null}
        <View style={styles.chipRow}><Chip c={c} id={id} open={openId === id} toggle={() => setOpenId((o) => (o === id ? null : id))} /><T size={11} color={colors.muted} style={styles.flex}>{c.sites.join(", ")}</T></View>
        {openId === id ? <Tap id={id} text={c.tap} /> : null}
      </View>;
    })}
    {!more && sorted.length > 30 ? <Press testID={`${testID}-more`} onPress={() => setMore(true)} style={styles.retry}><T size={13} color={colors.info}>Sab {sorted.length} dikhao</T></Press> : null}
  </View>;
}

type Marks = { label: string; source: { title: string; url: string }; coverage_note: string; andaza_note: string; top_note?: string;
  rows: { marks: number; low: number; high: number; kind: "official" | "andaza"; chip?: string; tap?: string }[] };
let marksP: Promise<Marks> | null = null;
const BASE = `${process.env.EXPO_PUBLIC_BACKEND_URL}/api/rank/neet/state`;

/** REQ-13011 / 13061: printed (marks, AIR) points first; the doc's ranges only for marks with no official point (andaza). */
export function MarksTable() {
  const [open, setOpen] = useState(false);
  const [m, setM] = useState<Marks | null>(null);
  const [all, setAll] = useState(false);
  const [openId, setOpenId] = useState<string | null>(null);
  useEffect(() => { if (open && !m) void (marksP ??= fetch(`${BASE}/marks`).then((r) => r.json())).then(setM).catch(() => { marksP = null; }); }, [open, m]);
  const rows = m ? m.rows.filter((r) => all || r.kind === "andaza" || r.marks % 10 === 0) : [];
  return <View testID="neet-marks-table" style={styles.gap8}>
    <Press testID="neet-marks-toggle" onPress={() => setOpen((o) => !o)} style={styles.retry}><T size={13} color={colors.info}>{open ? "Marks → AIR table band karo" : "Marks → AIR table (NEET 2025 paper only)"}</T></Press>
    {open && !m ? <ActivityIndicator testID="neet-marks-loading" color={colors.brand} /> : null}
    {open && m ? <>
      <T size={12} color={colors.muted}>{m.label} · {m.coverage_note}</T>
      {m.top_note ? <T testID="neet-marks-top-note" size={12} color={colors.warning}>{m.top_note}</T> : null}
      {rows.map((r) => <View key={`${r.kind}-${r.marks}`} testID={`neet-marks-${r.kind}-${r.marks}`} style={[styles.mwrap, r.kind === "andaza" ? styles.dashed : null, { borderColor: colors.border }]}>
        <View style={styles.mrow}>
          <T size={13} w="medium" style={styles.marks}>{r.marks}</T>
          <T size={13} style={styles.flex}>{r.low === r.high ? `AIR ${fmtRank(r.low)}` : `AIR ${fmtRank(r.low)} – ${fmtRank(r.high)}`}</T>
          {r.kind === "official" ? <T size={11} color={colors.muted}>Official Kerala list</T>
            : <Chip c={{ chip: r.chip ?? "" }} id={`m${r.marks}`} open={openId === `m${r.marks}`} toggle={() => setOpenId((o) => (o === `m${r.marks}` ? null : `m${r.marks}`))} />}
        </View>
        {openId === `m${r.marks}` && r.tap ? <Tap id={`m${r.marks}`} text={r.tap} /> : null}
      </View>)}
      {!all ? <Press testID="neet-marks-all" onPress={() => setAll(true)} style={styles.retry}><T size={13} color={colors.info}>Har printed marks dikhao</T></Press> : null}
      <T size={11} color={colors.muted}>{m.andaza_note} Source: {m.source.title}</T>
    </> : null}
  </View>;
}

const styles = StyleSheet.create({
  gap8: { gap: 8 },
  flex: { flex: 1 },
  right: { alignItems: "flex-end" },
  top: { flexDirection: "row", alignItems: "center", gap: 12 },
  row: { borderWidth: 1, borderStyle: "dashed", borderRadius: 12, padding: 10, gap: 6 },
  chipRow: { flexDirection: "row", alignItems: "center", gap: 8 },
  chip: { minHeight: 28, paddingHorizontal: 10, borderRadius: 14, borderWidth: 1, borderStyle: "dashed", alignItems: "center", justifyContent: "center", alignSelf: "flex-start" },
  retry: { minHeight: 44, justifyContent: "center" },
  mwrap: { borderTopWidth: StyleSheet.hairlineWidth, paddingVertical: 8, gap: 6 },
  mrow: { flexDirection: "row", alignItems: "center", gap: 12 },
  dashed: { borderWidth: 1, borderStyle: "dashed", borderRadius: 10, paddingHorizontal: 8 },
  marks: { width: 40 },
});
