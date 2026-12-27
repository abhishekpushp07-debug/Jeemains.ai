// Phase 97 (REQ-9713, JRN-9709) + 97u: Gang War setup. 1) Pick your gang (GET /gangwars/my-gangs, shared Rapid Fire
// gangs, read only). 2) Its open wars (GET /gangwars/open?gang_id=): "You're seated" (open the lobby) or "Join".
// 3) Challenge another gang (found by name or gang code) on the chapters you picked, sent with my_gang_id. Members of
// both gangs also get the war in the Match inbox. Everything goes to the war's lobby (/match/room?kind=gangwar).
import { useLocalSearchParams, useRouter } from "expo-router";
import { useCallback, useEffect, useMemo, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, TextInput, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { GlassCard, RoundButton } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import type { Gang, GangRecord, OpenWar } from "@/src/match/api/group";
import { DuelError, duelMessage } from "@/src/match/state/duels";
import { groupMessage, wars } from "@/src/match/state/group";
import { WorldScreen, useWorld } from "@/src/match/ui/World";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

const msg = (e: unknown) => groupMessage(e, duelMessage);

export function GangWarScreen() {
  const p = useLocalSearchParams<{ chapter_ids?: string; level?: string; title?: string }>();
  const router = useRouter(), insets = useSafeAreaInsets(), w = useWorld(), { colors } = useTheme();
  const { token, guestId } = useAccount(), who = useMemo(() => ({ token, guestId }), [token, guestId]);
  const chosen = (p.chapter_ids ?? "").split(",").filter(Boolean), level = Number(p.level) || 1;
  const [mine, setMine] = useState<Gang[] | null>(null), [pick, setPick] = useState<string | null>(null), [rec, setRec] = useState<Record<string, GangRecord>>({});
  const [open, setOpen] = useState<OpenWar[] | null>(null);
  const [q, setQ] = useState(""), [found, setFound] = useState<Gang[] | null>(null), [busy, setBusy] = useState(""), [note, setNote] = useState("");
  useEffect(() => {
    if (!token && !guestId) return;
    void wars.myGangs(who).then((r) => { setMine(r.gangs); setPick((x) => x ?? r.gangs[0]?.id ?? null); r.gangs.forEach((g) => void wars.record(who, g.id).then((v) => setRec((o) => ({ ...o, [g.id]: v }))).catch(() => {})); })
      .catch((e) => { setMine([]); if (e instanceof DuelError && e.code === "not_available") setNote("Match Gang War isn't open yet."); });
  }, [who]); // eslint-disable-line react-hooks/exhaustive-deps
  const loadOpen = useCallback(() => { if (pick) void wars.open(who, pick).then((r) => setOpen(r.wars)).catch(() => setOpen([])); }, [pick, who]);
  useEffect(() => { setOpen(null); loadOpen(); const t = setInterval(loadOpen, 5000); return () => clearInterval(t); }, [loadOpen]);
  const go = (id: string) => router.replace({ pathname: "/match/room", params: { id, kind: "gangwar", title: "Gang War" } } as never);
  const run = async (k: string, f: () => Promise<{ room_id: string }>) => { setBusy(k); setNote(""); try { go((await f()).room_id); } catch (e) { setNote(e instanceof DuelError && e.code === "not_available" ? "Match Gang War isn't open yet." : msg(e)); } finally { setBusy(""); } };
  const search = async () => { setBusy("search"); setNote(""); try { setFound((await wars.search(who, q.trim())).items.filter((x) => (x.kind ?? "gang") === "gang" && x.id !== pick)); } catch (e) { setNote(msg(e)); } finally { setBusy(""); } };
  const gname = mine?.find((g) => g.id === pick)?.name ?? "";
  return (
    <WorldScreen testID="match-gangwar-screen">
      <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={[styles.body, { paddingTop: insets.top + 8, paddingBottom: insets.bottom + 24 }]}>
        <View style={styles.head}>
          <RoundButton testID="match-gangwar-back" accessibilityLabel="Back" icon="chevronLeft" size={40} onPress={() => (router.canGoBack() ? router.back() : router.replace("/match"))} />
          <T variant="headline" style={{ flex: 1, fontFamily: fonts.bold }}>Gang War</T>
        </View>
        <T variant="callout" tone="secondary">Your gang against another gang, up to 5 a side, one identical round. The higher mean verified score wins.</T>
        <GlassCard testID="match-gangwar-mine" radius={22} style={styles.card}>
          <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>PICK YOUR GANG</T>
          {mine === null ? <ActivityIndicator testID="match-gangwar-loading" /> : !mine.length ? <T testID="match-gangwar-no-gang" variant="callout" tone="secondary">{"You're not in a gang yet. Make or join one in Rapid Fire → Gangs."}</T>
            : mine.map((g) => (
              <Pressable key={g.id} testID={`match-gangwar-gang-${g.id}`} accessibilityRole="radio" accessibilityState={{ selected: pick === g.id }} onPress={() => setPick(g.id)}
                style={({ pressed }) => [styles.row, { borderColor: pick === g.id ? w.deep : colors.hairline, borderWidth: pick === g.id ? 2 : 1, opacity: pressed ? 0.7 : 1 }]}>
                <View style={[styles.radio, { borderColor: w.deep }]}>{pick === g.id ? <View style={[styles.dot, { backgroundColor: w.deep }]} /> : null}</View>
                <T variant="label" numberOfLines={1} style={{ flex: 1, fontFamily: fonts.bold, color: colors.text }}>{`${g.name} · ${g.members}`}</T>
                <T variant="caption" tone="secondary">{rec[g.id] ? `Match ${rec[g.id].w}-${rec[g.id].l}-${rec[g.id].t}` : ""}</T>
              </Pressable>))}
        </GlassCard>
        {pick ? <GlassCard testID="match-gangwar-open" radius={22} style={styles.card}>
          <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>{`OPEN WARS · ${gname}`}</T>
          {open === null ? <ActivityIndicator /> : !open.length ? <T testID="match-gangwar-open-empty" variant="caption" tone="secondary">No open wars for this gang. Challenge one below.</T>
            : open.map((x) => (
              <View key={x.room_id} testID={`match-gangwar-open-${x.room_id}`} style={[styles.row, { borderColor: colors.hairline }]}>
                <View style={{ flex: 1, minWidth: 0 }}>
                  <T variant="label" numberOfLines={1} style={{ fontFamily: fonts.bold, color: colors.text }}>{`${x.gangs.A.name} vs ${x.gangs.B.name}`}</T>
                  <T variant="caption" tone="secondary">{`L${x.level} · ${x.seated.A} v ${x.seated.B} seated${x.status === "starting" ? " · starting" : ""}`}</T>
                </View>
                {x.you_seated ? <GlossyCTA testID={`match-gangwar-open-${x.room_id}-seated`} label="You're seated" onPress={() => go(x.room_id)} />
                  : <GlossyCTA testID={`match-gangwar-open-${x.room_id}-join`} label="Join" busy={busy === x.room_id} disabled={!!busy || x.status !== "open"} onPress={() => void run(x.room_id, () => wars.join(who, x.room_id))} />}
              </View>))}
        </GlassCard> : null}
        {pick ? <GlassCard testID="match-gangwar-challenge" radius={22} style={styles.card}>
          <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>CHALLENGE A GANG</T>
          {!chosen.length ? <T variant="caption" tone="secondary">Pick chapters in Match first: the war plays them.</T> : null}
          <View style={styles.row2}>
            <TextInput allowFontScaling={false} testID="match-gangwar-search-input" value={q} onChangeText={setQ} placeholder="Gang name or code" placeholderTextColor={colors.textTertiary} autoCorrect={false} onSubmitEditing={() => { if (q.trim().length >= 2) void search(); }}
              style={[styles.input, { borderColor: colors.hairline, color: colors.text }]} />
            <GlossyCTA testID="match-gangwar-search" label="Find" busy={busy === "search"} disabled={q.trim().length < 2 || !!busy} onPress={() => void search()} />
          </View>
          {found && !found.length ? <T testID="match-gangwar-search-empty" variant="caption" tone="secondary">No gang found.</T> : null}
          {found?.map((g) => (
            <Pressable key={g.id} testID={`match-gangwar-rival-${g.id}`} accessibilityRole="button" accessibilityLabel={`Challenge ${g.name}`} disabled={!chosen.length || !!busy} onPress={() => void run(g.id, () => wars.create(who, chosen, level, g.id, pick))}
              style={({ pressed }) => [styles.row, { borderColor: colors.hairline, opacity: pressed || busy === g.id ? 0.6 : 1 }]}>
              <T variant="label" numberOfLines={1} style={{ flex: 1, color: colors.text }}>{`${g.name} · ${g.members}`}</T>
              <T variant="caption" style={{ color: chosen.length ? w.accentText : colors.textTertiary, fontFamily: fonts.bold }}>{busy === g.id ? "Sending…" : `Challenge as ${gname}`}</T>
            </Pressable>))}
        </GlassCard> : null}
        {note ? <T testID="match-gangwar-note" variant="caption" tone="secondary">{note}</T> : null}
      </ScrollView>
    </WorldScreen>
  );
}

const styles = StyleSheet.create({
  body: { gap: 12, paddingHorizontal: 14, width: "100%", maxWidth: 600, alignSelf: "center" },
  head: { flexDirection: "row", alignItems: "center", gap: 10 },
  card: { padding: 16, gap: 8 },
  row: { flexDirection: "row", alignItems: "center", gap: 10, borderWidth: 1, borderRadius: 14, paddingHorizontal: 12, minHeight: 48, paddingVertical: 4 },
  row2: { flexDirection: "row", gap: 8, alignItems: "center" },
  radio: { width: 20, height: 20, borderRadius: 10, borderWidth: 2, alignItems: "center", justifyContent: "center" },
  dot: { width: 10, height: 10, borderRadius: 5 },
  input: { flex: 1, borderWidth: 1, borderRadius: 14, minHeight: 46, paddingHorizontal: 12, fontSize: 16 },
});
