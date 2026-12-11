// The arena's Gang tab is the Friends page in Phase 15 (the old app's GangTab / FriendCodeBox): your Friend Code with
// Copy and WhatsApp share, add a friend by code (preview first), duel by a 6-character code, challenge up to 4 friends
// to a match room, and the friends list (online first) with swipe actions to remove or block. Guests sign in first.
import * as Clipboard from "expo-clipboard";
import { useFocusEffect, useRouter } from "expo-router";
import { useCallback, useState } from "react";
import { Linking, StyleSheet, TextInput, View } from "react-native";
import { KeyboardAwareScrollView } from "react-native-keyboard-controller";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { SaveProgressPrompt } from "@/src/account/SaveProgressPrompt";
import { PrimaryButton } from "@/src/account/ui";
import { NameWithCrown } from "@/src/cup/Crown";
import { fmtCode, Friend, Room, shareText, useWho } from "@/src/duel/api";
import { Avatar } from "@/src/duel/MatchParts";
import { MyGangs } from "@/src/duel/MyGangs";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { GlossyCTA, Skeleton } from "@/src/kit/feedback";
import { SwipeRow } from "@/src/kit/SwipeRow";
import { useTabContentPad } from "@/src/nav/tabSpace";
import { useNote } from "@/src/note/Note";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { decodePicks, rf, uuid } from "@/src/rapid/api";
import { setArenaTab } from "@/src/rapid/arenaTab";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { storage } from "@/src/utils/storage";

export const FRIENDS_EMPTY = "No friends yet. Send your Friend Code on WhatsApp, or enter a friend's code above.";
type Preview = Friend & { is_me: boolean; friend: boolean };

export function FriendsPage() {
  const insets = useSafeAreaInsets();
  const pad = useTabContentPad();
  const { account } = useAccount();
  const { colors } = useTheme();
  const [ask, setAsk] = useState(false);
  if (!account) {
    return (
      <View testID="friends-guest" style={[styles.page, { paddingTop: insets.top + 16, paddingBottom: pad }]}>
        <T variant="display">Gang & Friends</T>
        <GlassCard style={styles.card}>
          <Icon name="gang" size={32} color={colors.emerald} strokeWidth={1.4} />
          <T variant="headline">Play with your friends</T>
          <T variant="callout" tone="secondary">Friend Codes, gangs, duels and match rooms need a free account, so your friends always find you.</T>
          <PrimaryButton testID="friends-sign-in" label="Save your progress" onPress={() => setAsk(true)} />
          <T variant="caption" tone="tertiary">Quick Match works as a guest: Arena → Quick Match.</T>
        </GlassCard>
        <SaveProgressPrompt open={ask} notNow={() => setAsk(false)} close={() => setAsk(false)} />
      </View>
    );
  }
  return <Signed />;
}

function Signed() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const pad = useTabContentPad();
  const { colors } = useTheme();
  const note = useNote();
  const who = useWho();
  const { exam: ex } = usePrefs();
  const exam = ex ?? "JEE";
  const [code, setCode] = useState<string | null>(null);
  const [list, setList] = useState<Friend[] | null>(null);
  const [entry, setEntry] = useState("");
  const [preview, setPreview] = useState<Preview | null>(null);
  const [addErr, setAddErr] = useState("");
  const [duelCode, setDuelCode] = useState("");
  const [sel, setSel] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);

  const load = useCallback(() => {
    void rf<{ code: string }>("/friends/code", who).then((r) => setCode(r.code)).catch(() => {});
    void rf<{ items: Friend[] }>("/friends", who).then((r) => setList(r.items)).catch(() => setList((l) => l ?? []));
  }, [who.token]); // eslint-disable-line react-hooks/exhaustive-deps
  useFocusEffect(load);

  const picks = async () => decodePicks((await storage.getItem<string>(`witcards.rf.picks.${exam}`, "")) ?? "") ?? [];
  const find = async () => {
    setAddErr(""); setPreview(null);
    const c = entry.replace(/[^A-Za-z0-9]/g, "").toUpperCase();
    if (c.length !== 8) { setAddErr("A Friend Code has 8 letters and numbers."); return; }
    try {
      const p = await rf<Preview>(`/friends/code/${c}`, who);
      if (p.is_me) setAddErr("That's your own code! Share it with a friend."); else setPreview(p);
    } catch (e) { setAddErr(e instanceof Error ? e.message : "Something went wrong."); }
  };
  const add = async () => {
    try {
      const r = await rf<{ friend: Friend }>("/friends", who, { method: "POST", body: { code: entry.replace(/[^A-Za-z0-9]/g, "").toUpperCase() } });
      note(`${r.friend.name} is now your friend`); setPreview(null); setEntry(""); load();
    } catch (e) { setAddErr(e instanceof Error ? e.message : "Something went wrong."); }
  };
  const drop = async (f: Friend, kind: "remove" | "block") => {
    await (kind === "remove" ? rf(`/friends/${f.pid}/remove`, who, { method: "POST", body: {} }) : rf("/blocks", who, { method: "POST", body: { pid: f.pid } })).catch(() => {});
    setSel((s) => s.filter((x) => x !== f.pid));
    note(kind === "remove" ? `${f.name} removed` : `${f.name} blocked`); load();
  };
  const needPicks = (p: unknown[]) => { if (p.length) return false; note("Pick chapters on the Arena first"); setArenaTab("arena"); return true; };
  const createDuel = async () => {
    const p = await picks();
    if (needPicks(p)) return;
    router.push({ pathname: "/rapid/duel", params: { kind: "code", exam, picks: JSON.stringify(p), n: "30", r: uuid() } });
  };
  const joinDuel = () => {
    const c = duelCode.replace(/[^A-Za-z0-9]/g, "").toUpperCase();
    if (c.length !== 6) { note("A duel code has 6 letters and numbers."); return; }
    router.push({ pathname: "/rapid/duel", params: { kind: "join", exam, code: c } });
  };
  const challenge = async () => {
    const p = await picks();
    if (needPicks(p)) return;
    setBusy(true);
    try {
      const room = await rf<Room>("/challenges", who, { method: "POST", body: { exam, pids: sel, picks: p, count: 30 } });
      setSel([]);
      router.push({ pathname: "/rapid/room", params: { id: room.id } });
    } catch (e) { note(e instanceof Error ? e.message : "Something went wrong."); } finally { setBusy(false); }
  };
  const share = () => code && void Linking.openURL(`https://api.whatsapp.com/send?text=${encodeURIComponent(shareText(code))}`);
  const copy = async () => { if (code) { await Clipboard.setStringAsync(shareText(code)); note("Friend Code copied"); } };

  return (
    <KeyboardAwareScrollView testID="friends-page" bottomOffset={24} keyboardShouldPersistTaps="handled" showsVerticalScrollIndicator={false}
      contentContainerStyle={[styles.page, { paddingTop: insets.top + 16, paddingBottom: pad }]}>
      <T testID="gang-friends-title" variant="display">Gang & Friends</T>
      <MyGangs />
      <T variant="headline">Friends</T>
      <GlassCard testID="friend-code-box" style={styles.card}>
        <T variant="eyebrow" tone="tertiary">YOUR FRIEND CODE</T>
        {code ? <T testID="friend-code" variant="display" style={{ color: colors.sapphire, letterSpacing: 3 }}>{fmtCode(code)}</T> : <Skeleton rows={1} height={40} testID="friend-code-loading" />}
        <View style={styles.row}>
          <View style={styles.half}><PressScale testID="friend-code-copy" accessibilityRole="button" onPress={() => void copy()} style={[styles.ghost, { borderColor: colors.hairline }]}><Icon name="copy" size={16} color={colors.textSecondary} /><T variant="label">Copy</T></PressScale></View>
          <View style={styles.half}><PressScale testID="friend-code-share" accessibilityRole="button" onPress={share} style={[styles.ghost, { borderColor: colors.hairline }]}><Icon name="share" size={16} color={colors.textSecondary} /><T variant="label">WhatsApp</T></PressScale></View>
        </View>
      </GlassCard>

      <GlassCard testID="friend-add" style={styles.card}>
        <T variant="headline">Add a friend</T>
        <View style={styles.row}>
          <TextInput testID="friend-add-input" value={entry} onChangeText={(v) => { setEntry(v.toUpperCase()); setPreview(null); setAddErr(""); }} placeholder="XXXX XXXX" autoCapitalize="characters"
            autoCorrect={false} maxLength={9} placeholderTextColor={colors.textTertiary} onSubmitEditing={() => void find()}
            style={[styles.input, { color: colors.inputText, borderColor: colors.hairline, backgroundColor: colors.glassTop }]} />
          <PressScale testID="friend-add-find" accessibilityRole="button" onPress={() => void find()} style={[styles.btn, { backgroundColor: colors.ctaFill, borderColor: colors.ctaRim }]}><T variant="label" style={{ color: colors.ctaLabel }}>Find</T></PressScale>
        </View>
        {addErr ? <T testID="friend-add-error" variant="caption" style={{ color: colors.ruby }}>{addErr}</T> : null}
        {preview ? (
          <View testID="friend-preview" style={styles.person}>
            <Avatar p={{ ...preview, bot: false, you: false }} size={36} />
            <View style={styles.flex}><T variant="label" numberOfLines={1}>{preview.name}</T><T variant="caption" tone="tertiary">Level {preview.level}</T></View>
            {preview.friend ? <T variant="caption" tone="secondary">Already friends</T>
              : <PressScale testID="friend-preview-add" accessibilityRole="button" onPress={() => void add()} style={[styles.btn, { backgroundColor: colors.ctaFill, borderColor: colors.ctaRim }]}><T variant="label" style={{ color: colors.ctaLabel }}>Add</T></PressScale>}
          </View>
        ) : null}
      </GlassCard>

      <GlassCard testID="friend-duel" style={styles.card}>
        <T variant="headline">Duel by code</T>
        <GlossyCTA testID="friend-duel-create" label="Create a duel code" icon="bolt" onPress={() => void createDuel()} />
        <View style={styles.row}>
          <TextInput testID="friend-duel-input" value={duelCode} onChangeText={(v) => setDuelCode(v.toUpperCase())} placeholder="6-letter code" autoCapitalize="characters" autoCorrect={false} maxLength={6}
            placeholderTextColor={colors.textTertiary} onSubmitEditing={joinDuel} style={[styles.input, { color: colors.inputText, borderColor: colors.hairline, backgroundColor: colors.glassTop }]} />
          <PressScale testID="friend-duel-join" accessibilityRole="button" onPress={joinDuel} style={[styles.btn, { backgroundColor: colors.ctaFill, borderColor: colors.ctaRim }]}><T variant="label" style={{ color: colors.ctaLabel }}>Join</T></PressScale>
        </View>
      </GlassCard>

      <View style={styles.between}>
        <T variant="headline">Your friends</T>
        {list?.length ? <T variant="caption" tone="tertiary">Tap to pick · swipe for more</T> : null}
      </View>
      {list === null ? <Skeleton rows={3} height={60} testID="friends-loading" /> : !list.length ? (
        <T testID="friends-empty" variant="callout" tone="secondary">{FRIENDS_EMPTY}</T>
      ) : list.map((f) => {
        const on = sel.includes(f.pid);
        return (
          <SwipeRow key={f.pid} testID={`friend-row-${f.pid}`} pressTestID={`friend-pick-${f.pid}`}
            onPress={() => setSel((s) => (on ? s.filter((x) => x !== f.pid) : s.length >= 4 ? (note("Up to 4 friends in one match"), s) : [...s, f.pid]))}
            actions={[{ label: "Remove", icon: "close", tone: "gold", testID: `friend-remove-${f.pid}`, onPress: () => void drop(f, "remove") },
              { label: "Block", icon: "lock", tone: "ruby", testID: `friend-block-${f.pid}`, onPress: () => void drop(f, "block") }]}>
            <GlassCard style={[styles.person, styles.rowCard, on && { borderColor: colors.sapphire, borderWidth: 1.5 }]}>
              <Avatar p={{ ...f, bot: false, you: false }} size={36} />
              <View style={styles.flex}>
                <NameWithCrown name={f.name} crown={f.crown} />
                <View style={styles.online}><View style={[styles.dot, { backgroundColor: f.online ? colors.emerald : colors.hairline }]} /><T variant="caption" tone="tertiary">{f.online ? "Online" : "Offline"} · Level {f.level}</T></View>
              </View>
              <Icon name={on ? "check" : "bolt"} size={18} color={on ? colors.sapphire : colors.textTertiary} />
            </GlassCard>
          </SwipeRow>
        );
      })}
      {sel.length ? <GlossyCTA testID="friends-challenge" label={`Challenge ${sel.length} friend${sel.length > 1 ? "s" : ""}`} icon="bolt" busy={busy} onPress={() => void challenge()} /> : null}
    </KeyboardAwareScrollView>
  );
}

const styles = StyleSheet.create({
  half: { flex: 1, minWidth: 0 },
  page: { paddingHorizontal: 16, gap: 14 },
  card: { padding: 16, gap: 12 },
  row: { flexDirection: "row", gap: 10, alignItems: "center" },
  between: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 8, marginTop: 4 },
  ghost: { flex: 1, minHeight: 46, borderRadius: 16, borderWidth: 1, alignItems: "center", justifyContent: "center", flexDirection: "row", gap: 8 },
  input: { position: "relative", flex: 1, minWidth: 0, minHeight: 46, borderRadius: 14, borderWidth: 1, paddingHorizontal: 14, fontSize: 16, letterSpacing: 2 },
  btn: { minHeight: 46, minWidth: 64, paddingHorizontal: 16, borderRadius: 14, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  person: { flexDirection: "row", alignItems: "center", gap: 12 },
  rowCard: { paddingVertical: 10, paddingHorizontal: 14 },
  flex: { flex: 1, minWidth: 0 },
  online: { flexDirection: "row", alignItems: "center", gap: 6 },
  dot: { width: 8, height: 8, borderRadius: 4 },
});
