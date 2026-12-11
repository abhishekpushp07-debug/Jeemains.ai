// The 4:5 Rank World share card (REQ-550; the reference share.ts + shareCard.ts), branded Wit Cards and always an estimate.
import * as Sharing from "expo-sharing";
import { useRef, useState } from "react";
import { Linking, Modal, Platform, StyleSheet, View } from "react-native";
import { captureRef } from "react-native-view-shot";

import { GlassCard, PressScale } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import { Estimate, fmtPct, fmtRange, LEVEL } from "@/src/rank/api";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

const ESTIMATE = "2026 ke data par estimate, guarantee nahi.";
const INVITE = "Apna rank aur college free mein dekho 👉 Wit Cards app";

export function rankCaption(d: Estimate): string {
  const r = d.result;
  return ["🎯 Mera Wit Cards Rank World · JEE Main 2026", r.summary, `Rank (CRL): ${fmtRange(r.crl)}`, `Percentile: ${fmtPct(r.percentile)}`,
    ...(r.cat_rank ? [`${r.cat_rank.label}: ${fmtRange(r.cat_rank.range)}`] : []), ...(r.pwd_rank ? [`${r.pwd_rank.label}: ${fmtRange(r.pwd_rank.range)}`] : []),
    ...(d.levels.length ? ["", "Paper type ke hisaab se:", ...d.levels.map((l) => `${LEVEL[l.level].label}: ${fmtPct(l.percentile)} percentile · rank ${fmtRange(l.crl)}`)] : []),
    "", ESTIMATE, "", INVITE].join("\n");
}

export function RankShare({ open, onClose, est }: { open: boolean; onClose: () => void; est: Estimate | null }) {
  const { colors } = useTheme();
  const card = useRef<React.ComponentRef<typeof View>>(null);
  const [msg, setMsg] = useState("");
  if (!est) return null;
  const r = est.result;
  const text = rankCaption(est);
  const messageOnly = () => void Linking.openURL(`https://api.whatsapp.com/send?text=${encodeURIComponent(text)}`).catch(() => setMsg("Sharing could not open. Try again, or send the message only."));
  const send = async () => {
    setMsg("");
    try {
      if (Platform.OS === "web" || !(await Sharing.isAvailableAsync())) { messageOnly(); return; }
      const uri = await captureRef(card, { format: "png", quality: 1, fileName: "Wit-Cards-Rank-World" });
      await Sharing.shareAsync(uri, { mimeType: "image/png", dialogTitle: text, UTI: "public.png" });
    } catch { setMsg("Sharing could not open. Try again, or send the message only."); }
  };
  return (
    <Modal visible={open} transparent animationType="fade" onRequestClose={onClose}>
      <View style={[styles.scrim, { backgroundColor: colors.dropShadow }]}>
        <GlassCard testID="rank-share" style={[styles.sheet, { backgroundColor: colors.surface }]}>
          <View ref={card} collapsable={false} testID="rank-share-card" style={[styles.card, { backgroundColor: colors.bgTop, borderColor: colors.gold }]}>
            <T variant="eyebrow" style={{ color: colors.gold }}>WIT CARDS · RANK WORLD</T>
            <T variant="caption" tone="secondary" style={styles.sp}>JEE MAIN 2026 · EXPECTED PERCENTILE</T>
            <T testID="rank-share-pct" variant="title" style={styles.num}>{fmtPct(r.percentile)}</T>
            <T variant="caption" tone="secondary" style={styles.sp}>RANK (CRL)</T>
            <T testID="rank-share-crl" variant="title" style={[styles.num, { color: colors.gold }]}>{fmtRange(r.crl)}</T>
            {r.cat_rank ? <T variant="caption">{`${r.cat_rank.label}: ${fmtRange(r.cat_rank.range)}`}</T> : null}
            {r.pwd_rank ? <T variant="caption">{`${r.pwd_rank.label}: ${fmtRange(r.pwd_rank.range)}`}</T> : null}
            <T variant="label" numberOfLines={2} style={[styles.center, styles.sp]}>{r.summary}</T>
            <T testID="rank-share-estimate" variant="caption" tone="tertiary" style={styles.center}>{ESTIMATE}</T>
          </View>
          <GlossyCTA testID="rank-share-send" label="SEND ON WHATSAPP" icon="share" onPress={() => void send()} />
          <PressScale testID="rank-share-message" accessibilityRole="button" onPress={messageOnly} style={styles.plain}><T variant="label" style={{ color: colors.sapphire }}>Message only</T></PressScale>
          {msg ? <T testID="rank-share-error" variant="callout" style={[styles.center, { color: colors.ruby }]}>{msg}</T> : null}
          <PressScale testID="rank-share-close" accessibilityRole="button" onPress={onClose} style={styles.plain}><T variant="label" tone="secondary">Close</T></PressScale>
        </GlassCard>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  scrim: { flex: 1, justifyContent: "center", padding: 16 },
  sheet: { padding: 16, gap: 8, maxWidth: 420, width: "100%", alignSelf: "center" },
  card: { aspectRatio: 4 / 5, borderRadius: 24, borderWidth: 1, alignItems: "center", justifyContent: "center", gap: 4, padding: 16, overflow: "hidden" },
  sp: { marginTop: 6, letterSpacing: 1 },
  num: { fontVariant: ["tabular-nums"] },
  center: { textAlign: "center" },
  plain: { minHeight: 44, alignItems: "center", justifyContent: "center" },
});
