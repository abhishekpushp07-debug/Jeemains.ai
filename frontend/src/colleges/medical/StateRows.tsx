// Phase 112 (REQ-11204): a medical college's NEET state quota rows (85 %), only from states whose official 2025 data is ON,
// under the college's official name in that state's file. No row = nothing shown (MCC rows stay as they are).
import React from "react";
import { StyleSheet, View } from "react-native";

import { fmtRank } from "@/src/jl/rank/neetApi";
import { useCollegeStates } from "@/src/jl/rank/StateQuota";
import { space, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

const MAIN = ["OPEN", "OBC", "SEBC", "SC", "ST", "EWS", "OPEN (W)"];

export function StateQuotaRows({ id }: { id: string }) {
  const { colors } = useTheme();
  const states = useCollegeStates(id);
  if (!states?.length) return null;
  return <View testID="college-state-quota" style={[styles.card, { backgroundColor: colors.glassTop, borderColor: colors.border }]}>
    {states.map((s) => <View key={s.state} style={styles.gap}>
      <T variant="headline">{s.label}</T>
      <T variant="caption" tone="tertiary">{s.official_name} · closing {s.rank_label} · {s.rounds.map((r) => r.label).join(", ")}</T>
      {(() => {
        // iteration 120/121: TN has GQ / 7.5 % / MQ and several rounds -> quota + round in the key and the label; MH keeps its main seat
        // types (121 printed), other states show every printed category; a repeated testID gets the quota + round suffix (the first keeps the old id)
        const multi = new Set(s.rows.map((x) => `${x[2]}|${x[4]}`)).size > 1;
        const rows = s.state === "MH" ? s.rows.filter((r) => MAIN.includes(r[3])).sort((a, b) => MAIN.indexOf(a[3]) - MAIN.indexOf(b[3])) : s.rows;
        const seen = new Set<string>();
        return rows.map((r) => {
        const base = r[3].replace(/\W+/g, "-");
        const sfx = seen.has(base) ? `-${r[2]}-${r[4]}`.replace(/\W+/g, "-") : "";
        seen.add(base);
        const rl = s.rounds.find((x) => x.key === r[4])?.label ?? r[4];
        return <View key={`${r[1]}-${r[2]}-${r[3]}-${r[4]}`} style={styles.row} testID={`college-state-row-${s.state}-${r[3].replace(/\W+/g, "-")}${sfx}`}>
          <T variant="callout" style={styles.flex}>{multi ? `${r[1]} · ${r[2]} · ${r[3]} · ${rl}` : `${r[1]} · ${r[3]}`}</T>
          <T variant="callout" style={styles.num} testID={`college-state-close-${s.state}-${r[3].replace(/\W+/g, "-")}${sfx}`}>{fmtRank(r[5])}</T>
        </View>;
        });
      })()}
    </View>)}
  </View>;
}

/** Compare: "MH · OPEN 1,234" (closing, Round 1) - or a dash. */
export function stateCompareValue(states: ReturnType<typeof useCollegeStates>): string {
  const s = states?.[0];
  const r = s?.rows.find((x) => x[1] === "MBBS" && x[3] === "OPEN");
  return s && r ? `${s.state} · OPEN ${fmtRank(r[5])} (${s.rank_label}, ${r[4]})` : "—";
}

const styles = StyleSheet.create({
  card: { borderWidth: 1, borderRadius: 20, padding: space.lg, gap: space.md },
  gap: { gap: space.sm },
  row: { flexDirection: "row", alignItems: "center", minHeight: 32 },
  flex: { flex: 1 },
  num: { flexShrink: 0, fontVariant: ["tabular-nums"] },
});
