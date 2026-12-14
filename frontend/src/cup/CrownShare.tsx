// The crown share card (REQ-505–506; the old app's CrownShare.tsx + shareCard.ts): a 4:5 card for WhatsApp from the crown
// celebration or the Trophy Cabinet. Branded Wit Cards only; if sharing cannot open, the message alone can still go.
import * as Sharing from "expo-sharing";
import { useEffect, useRef, useState } from "react";
import { Linking, Modal, Platform, StyleSheet, View } from "react-native";
import { captureRef } from "react-native-view-shot";

import { Crown } from "@/src/cup/api";
import { useWho } from "@/src/duel/api";
import { ordinal } from "@/src/duel/MatchParts";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { GlossyCTA } from "@/src/kit/feedback";
import { rf } from "@/src/rapid/api";
import { Avatar } from "@/src/store/Look";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export type CrownStory = { first: boolean; no: number; crown: Crown; night: boolean; size: number; label: string; cabinet?: boolean };
type Me = { name: string; avatar: string; frame: string | null };

export function crownCaption(s: CrownStory, code: string | null): string {
  const head = s.cabinet && s.crown
    ? `👑 I'm a ${s.crown.won}× Knockout Cup champion on Wit Cards Rapid Fire!\nLatest title: ${s.label}. Think you’re faster? Beat me!`
    : `👑 I just won my ${s.no === 1 ? "first" : ordinal(s.no)} ${s.night ? "Cup Night" : "Knockout Cup"} on Wit Cards Rapid Fire!\n${s.size} players · ${s.label}. Think you’re faster? Beat me!`;
  return code ? `${head}\nMy Friend Code: ${code}` : head;
}

export function CrownShare({ open, s, onClose }: { open: boolean; s: CrownStory | null; onClose: () => void }) {
  const { colors } = useTheme();
  const who = useWho();
  const card = useRef<React.ComponentRef<typeof View>>(null);
  const [me, setMe] = useState<Me | null>(null);
  const [code, setCode] = useState<string | null>(null);
  const [msg, setMsg] = useState("");
  useEffect(() => {
    if (!open) return;
    setMsg("");
    void rf<Me>("/players/me", who).then(setMe).catch(() => {});
    if (who.token) void rf<{ code: string }>("/friends/code", who).then((c) => setCode(c.code)).catch(() => {});
  }, [open]); // eslint-disable-line react-hooks/exhaustive-deps
  if (!s) return null;
  const gold = !!s.crown && s.crown.real > 0;
  const tone = gold ? colors.gold : colors.silver;
  const kicker = `${s.cabinet && s.crown ? `${s.crown.won} CUP${s.crown.won === 1 ? "" : "S"} WON` : s.first ? "FIRST CROWN" : `CROWN #${s.no}`} · ${gold ? "GOLD" : "SILVER"}`;
  const text = crownCaption(s, code);
  const messageOnly = () => void Linking.openURL(`https://api.whatsapp.com/send?text=${encodeURIComponent(text)}`).catch(() => setMsg("Sharing could not open. Try again, or send the message only."));
  const send = async () => {
    setMsg("");
    try {
      if (Platform.OS === "web" || !(await Sharing.isAvailableAsync())) { messageOnly(); return; }
      const uri = await captureRef(card, { format: "png", quality: 1, fileName: "Wit-Cards-Crown" });
      await Sharing.shareAsync(uri, { mimeType: "image/png", dialogTitle: text, UTI: "public.png" });
    } catch { setMsg("Sharing could not open. Try again, or send the message only."); }
  };
  return (
    <Modal visible={open} transparent animationType="fade" onRequestClose={onClose}>
      <View style={[styles.scrim, { backgroundColor: colors.dropShadow }]}>
        <GlassCard testID="crown-share" style={[styles.sheet, { backgroundColor: colors.surface }]}>
          <View ref={card} collapsable={false} testID="crown-share-card" style={[styles.card, { backgroundColor: colors.bgTop, borderColor: tone }]}>
            <T variant="eyebrow" style={{ color: tone }} numberOfLines={1}>WIT CARDS · RAPID FIRE</T>
            <View style={[styles.halo, { borderColor: tone }]}><Icon name="crown" size={34} color={tone} strokeWidth={1.2} filled /></View>
            <T testID="crown-share-title" variant="headline" style={{ color: tone, letterSpacing: 1 }}>CUP CHAMPION</T>
            <T testID="crown-share-kicker" variant="label" style={{ color: tone, letterSpacing: 1.5 }} numberOfLines={1}>{kicker}</T>
            <T testID="crown-share-line" variant="caption" tone="secondary" numberOfLines={2} style={styles.center}>
              {s.cabinet ? `Latest title · ${s.label}` : `${s.night ? "Cup Night" : "Knockout Cup"} · ${s.size} players · ${s.label}`}
            </T>
            {me ? <View style={styles.me}><Avatar avatar={me.avatar} frame={me.frame} size={36} /><T testID="crown-share-name" variant="label" numberOfLines={1} style={styles.shrink}>{me.name}</T></View> : null}
            <T variant="caption" tone="secondary" style={styles.center}>Think you’re faster? Beat me!</T>
            {code ? <T testID="crown-share-code" variant="caption" style={{ color: colors.sapphire, letterSpacing: 1.5 }}>{`Friend Code: ${code}`}</T> : null}
          </View>
          <GlossyCTA testID="crown-share-send" label="SEND ON WHATSAPP" icon="share" onPress={() => void send()} />
          <T variant="caption" tone="tertiary" style={styles.center}>Your crown card + message</T>
          <PressScale testID="crown-share-message" accessibilityRole="button" onPress={messageOnly} style={styles.plain}><T variant="label" style={{ color: colors.sapphire }}>Message only</T></PressScale>
          {msg ? <T testID="crown-share-error" variant="callout" style={[styles.center, { color: colors.ruby }]}>{msg}</T> : null}
          <PressScale testID="crown-share-close" accessibilityRole="button" onPress={onClose} style={styles.plain}><T variant="label" tone="secondary">Close</T></PressScale>
        </GlassCard>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  scrim: { flex: 1, justifyContent: "center", padding: 16 },
  sheet: { padding: 16, gap: 8, maxWidth: 420, width: "100%", alignSelf: "center" },
  card: { aspectRatio: 4 / 5, borderRadius: 24, borderWidth: 1, alignItems: "center", justifyContent: "center", gap: 5, padding: 14, overflow: "hidden" },
  me: { flexDirection: "row", alignItems: "center", gap: 8, maxWidth: "90%" },
  shrink: { flexShrink: 1 },
  halo: { width: 62, height: 62, borderRadius: 31, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  center: { textAlign: "center" },
  plain: { minHeight: 44, alignItems: "center", justifyContent: "center" },
});
