// Phase 98b (REQ-9806/9808, Q-9806): "Revise · N sets due" in Match setup. GET /learning/due for the chosen chapters
// starts as soon as they're known (in parallel with the rest of setup); a skeleton holds its place until it answers.
// due_count 0 -> the disabled "Nothing to revise — nice!". Unreadable (off / offline) -> nothing is shown.
import { useEffect, useState } from "react";
import { Pressable, StyleSheet, View } from "react-native";

import { useAccount } from "@/src/account/AccountProvider";
import { REVISE_COPY } from "@/src/match/api/learning";
import { loadDue } from "@/src/match/state/learning";
import { useWorld } from "@/src/match/ui/World";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function ReviseEntry({ chosen, onStart }: { chosen: string[]; onStart: () => void }) {
  const { token, guestId } = useAccount(), w = useWorld(), { colors } = useTheme();
  const key = chosen.slice(0, 5).join(",");
  const [st, setSt] = useState<{ key: string; n: number | null } | null>(null); // n null: unreadable
  useEffect(() => {
    if (!key || (!token && !guestId)) return;
    let live = true; setSt(null);
    void loadDue({ token, guestId }, key.split(",")).then((d) => { if (live) setSt({ key, n: d ? d.due_count : null }); });
    return () => { live = false; };
  }, [key, token, guestId]);
  if (!key) return null;
  if (!st || st.key !== key) return <View testID="match-revise-loading" accessibilityLabel="Checking sets to revise" style={[styles.ph, { backgroundColor: colors.hairline }]} />;
  if (st.n === null) return null;
  const none = st.n === 0;
  return (
    <Pressable testID={none ? "match-revise-none" : "match-revise"} accessibilityRole="button" accessibilityState={{ disabled: none }} disabled={none} onPress={onStart}
      style={({ pressed }) => [styles.btn, { borderColor: none ? colors.hairline : w.deep, backgroundColor: none ? "transparent" : "rgba(255,255,255,0.75)", opacity: pressed ? 0.7 : 1 }]}>
      <T testID="match-revise-label" variant="label" style={{ color: none ? colors.textTertiary : w.deep, fontFamily: fonts.bold }}>{none ? REVISE_COPY.none : REVISE_COPY.due(st.n)}</T>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  ph: { height: 40, borderRadius: 999, opacity: 0.6 },
  btn: { minHeight: 40, borderRadius: 999, borderWidth: 1.5, alignItems: "center", justifyContent: "center", paddingHorizontal: 14 },
});
