import React, { useEffect, useState } from "react";
import { Pressable, StyleSheet, View } from "react-native";
import { GUEST_MOVED, onGuestMoved } from "@/src/api/client";
import { storage } from "@/src/utils/storage";
import { Icon, T } from "@/src/components/ui";
import { arena } from "@/src/theme";
import { Panel } from "./arena";

type Gives = { xp: number; coins: number; coins_kept_with_guest: number; diamonds: Record<string, number>; items: string[]; freezes?: number };
const plural = (n: number, one: string, many: string) => `${n.toLocaleString("en-IN")} ${n === 1 ? one : many}`;

/** Once, after a sign-in brought this phone's guest play into the account (backend/wc_guest_move.py): what came across.
 * Read when the lobby opens and again the moment a move finishes (a guest who signs in from an open lobby sees it too). */
export function GuestMoved({ onShown }: { onShown?: () => void }) {
  const [gives, setGives] = useState<Gives | null>(null);
  useEffect(() => {
    let alive = true;
    const read = () => void storage.getItem<string | null>(GUEST_MOVED, null).then((raw) => {
      if (!alive || !raw) return;
      try { setGives(JSON.parse(raw)); onShown?.(); } catch { void storage.removeItem(GUEST_MOVED); }
    });
    read();
    const off = onGuestMoved(read);
    return () => { alive = false; off(); };
  }, [onShown]);
  if (!gives) return null;
  const gems = Object.values(gives.diamonds || {}).reduce((a, b) => a + b, 0);
  const parts = [gives.xp ? `${gives.xp.toLocaleString("en-IN")} XP` : "", gives.coins ? plural(gives.coins, "coin", "coins") : "",
    gems ? plural(gems, "diamond", "diamonds") : "", gives.items?.length ? plural(gives.items.length, "store item", "store items") : "",
    gives.freezes ? plural(gives.freezes, "streak freeze", "streak freezes") : ""].filter(Boolean);
  const close = () => { setGives(null); void storage.removeItem(GUEST_MOVED); };
  return <Panel testID="rf-guest-moved" style={styles.card}>
    <View style={styles.row}>
      <Icon name="check-circle" size={22} color={arena.online} />
      <T testID="rf-guest-moved-title" w="heavy" size={14} color={arena.text} style={styles.flex}>Guest ka khel aapke account mein aa gaya</T>
      <Pressable testID="rf-guest-moved-close" onPress={close} hitSlop={12} accessibilityRole="button" accessibilityLabel="Close" style={styles.close}>
        <Icon name="close" size={20} color={arena.muted} />
      </Pressable>
    </View>
    {parts.length ? <T testID="rf-guest-moved-what" w="bold" size={12.5} color={arena.gold}>{parts.join(" · ")}</T> : null}
    <T size={11.5} color={arena.muted}>Rounds, revision cards aur aaj ke quests bhi aa gaye.{gives.coins_kept_with_guest > 0 ? ` Ek guest se ${(gives.coins + gives.coins_kept_with_guest).toLocaleString("en-IN")} mein se zyada se zyada 2,000 coins aate hain.` : ""}</T>
  </Panel>;
}

const styles = StyleSheet.create({
  card: { gap: 6, padding: 14 },
  row: { flexDirection: "row", alignItems: "center", gap: 8 },
  flex: { flex: 1 },
  close: { minWidth: 44, minHeight: 44, alignItems: "center", justifyContent: "center" },
});
