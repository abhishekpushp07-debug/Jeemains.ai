// Home: a small card shown until the student answers it once ("On karo" or "Abhi nahi"). Its line is the reason the
// phone then asks for permission; the phone asks only when "On karo" is tapped. Phones only (not the browser).
import React, { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import { useAuth } from "@/src/auth";
import { Press, T } from "@/src/components/ui";
import { IconCircle, Pill } from "@/src/components/design";
import { Glyph } from "@/src/components/Glyph";
import { colors, space } from "@/src/theme";
import { ApiError, PUSH_SUPPORTED, cardDismissed, dismissCard, refreshPushState, turnOnPush, usePushState } from "./push";

export function PushCard() {
  const { user, expired } = useAuth();
  const uid = user?.id;
  const state = usePushState();
  const [hidden, setHidden] = useState(true);
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState("");

  useEffect(() => {
    if (!PUSH_SUPPORTED || !uid) return;
    let live = true;
    void cardDismissed(uid).then(d => { if (live) setHidden(!!d); });
    void refreshPushState(uid);
    return () => { live = false; };
  }, [uid]);

  if (!PUSH_SUPPORTED || !uid || expired || hidden || state !== "off") return null;
  const close = () => { setHidden(true); void dismissCard(uid); };
  const on = async () => {
    setBusy(true); setNote("");
    try {
      const s = await turnOnPush(uid);
      if (s === "unavailable") setNote("Is phone par abhi chalu nahi ho sake. Baad mein Account → Notifications se try karo.");
      else close();
    } catch (e) {
      setNote(e instanceof ApiError && e.status === 0 ? "Internet nahi mila. Line aane par dobara dabao." : "Abhi nahi ho saka. Thodi der baad dobara dabao.");
    } finally { setBusy(false); }
  };

  return <View testID="home-push-card" style={styles.card}>
    <View style={styles.top}>
      <IconCircle icon="bell-ring-outline" color={colors.brandPrimary} size={44} />
      <View style={{ flex: 1, gap: 2 }}>
        <T testID="home-push-title" w="heavy" size={16}>Notifications on karo</T>
        <T testID="home-push-line" size={13} color={colors.muted}>AITS ka naya din, aapka result aur Cup Night: sabse pehle aapke phone par. Sirf JEELIVE ki zaroori khabar.</T>
      </View>
      <Press testID="home-push-close" onPress={close} accessibilityLabel="Abhi nahi" style={styles.close}>
        <Glyph name="close" size={18} color={colors.muted} />
      </Press>
    </View>
    {note ? <T testID="home-push-note" size={12.5} color={colors.warning}>{note}</T> : null}
    <View style={styles.actions}>
      <Pill testID="home-push-on" icon="bell-outline" label="On karo" kind="dark" busy={busy} onPress={on} style={{ flex: 1 }} />
      <Pill testID="home-push-later" label="Abhi nahi" kind="outline" onPress={close} style={{ flex: 1 }} />
    </View>
  </View>;
}

const styles = StyleSheet.create({
  card: { borderRadius: 24, padding: space.lg, gap: space.md, backgroundColor: colors.custom_cardRaised, borderWidth: 1, borderColor: colors.custom_cardLine },
  top: { flexDirection: "row", alignItems: "flex-start", gap: space.md },
  close: { width: 44, height: 44, marginTop: -8, marginRight: -8, alignItems: "center", justifyContent: "center", borderRadius: 22 },
  actions: { flexDirection: "row", gap: space.sm },
});
