// The 4:5 champion card for WhatsApp (REQ-440; the old app's DailyShare.tsx), branded Wit Cards only.
import * as Sharing from "expo-sharing";
import { useRef, useState } from "react";
import { Linking, Modal, Platform, StyleSheet, View } from "react-native";
import { captureRef } from "react-native-view-shot";

import { DailyResult, grouped, secs, shareText, trio } from "@/src/daily/api";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { GlossyCTA } from "@/src/kit/feedback";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function DailyShare({ open, r, name, code, onClose }: { open: boolean; r: DailyResult; name: string; code: string | null; onClose: () => void }) {
  const { colors } = useTheme();
  const card = useRef<React.ComponentRef<typeof View>>(null);
  const [msg, setMsg] = useState("");
  const text = shareText(r, code);
  const messageOnly = () => void Linking.openURL(`https://api.whatsapp.com/send?text=${encodeURIComponent(text)}`);
  const send = async () => {
    setMsg("");
    try {
      if (Platform.OS === "web" || !(await Sharing.isAvailableAsync())) { messageOnly(); return; }
      const uri = await captureRef(card, { format: "png", quality: 1, fileName: "Wit-Cards-All-India" });
      await Sharing.shareAsync(uri, { mimeType: "image/png", dialogTitle: text, UTI: "public.png" });
    } catch { setMsg("Sharing could not open. Try again, or send the message only."); }
  };
  return (
    <Modal visible={open} transparent animationType="fade" onRequestClose={onClose}>
      <View style={[styles.scrim, { backgroundColor: colors.dropShadow }]}>
        <GlassCard testID="daily-share" style={[styles.sheet, { backgroundColor: colors.surface }]}>
          <View ref={card} collapsable={false} testID="daily-share-card" style={[styles.card, { backgroundColor: colors.bgTop, borderColor: colors.gold }]}>
            <T variant="eyebrow" style={{ color: colors.gold }} numberOfLines={1}>WIT CARDS · ALL INDIA RAPID FIRE</T>
            <Icon name="trophy" size={44} color={colors.gold} strokeWidth={1.2} />
            <T testID="daily-share-rank" variant="display" style={{ color: colors.gold }}>{r.rank ? `#${grouped(r.rank)} IN INDIA` : "ROUND DONE"}</T>
            <T variant="caption" tone="secondary">{`${grouped(r.players)} player${r.players === 1 ? "" : "s"} · ${r.day}`}</T>
            <View style={styles.stats}>
              <View style={styles.stat}><T variant="title">{`${r.correct}/${r.total}`}</T><T variant="caption" tone="tertiary">cards right</T></View>
              <View style={styles.stat}><T variant="title">{secs(r.ms)}</T><T variant="caption" tone="tertiary">total time</T></View>
            </View>
            <View style={[styles.avatar, { backgroundColor: colors.sapphireFill, borderColor: colors.sapphire }]}><T variant="headline" style={{ color: colors.sapphire }}>{(name[0] || "W").toUpperCase()}</T></View>
            <T testID="daily-share-name" variant="headline" numberOfLines={1}>{name}</T>
            <T variant="callout" tone="secondary" style={styles.center}>{`Same ${r.total} ${trio(r.exam)} cards for every ${r.exam} student. Beat me!`}</T>
            {code ? <T testID="daily-share-code" variant="label" style={{ color: colors.sapphire, letterSpacing: 2 }}>{`Friend Code: ${code}`}</T> : null}
          </View>
          <GlossyCTA testID="daily-share-send" label="SEND ON WHATSAPP" icon="share" onPress={() => void send()} />
          <T variant="caption" tone="tertiary" style={styles.center}>Your rank card + message</T>
          <PressScale testID="daily-share-message" accessibilityRole="button" onPress={messageOnly} style={styles.plain}><T variant="label" style={{ color: colors.sapphire }}>Message only</T></PressScale>
          {msg ? <T testID="daily-share-error" variant="callout" style={{ color: colors.ruby }}>{msg}</T> : null}
          <PressScale testID="daily-share-close" accessibilityRole="button" onPress={onClose} style={styles.plain}><T variant="label" tone="secondary">Close</T></PressScale>
        </GlassCard>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  scrim: { flex: 1, justifyContent: "center", padding: 16 },
  sheet: { padding: 16, gap: 8, maxWidth: 420, width: "100%", alignSelf: "center" },
  card: { aspectRatio: 4 / 5, borderRadius: 24, borderWidth: 1, alignItems: "center", justifyContent: "center", gap: 6, padding: 18, overflow: "hidden" },
  stats: { flexDirection: "row", gap: 24, marginVertical: 4 },
  stat: { alignItems: "center" },
  avatar: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  center: { textAlign: "center" },
  plain: { minHeight: 44, alignItems: "center", justifyContent: "center" },
});
