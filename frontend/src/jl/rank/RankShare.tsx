// The 4:5 Rank World share card (Phase 22 REQ-550: wording, WhatsApp caption and "always an estimate" unchanged), drawn in
// the reference app's Rank look (Phase 27): the black metal card in a dark sheet, branded Wit Cards.
import * as Sharing from "expo-sharing";
import { LinearGradient } from "expo-linear-gradient";
import React, { useRef, useState } from "react";
import { Linking, Platform, StyleSheet, View } from "react-native";
import { captureRef } from "react-native-view-shot";
import { Press, T } from "@/src/jl/components/ui";
import { DSheet, Pill } from "@/src/jl/components/design";
import { rankColors as colors, space } from "@/src/jl/theme";
import { Estimate, fmtPct, fmtRange, LEVEL } from "@/src/rank/api";
import { DiamondLine, DiamondMark } from "./Diamond";
import { SERIF } from "./tones";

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
  return <DSheet visible={open} onClose={onClose} title="Rank Card share karo" testID="rank-share">
    <View ref={card} collapsable={false} testID="rank-share-card" style={styles.card}>
      <LinearGradient colors={[colors.custom_eliteFrom, colors.custom_eliteMid, colors.custom_eliteTo]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
      <DiamondLine size={300} style={styles.watermark} />
      <View style={styles.brand}><DiamondMark width={20} /><T w="bold" size={11} color={colors.custom_rankSilver} style={styles.track}>WIT CARDS · RANK WORLD</T></View>
      <T w="bold" size={10.5} color={colors.custom_rankSilverMuted} style={[styles.track, styles.sp]}>JEE MAIN 2026 · EXPECTED PERCENTILE</T>
      <T testID="rank-share-pct" color={colors.custom_rankSilver} numberOfLines={1} adjustsFontSizeToFit style={styles.big}>{fmtPct(r.percentile)}</T>
      <T w="bold" size={10.5} color={colors.custom_rankBloodInk} style={[styles.track, styles.sp]}>RANK (CRL)</T>
      <T testID="rank-share-crl" color={colors.custom_rankSilver} numberOfLines={1} adjustsFontSizeToFit style={styles.mid}>{fmtRange(r.crl)}</T>
      {r.cat_rank ? <T size={12.5} color={colors.custom_rankSilver}>{`${r.cat_rank.label}: ${fmtRange(r.cat_rank.range)}`}</T> : null}
      {r.pwd_rank ? <T size={12.5} color={colors.custom_rankSilver}>{`${r.pwd_rank.label}: ${fmtRange(r.pwd_rank.range)}`}</T> : null}
      <T w="semibold" size={12.5} color={colors.custom_rankSilver} numberOfLines={2} style={[styles.center, styles.sp, styles.caps]}>{r.summary.toUpperCase()}</T>
      <T testID="rank-share-estimate" size={11.5} color={colors.custom_rankSilverMuted} style={styles.center}>{ESTIMATE}</T>
    </View>
    <Pill testID="rank-share-send" size="lg" icon="whatsapp" label="WhatsApp" accessibilityLabel="Card WhatsApp par bhejo" bg={colors.custom_whatsapp} ink={colors.onBrandPrimary} onPress={() => void send()} />
    <Press testID="rank-share-message" accessibilityRole="button" onPress={messageOnly} style={styles.plain}><T w="bold" size={13.5} color={colors.brandText}>Message only</T></Press>
    {msg ? <T testID="rank-share-error" w="semibold" size={13} color={colors.error} style={styles.center}>{msg}</T> : null}
  </DSheet>;
}

const styles = StyleSheet.create({
  card: { aspectRatio: 4 / 5, borderRadius: 22, borderWidth: 1, borderColor: colors.custom_eliteLine, alignItems: "center", justifyContent: "center", gap: 6, padding: space.xl, overflow: "hidden", backgroundColor: colors.custom_eliteMid },
  watermark: { position: "absolute", right: -120, top: -24 },
  brand: { flexDirection: "row", alignItems: "center", gap: space.sm },
  track: { letterSpacing: 3 },
  caps: { letterSpacing: 1.6 },
  sp: { marginTop: 6 },
  big: { fontFamily: SERIF, fontSize: 36, lineHeight: 44, letterSpacing: 0.5 },
  mid: { fontFamily: SERIF, fontSize: 24, lineHeight: 30 },
  center: { textAlign: "center" },
  plain: { minHeight: 44, alignItems: "center", justifyContent: "center" },
});
