// Phase 43c (REQ-1087): moved from app/colleges/compare.tsx so the route can load it lazily.
// Phase 39b (REQ-954): Compare from the stories (v2, or v1 read as stories): up to 3 colleges of one stream side by side.
import { stateCompareValue } from "./medical/StateRows";
import { useCollegeStates } from "@/src/jl/rank/StateQuota";
import { router, useLocalSearchParams } from "expo-router";
import React from "react";
import { ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { College, NA, Stream, useCollege, useStoryCompare } from "@/src/colleges/api";
import { CompareCollege, toggleCollege, useCompareColleges } from "@/src/jl/rank/colleges";
import { quickFacts, storyData } from "@/src/colleges/CollegePage";
import { place } from "@/src/colleges/CollegesHome";
import { EmptyState } from "@/src/kit/WaterKit";
import { PressScale, RoundButton, tapFeedback } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { Screen } from "@/src/layout/Screen";
import { radius, space, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

const inr = (v: unknown) => (typeof v === "number" ? `₹${v.toLocaleString("en-IN")}` : NA);
const data = (c: College, k: string) => storyData(c, k) ?? {}; // Phase 56: v2 sections read through their quick facts
/** The compared rows: the cover's quick facts plus fees, from the stories. */
function rowsOf(c: College): Record<string, string> {
  const f = data(c, "fees");
  const out: Record<string, string> = { Type: c.type, Place: place(c) };
  quickFacts(c).forEach(([k, v]) => { out[k.startsWith("NIRF") ? "NIRF" : k] = v; });
  out["Fees / yr"] = f.by_quota ? inr(f.by_quota.govt) : inr(f.tuition_per_year_inr);
  return out;
}
/** As the cover's Compare added it, removing a college here takes it out of Rank's College Compare too. */
function dropRank(c: College, rankList: CompareCollege[]) {
  const ex = (["jee", "comedk", "bitsat"] as const).find((e) => c.rank_ids?.[e]);
  if (ex && rankList.some((x) => x.id === `${ex}-${c.rank_ids[ex]}`)) toggleCollege({ id: `${ex}-${c.rank_ids[ex]}`, exam: ex, key: c.rank_ids[ex], title: c.short, sub: "" });
}
const LABELS = (med: boolean) => ["Type", "Place", "NIRF", "Established", med ? "MBBS seats" : "Seats", med ? "Hospital beds" : "Median", "Fees / yr", ...(med ? ["State quota"] : [])];

function Column({ id, onRows }: { id: string; onRows: (id: string, r: Record<string, string> | null, c: College | null) => void }) {
  const { c } = useCollege(id);
  const states = useCollegeStates(c?.stream === "medical" ? id : undefined); // Phase 112 (REQ-11204): State quota row
  React.useEffect(() => { onRows(id, c ? { ...rowsOf(c), ...(c.stream === "medical" ? { "State quota": stateCompareValue(states) } : {}) } : null, c); }, [c, id, onRows, states]);
  return null;
}

export function CompareScreen() {
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  const stream = (useLocalSearchParams<{ stream?: string }>().stream === "medical" ? "medical" : "engineering") as Stream;
  const { list, toggle } = useStoryCompare(stream);
  const rank = useCompareColleges();
  const [got, setGot] = React.useState<Record<string, { r: Record<string, string> | null; c: College | null }>>({});
  const onRows = React.useCallback((id: string, r: Record<string, string> | null, c: College | null) => setGot((g) => (g[id]?.c === c && JSON.stringify(g[id]?.r) === JSON.stringify(r) ? g : { ...g, [id]: { r, c } })), []);
  const cols = list.map((id) => ({ id, ...got[id] }));
  return <Screen testID="colleges-compare" opaque>
    {list.map((id) => <Column key={id} id={id} onRows={onRows} />)}
    <View style={[styles.head, { paddingTop: insets.top + space.sm }]}>
      <RoundButton icon="chevronLeft" testID="colleges-compare-back" accessibilityLabel="Back" onPress={() => (router.canGoBack() ? router.back() : router.replace("/colleges"))} />
      <T variant="title" testID="colleges-compare-title">Compare</T>
    </View>
    {!list.length ? <View style={styles.empty}><EmptyState kind="search" testID="colleges-compare-empty"><T tone="secondary" style={{ textAlign: "center" }}>Do ya teen colleges ke cover par Compare dabao.</T></EmptyState></View> : (
      <ScrollView contentContainerStyle={{ padding: space.lg, paddingBottom: insets.bottom + space.xl, gap: space.sm }}>
        <View style={styles.row}>
          <View style={styles.label} />
          {cols.map((x) => <View key={x.id} style={styles.cell}>
            <T variant="label" numberOfLines={2} testID={`colleges-compare-name-${x.id}`}>{x.c?.short ?? "…"}</T>
            <PressScale testID={`colleges-compare-remove-${x.id}`} onPress={() => { tapFeedback(); toggle(x.id); if (x.c) dropRank(x.c, rank); }} accessibilityRole="button" accessibilityLabel="Compare se hatao" hitSlop={8} style={styles.remove}>
              <Icon name="close" size={14} color={colors.textSecondary} />
            </PressScale>
          </View>)}
        </View>
        {LABELS(stream === "medical").map((k) => <View key={k} style={[styles.row, styles.line, { borderColor: colors.hairline, backgroundColor: colors.glassTop }]}>
          <T variant="caption" tone="tertiary" style={styles.label}>{k}</T>
          {cols.map((x) => <T key={x.id} variant="callout" testID={`colleges-compare-${k.replace(/\W+/g, "-").toLowerCase()}-${x.id}`} style={styles.cell}>{x.r?.[k] ?? "—"}</T>)}
        </View>)}
      </ScrollView>
    )}
  </Screen>;
}

const styles = StyleSheet.create({
  head: { flexDirection: "row", alignItems: "center", gap: space.md, paddingHorizontal: space.lg },
  empty: { padding: space.lg },
  row: { flexDirection: "row", alignItems: "center", gap: space.sm },
  line: { borderWidth: 1, borderRadius: radius.md, paddingHorizontal: space.md, paddingVertical: 10, minHeight: 48 },
  label: { width: 78, flexShrink: 0 },
  cell: { flex: 1, flexShrink: 1, gap: 4 },
  remove: { minWidth: 44, minHeight: 32, justifyContent: "center" },
});
