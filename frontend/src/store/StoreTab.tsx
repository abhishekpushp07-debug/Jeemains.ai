// The Store (REQ-450–458; the old app's StoreTab / StoreParts): Avatars · Frames · Entries · Themes · Power-ups, the purchase
// sheet (buy / equip / unequip, stackable freezes), "Earn" and the "NEED n more" note. Coins and diamonds only: no real money.
import { useFocusEffect, useRouter } from "expo-router";
import { useCallback, useEffect, useState } from "react";
import { Modal, ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useWho } from "@/src/duel/api";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { GlossyCTA, Skeleton } from "@/src/kit/feedback";
import { rf } from "@/src/rapid/api";
import { Avatar, EntryFx, JEWEL } from "@/src/store/Look";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export type Item = { id: string; slot: "avatar" | "frame" | "entry" | "theme" | "powerup"; title: string; body?: string; price: number; gems?: Record<string, number>; rarity?: string;
  consumable?: boolean; owned: boolean; equipped: boolean };
export type Shop = { coins: number; freezes: number; diamonds: Record<string, number>; items: Item[]; look: { avatar: string; frame: string | null; entry: string | null }; theme?: string | null };
const TABS = [["avatar", "Avatars"], ["entry", "Entry Effects"], ["frame", "Frames"], ["theme", "Arenas"], ["powerup", "Power-ups"]] as const;
const EARN = ["2 coins for every correct card", "+50 coins for winning a match with 5 or more correct", "+30 coins for a flawless run of 10 or more cards", "Daily quests pay 30 to 50 coins each", "Coins are only earned by playing. No real money."];
const GEMS = [["red", "Red"], ["blue", "Blue"], ["emerald", "Emerald"], ["gold", "Gold"], ["kohinoor", "Kohinoor"]] as const;
const GEM_TONE: Record<string, string> = { red: JEWEL.ruby, blue: JEWEL.sapphire, emerald: JEWEL.emerald, gold: JEWEL.gold, kohinoor: JEWEL.kohinoor };
const GEM = (g: Record<string, number>) => Object.entries(g).map(([c, n]) => `${n} ${c[0].toUpperCase()}${c.slice(1)}`).join(" · ");
export const THEME_TINT: Record<string, string> = { theme_inferno: JEWEL.ruby, theme_ocean: JEWEL.emerald, theme_gold: JEWEL.gold };

let shared: Shop | null = null;
const listeners = new Set<(s: Shop | null) => void>();
const publish = (s: Shop | null) => { shared = s; listeners.forEach((f) => f(s)); };

/** The Store answer, shared by every screen that reads it: equipping an arena theme tints the arena at once (REQ-511). */
export function useShop() {
  const who = useWho();
  const [s, setLocal] = useState<Shop | null>(shared);
  useEffect(() => { listeners.add(setLocal); return () => { listeners.delete(setLocal); }; }, []);
  useFocusEffect(useCallback(() => { if (who.token || who.guestId) void rf<Shop>("/shop", who).then(publish).catch(() => {}); }, [who.token, who.guestId])); // eslint-disable-line react-hooks/exhaustive-deps
  return [s, publish] as const;
}

function need(s: Shop, i: Item): string | null {
  if (i.gems) { const short = Object.entries(i.gems).filter(([c, n]) => (s.diamonds[c] || 0) < n).map(([c, n]) => `${n - (s.diamonds[c] || 0)} ${c}`); return short.length ? `NEED ${short.join(", ")} more` : null; }
  return s.coins < i.price ? `NEED ${i.price - s.coins} more` : null;
}

export function StoreTab() {
  const { colors } = useTheme();
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const who = useWho();
  const [s, setS] = useShop();
  const [tab, setTab] = useState<(typeof TABS)[number][0]>("avatar");
  const [pick, setPick] = useState<Item | null>(null);
  const [earn, setEarn] = useState(false);
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);
  const [rid, setRid] = useState("");
  const open = (i: Item) => { setMsg(""); setRid(`${i.id}-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`); setPick(i); }; // one rid per sheet: a double tap is one buy
  const call = async (path: "buy" | "equip", body: object) => {
    if (busy) return;
    setMsg(""); setBusy(true);
    try { setS(await rf<Shop>(`/shop/${path}`, who, { method: "POST", body })); if (path === "equip") setPick(null); else setRid(`${pick?.id}-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`); }
    catch (e) { setMsg(e instanceof Error ? e.message : "Something went wrong."); } finally { setBusy(false); }
  };
  if (!s) return <View style={{ paddingTop: insets.top + 24, paddingHorizontal: 16 }}><Skeleton rows={4} height={90} testID="store-loading" /></View>;
  const items = s.items.filter((i) => i.slot === tab);
  const live = pick ? s.items.find((i) => i.id === pick.id) ?? pick : null;
  return (
    <View style={styles.flex}>
      <View style={[styles.head, { paddingTop: insets.top + 12 }]}>
        <T variant="display">Store</T>
        <GlassCard style={styles.walletCard}>
          <View style={styles.flex}>
            <T testID="store-coins" variant="headline" style={{ color: colors.gold, fontVariant: ["tabular-nums"] }}>{`${s.coins} coins`}</T>
            <T testID="store-freezes" variant="caption" tone="secondary">{`Your coins · ${s.freezes} streak freeze${s.freezes === 1 ? "" : "s"}`}</T>
          </View>
          <PressScale testID="store-earn" accessibilityRole="button" onPress={() => setEarn(true)} style={[styles.pill, { borderColor: colors.gold }]}><T variant="label" style={{ color: colors.gold }}>Earn</T></PressScale>
        </GlassCard>
        <View style={styles.wallet}>
          <PressScale testID="store-profile" accessibilityRole="button" onPress={() => router.push("/rapid/player/me")} style={[styles.pill, { borderColor: colors.hairline }]}><T variant="label">Profile</T></PressScale>
          <PressScale testID="store-vault" accessibilityRole="button" onPress={() => router.push("/rapid/vault")} style={[styles.pill, { borderColor: colors.hairline }]}><Icon name="gem" size={14} color={colors.textSecondary} /><T variant="label">Vault</T></PressScale>
        </View>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chipRow} contentContainerStyle={styles.chips}>
          {TABS.map(([id, label]) => (
            <PressScale key={id} testID={`store-tab-${id}`} accessibilityRole="button" accessibilityState={{ selected: tab === id }} onPress={() => setTab(id)}
              style={[styles.chip, { borderColor: tab === id ? colors.gold : colors.hairline, backgroundColor: tab === id ? colors.goldFill : undefined }]}><T variant="label">{label}</T></PressScale>
          ))}
        </ScrollView>
      </View>
      <ScrollView contentContainerStyle={[styles.grid, { paddingBottom: 120 }]}>
        {tab === "avatar" ? (
          <>
            <GlassCard testID="store-diamonds" style={[styles.wide, styles.panel]}>
              <T variant="eyebrow" style={[styles.center, { color: colors.gold }]}>YOUR DIAMONDS</T>
              <View style={styles.gems}>{GEMS.map(([c, l]) => (
                <View key={c} testID={`store-diamonds-${c}`} style={styles.gemCell}><Icon name="gem" size={18} color={GEM_TONE[c]} /><T variant="label" style={{ fontVariant: ["tabular-nums"] }}>{String(s.diamonds[c] || 0)}</T><T variant="caption" tone="tertiary" numberOfLines={1}>{l}</T></View>
              ))}</View>
              <T variant="caption" tone="secondary" style={styles.center}>Diamond specials wait in Avatars, Entry Effects and Frames.</T>
            </GlassCard>
            <View style={styles.wide}><PressScale testID="store-squads" accessibilityRole="button" accessibilityLabel="Cheer Squads. Unlock a squad early with diamonds" onPress={() => router.push("/rapid/squads")}>
              <GlassCard style={[styles.squads, { borderColor: colors.gold }]}>
                <Icon name="crown" size={22} color={colors.gold} />
                <View style={styles.flex}><T variant="label">Cheer Squads</T><T variant="caption" tone="secondary" numberOfLines={2}>Unlock a squad early with diamonds</T></View>
                <Icon name="chevronRight" size={18} color={colors.textSecondary} />
              </GlassCard>
            </PressScale></View>
          </>
        ) : null}
        {items.map((i) => (
          <View key={i.id} style={styles.cell}><PressScale testID={`store-item-${i.id}`} accessibilityRole="button" onPress={() => open(i)} style={styles.full}>
            <GlassCard style={[styles.card, { borderColor: i.equipped ? colors.emerald : colors.hairline }]}>
              <Preview i={i} look={s.look} size={64} />
              {i.rarity ? <View style={[styles.rarity, { borderColor: i.rarity === "diamond" ? JEWEL.sapphire : i.rarity === "legendary" ? colors.gold : colors.hairline }]}><T variant="caption" style={styles.rarityText}>{i.rarity.toUpperCase()}</T></View> : null}
              <T variant="label" numberOfLines={2} style={styles.center}>{i.title}</T>
              <T testID={`store-item-${i.id}-state`} variant="caption" style={[styles.center, { color: i.equipped ? colors.emerald : i.owned ? colors.sapphire : need(s, i) ? colors.ruby : colors.textSecondary }]} numberOfLines={2}>
                {i.equipped ? (i.slot === "avatar" ? "Selected ✓" : "Equipped ✓") : i.owned ? "OWNED" : need(s, i) ?? (i.gems ? GEM(i.gems) : i.price ? `${i.price} coins` : "FREE")}
              </T>
            </GlassCard>
          </PressScale></View>
        ))}
      </ScrollView>
      <Modal visible={!!live} transparent animationType="fade" onRequestClose={() => setPick(null)}>
        <View style={[styles.scrim, { backgroundColor: colors.dropShadow }]}>
          {live ? (
            <GlassCard testID="store-sheet" style={[styles.sheet, { paddingBottom: insets.bottom + 18, backgroundColor: colors.surface }]}>
              <T testID="store-sheet-title" variant="headline" style={[styles.center, { color: colors.gold }]}>Make it yours?</T>
              <View style={styles.centerBox}><Preview i={live} look={s.look} size={110} /></View>
              <T variant="headline" style={styles.center}>{live.title}</T>
              {live.body ? <T variant="callout" tone="secondary" style={styles.center}>{live.body}</T> : null}
              {live.consumable ? <T variant="caption" tone="tertiary" style={styles.center}>{`You have ${s.freezes}. They stack.`}</T> : null}
              {!live.owned || live.consumable ? <T testID="store-sheet-note" variant="caption" tone="secondary" style={styles.center}>{live.gems ? "Uses diamonds won with Phoenix streaks. No real money is charged." : "Uses coins earned in the game. No real money is charged."}</T> : null}
              {live.owned && !live.consumable ? (live.equipped && live.slot !== "avatar"
                ? <GlossyCTA testID="store-unequip" label="UNEQUIP" onPress={() => void call("equip", { id: null, slot: live.slot })} />
                : live.equipped ? <T variant="label" style={[styles.center, { color: colors.emerald }]}>Selected ✓</T>
                  : <GlossyCTA testID="store-equip" label="EQUIP" busy={busy} onPress={() => void call("equip", { id: live.id })} />)
                : need(s, live) ? <T testID="store-need" variant="headline" style={[styles.center, { color: colors.ruby }]}>{need(s, live)}</T>
                  : <GlossyCTA testID="store-buy" label={live.gems ? "Buy with diamonds" : `Buy · ${live.price} coins`} busy={busy} disabled={busy} onPress={() => void call("buy", { id: live.id, rid })} />}
              {msg ? <T testID="store-message" variant="callout" style={[styles.center, { color: colors.ruby }]}>{msg}</T> : null}
              <PressScale testID="store-sheet-close" accessibilityRole="button" onPress={() => setPick(null)} style={styles.plain}><T variant="label" tone="secondary">Keep browsing</T></PressScale>
            </GlassCard>
          ) : null}
        </View>
      </Modal>
      <Modal visible={earn} transparent animationType="fade" onRequestClose={() => setEarn(false)}>
        <View style={[styles.scrim, { backgroundColor: colors.dropShadow }]}>
          <GlassCard testID="store-earn-sheet" style={[styles.sheet, { paddingBottom: insets.bottom + 18, backgroundColor: colors.surface }]}>
            <T variant="headline" style={{ color: colors.gold }}>How do I earn coins?</T>
            {EARN.map((t) => (
              <View key={t} style={styles.row}><Icon name="sparkle" size={14} color={colors.gold} /><T variant="callout" tone="secondary" style={styles.flex}>{t}</T></View>
            ))}
            <GlossyCTA testID="store-earn-close" label="Got it" onPress={() => setEarn(false)} />
          </GlassCard>
        </View>
      </Modal>
    </View>
  );
}

function Preview({ i, look, size }: { i: Item; look: Shop["look"]; size: number }) {
  const { colors } = useTheme();
  if (i.slot === "avatar") return <Avatar avatar={i.id} frame={look.frame} size={size} />;
  if (i.slot === "frame") return <Avatar avatar={look.avatar} frame={i.id} size={size} />;
  if (i.slot === "entry") return <EntryFx entry={i.id} size={size + 8}><Avatar avatar={look.avatar} frame={look.frame} size={size * 0.62} /></EntryFx>;
  if (i.slot === "theme") return <View style={[styles.swatch, { width: size * 1.3, height: size, borderColor: THEME_TINT[i.id], backgroundColor: colors.glassTop }]}><View style={[StyleSheet.absoluteFill, { backgroundColor: THEME_TINT[i.id], opacity: 0.22, borderRadius: 14 }]} /></View>;
  return <Icon name="snowflake" size={size * 0.5} color={colors.sapphire} />;
}

const styles = StyleSheet.create({
  flex: { flex: 1, minWidth: 0 },
  head: { paddingHorizontal: 16, gap: 8 },
  wallet: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  pill: { minHeight: 36, flexDirection: "row", alignItems: "center", gap: 6, borderWidth: 1, borderRadius: 999, paddingHorizontal: 12 },
  chipRow: { height: 56, flexGrow: 0 },
  chips: { gap: 8, alignItems: "center" },
  chip: { height: 36, flexShrink: 0, borderWidth: 1, borderRadius: 999, paddingHorizontal: 14, justifyContent: "center" },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: 10, paddingHorizontal: 16, paddingTop: 4, maxWidth: 640, width: "100%", alignSelf: "center" },
  cell: { width: "48%", maxWidth: 300 },
  panel: { padding: 14, gap: 4 },
  wide: { width: "100%" },
  walletCard: { flexDirection: "row", alignItems: "center", gap: 12, padding: 14 },
  gems: { flexDirection: "row", justifyContent: "space-between", paddingVertical: 6 },
  gemCell: { flex: 1, alignItems: "center", gap: 2 },
  squads: { flexDirection: "row", alignItems: "center", gap: 12, padding: 14, borderWidth: 1 },
  rarity: { borderWidth: 1, borderRadius: 999, paddingHorizontal: 8, paddingVertical: 1 },
  rarityText: { fontSize: 10, letterSpacing: 1 },
  full: { width: "100%" },
  card: { padding: 10, gap: 6, alignItems: "center", borderWidth: 1, minHeight: 150 },
  center: { textAlign: "center" },
  centerBox: { alignItems: "center", paddingVertical: 6 },
  swatch: { borderWidth: 1, borderRadius: 14, overflow: "hidden" },
  scrim: { flex: 1, justifyContent: "flex-end" },
  sheet: { margin: 12, padding: 20, gap: 10 },
  row: { flexDirection: "row", gap: 8, alignItems: "flex-start" },
  plain: { minHeight: 48, alignItems: "center", justifyContent: "center" },
});
