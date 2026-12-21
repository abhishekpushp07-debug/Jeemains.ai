// Phase 94a (REQ-9403): the exam's subjects as glass chips, several at once. Each chip is a small Home tile: its liquid
// orb (living while chosen, still and dimmed otherwise), the name and a check. No live blur (cards never blur).
import { memo } from "react";
import { StyleSheet, View } from "react-native";

import { GlassCard, PressScale } from "@/src/glass/Glass";
import { LiquidOrb } from "@/src/glass/liquid";
import { Icon } from "@/src/icons/Icon";
import { useTheme } from "@/src/theme";
import { subjectHueKey, useHues } from "@/src/tint/tint";
import { T } from "@/src/type/Text";
import { type MatchSubjectId, SUBJECT } from "./subjects";

export function SubjectChips({ ids, on, onToggle, width }: { ids: MatchSubjectId[]; on: MatchSubjectId[]; onToggle: (id: MatchSubjectId) => void; width: number }) {
  const cols = width / ids.length >= 84 ? ids.length : 2; // 4 NEET chips in one row from ~360 wide, else 2 x 2
  const w = (width - (cols - 1) * 10) / cols;
  return (
    <View testID="match-subjects" accessibilityRole="list" style={styles.wrap}>
      {ids.map((id) => <Chip key={id} id={id} on={on.includes(id)} onToggle={onToggle} w={w} />)}
    </View>
  );
}

const Chip = memo(function Chip({ id, on, onToggle, w }: { id: MatchSubjectId; on: boolean; onToggle: (id: MatchSubjectId) => void; w: number }) {
  const { colors } = useTheme();
  const s = SUBJECT[id];
  const hue = useHues()[subjectHueKey(s.group ?? s.syllabus)];
  return (
    <PressScale testID={`match-subject-${id}`} accessibilityRole="checkbox" accessibilityState={{ checked: on }} aria-checked={on} accessibilityLabel={s.name}
      onPress={() => onToggle(id)} style={{ width: w, borderRadius: 20 }}>
      <GlassCard radius={20} tint={on ? hue : undefined} style={styles.chip}>
        <View style={{ opacity: on ? 1 : 0.55 }}>
          <LiquidOrb size={34} tone={s.tone} color={s.color} level={0.56} paused={!on} bubbles={2} autoPause>
            <Icon name={s.icon} size={16} color="#FFFFFF" strokeWidth={1.9} />
          </LiquidOrb>
        </View>
        <T variant="label" numberOfLines={1} style={[styles.name, { color: on ? colors.text : colors.textSecondary }]}>{s.name}</T>
        <View testID={`match-subject-${id}-check`} style={[styles.tick, on ? { backgroundColor: hue.stroke, borderColor: hue.stroke } : { borderColor: colors.hairline }]}>
          {on ? <Icon name="check" size={11} color="#FFFFFF" strokeWidth={2.6} /> : null}
        </View>
      </GlassCard>
    </PressScale>
  );
});

const styles = StyleSheet.create({
  wrap: { flexDirection: "row", flexWrap: "wrap", gap: 10 },
  chip: { minHeight: 92, paddingTop: 14, paddingBottom: 12, paddingHorizontal: 6, alignItems: "center", gap: 8 },
  name: { fontSize: 13.5, lineHeight: 18 },
  tick: { position: "absolute", top: 8, right: 8, width: 18, height: 18, borderRadius: 9, borderWidth: 1.2, alignItems: "center", justifyContent: "center" },
});
