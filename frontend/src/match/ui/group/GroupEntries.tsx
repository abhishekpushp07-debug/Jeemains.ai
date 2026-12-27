// Phase 97: the group-play entries in Match setup, next to the duel entries: Play with friends (create a room, or join
// one with its code), Gang War, Cups and Boards. Hidden when the server says Match group play is off (not_available).
import { useRouter } from "expo-router";
import { useState } from "react";
import { Modal, Pressable, StyleSheet, TextInput, View } from "react-native";

import { useAccount } from "@/src/account/AccountProvider";
import { GlassCard } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import { duelMessage, duelsUnavailable, noteUnavailable } from "@/src/match/state/duels";
import { groupMessage, rooms } from "@/src/match/state/group";
import { useWorld } from "@/src/match/ui/World";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

const msg = (e: unknown) => groupMessage(e, duelMessage);

export function GroupDock({ chosen, level, title }: { chosen: string[]; level: number; title: string }) {
  const router = useRouter(), w = useWorld(), { colors } = useTheme();
  const [sheet, setSheet] = useState(false), [off, setOff] = useState(duelsUnavailable());
  if (off) return null;
  const scope = { chapter_ids: chosen.join(","), level: String(level), title };
  const none = !chosen.length;
  const links: [string, string, () => void, boolean][] = [
    ["match-group-friends", "Play with friends", () => setSheet(true), false],
    ["match-group-gangwar", "Gang War", () => router.push({ pathname: "/match/gangwar", params: scope } as never), none],
    ["match-group-cups", "Cups", () => router.push({ pathname: "/match/cups", params: scope } as never), false],
    ["match-group-boards", "Boards", () => router.push("/match/boards" as never), false],
  ];
  return (
    <View testID="match-group-entries" style={styles.row}>
      {links.map(([id, label, go, dis]) => (
        <Pressable key={id} testID={id} accessibilityRole="button" accessibilityState={{ disabled: dis }} hitSlop={6} onPress={() => { if (!dis) go(); }} style={({ pressed }) => [styles.link, { opacity: pressed ? 0.6 : 1 }]}>
          <T variant="label" style={{ color: dis ? colors.textTertiary : w.accentText, fontFamily: fonts.bold }}>{label}</T>
        </Pressable>))}
      {sheet ? <FriendsSheet chosen={chosen} level={level} title={title} onOff={() => { setSheet(false); setOff(true); }} onClose={() => setSheet(false)} /> : null}
    </View>
  );
}

function FriendsSheet({ chosen, level, title, onOff, onClose }: { chosen: string[]; level: number; title: string; onOff: () => void; onClose: () => void }) {
  const router = useRouter(), { colors } = useTheme();
  const { token, guestId } = useAccount(), who = { token, guestId };
  const [code, setCode] = useState(""), [busy, setBusy] = useState(""), [note, setNote] = useState("");
  const go = (id: string) => { onClose(); router.push({ pathname: "/match/room", params: { id, kind: "room", title } } as never); };
  const run = async (k: string, f: () => Promise<{ room_id: string }>) => {
    setBusy(k); setNote("");
    try { go((await f()).room_id); } catch (e) { if (noteUnavailable(e)) onOff(); else setNote(msg(e)); } finally { setBusy(""); }
  };
  return (
    <Modal transparent animationType="fade" visible onRequestClose={onClose}>
      <Pressable testID="match-group-friends-backdrop" style={styles.scrim} onPress={onClose}>
        <Pressable onPress={() => {}} style={styles.wrap}>
          <GlassCard testID="match-group-friends-sheet" radius={24} style={styles.sheet}>
            <T variant="headline" style={{ fontFamily: fonts.bold }}>Play with friends</T>
            <T variant="caption" tone="secondary">A room of 3 to 5: you and up to 4 friends on one identical round. Empty seats can take practice rivals.</T>
            <GlossyCTA testID="match-room-create" label={chosen.length ? "Create a room" : "Pick a chapter to create a room"} icon="users" busy={busy === "create"} disabled={!chosen.length || !!busy} onPress={() => void run("create", () => rooms.create(who, chosen, level))} />
            <T variant="label" style={{ fontFamily: fonts.bold, marginTop: 4 }}>Got a room code? Join with it</T>
            <TextInput allowFontScaling={false} testID="match-room-code-input" value={code} onChangeText={(t) => setCode(t.replace(/[^A-Za-z0-9]/g, "").toUpperCase().slice(0, 6))} autoCapitalize="characters" autoCorrect={false}
              placeholder="6-character code" placeholderTextColor={colors.textTertiary} style={[styles.input, { borderColor: colors.hairline, color: colors.text }]} />
            {note ? <T testID="match-room-entry-note" variant="caption" tone="secondary">{note}</T> : null}
            <GlossyCTA testID="match-room-join" label="Join room" busy={busy === "join"} disabled={code.length !== 6 || !!busy} onPress={() => void run("join", () => rooms.join(who, code))} />
            <GlossyCTA testID="match-group-friends-close" label="Close" onPress={onClose} />
          </GlassCard>
        </Pressable>
      </Pressable>
    </Modal>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", flexWrap: "wrap", columnGap: 14, rowGap: 2, justifyContent: "space-between" },
  link: { minHeight: 32, justifyContent: "center", paddingHorizontal: 2 },
  scrim: { flex: 1, backgroundColor: "rgba(10,20,30,0.45)", justifyContent: "center", padding: 20 },
  wrap: { width: "100%", maxWidth: 460, alignSelf: "center" },
  sheet: { padding: 18, gap: 10 },
  input: { borderWidth: 1, borderRadius: 14, minHeight: 48, paddingHorizontal: 14, fontSize: 22, letterSpacing: 6, fontFamily: fonts.bold },
});
