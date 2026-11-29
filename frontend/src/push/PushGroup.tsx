// Account → Notifications: one row that turns them on or off for this account on this phone. When the phone's own
// Settings have them off (or the student refused twice), the row opens the phone's Settings instead. Phones only.
import React, { useEffect, useState } from "react";
import { Linking, Pressable, StyleSheet, Switch, View } from "react-native";
import { useAuth } from "@/src/auth";
import { T } from "@/src/components/ui";
import { GroupList, IconCircle, Pill } from "@/src/components/design";
import { colors, space } from "@/src/theme";
import { ApiError, PUSH_SUPPORTED, PushState, refreshPushState, turnOffPush, turnOnPush, usePushState } from "./push";

const SUB: Record<PushState, string> = {
  on: "On · AITS, results aur Cup Night ki khabar is phone par aati hai",
  off: "Off · On karne par phone ek baar ijazat maangega",
  denied: "Ijazat nahi mili · dabao to phone ek baar aur poochega",
  blocked: "Phone ki Settings mein band hain · wahan JEELIVE.AI ke Notifications on karo",
  unavailable: "Is phone par abhi chalu nahi ho sake · thodi der baad dabao",
  unknown: "Dekh rahe hain…",
};

export function PushGroup() {
  const { user, expired } = useAuth();
  const uid = user?.id;
  const state = usePushState();
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState("");
  useEffect(() => { if (PUSH_SUPPORTED && uid) void refreshPushState(uid); }, [uid]);
  if (!PUSH_SUPPORTED || !uid || expired) return null;

  const press = async () => {
    if (state === "blocked") { void Linking.openSettings(); return; }
    setBusy(true); setNote("");
    try { if (state === "on") await turnOffPush(uid); else await turnOnPush(uid); }
    catch (e) { setNote(e instanceof ApiError && e.status === 0 ? "Internet nahi mila. Line aane par dobara dabao." : "Abhi nahi ho saka. Thodi der baad dobara dabao."); }
    finally { setBusy(false); }
  };

  return <GroupList title="Notifications" testID="account-group-notifications">
    <Pressable testID="account-notifications" onPress={press} disabled={busy || state === "unknown"} accessibilityRole={state === "blocked" ? "button" : "switch"}
      accessibilityLabel="Notifications" accessibilityState={{ checked: state === "on", busy }} style={styles.row}>
      <IconCircle icon={state === "on" ? "bell-ring-outline" : "bell-off-outline"} color={colors.onSurface} size={40} />
      <View style={{ flex: 1, gap: 1 }}>
        <T testID="account-notifications-label" w="semibold" size={15.5}>Notifications</T>
        <T testID="account-notifications-sub" size={12.5} color={colors.muted}>{SUB[state]}</T>
        {note ? <T testID="account-notifications-note" size={12.5} color={colors.warning}>{note}</T> : null}
      </View>
      {/* The whole row is the button (44 px and more); the switch only shows the state. */}
      {state === "blocked"
        ? <Pill testID="account-notifications-settings" label="Settings kholo" kind="outline" size="sm" onPress={() => { void Linking.openSettings(); }} />
        : <View pointerEvents="none"><Switch testID="account-notifications-switch" value={state === "on"} disabled={busy || state === "unknown"} trackColor={{ false: colors.custom_dim, true: colors.success }} /></View>}
    </Pressable>
  </GroupList>;
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", gap: space.md, minHeight: 68, paddingHorizontal: space.lg, paddingVertical: space.sm },
});
