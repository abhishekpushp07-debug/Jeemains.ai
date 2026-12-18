import React, { useCallback, useState } from "react";
import { Image, RefreshControl, ScrollView, StyleSheet, View, useWindowDimensions } from "react-native";
import { useFocusEffect, useRouter } from "expo-router";
import { LinearGradient } from "expo-linear-gradient";
import { rf, uuid } from "@/src/api/client";
import { useAuth } from "@/src/auth";
import { useCached } from "@/src/useCached";
import { Icon, T } from "@/src/components/ui";
import { rewardsReady, useGameProfile } from "@/src/components/game";
import { arena } from "@/src/theme";
import { Alive, Emblem, GameIcon, GameIconName, PhoenixDiamond, topGem } from "./Art";
import { Badge, GoldTitle, Panel, RaisedButton, Ribbon, SectionTitle } from "./arena";
import { Jelly, Twinkles } from "./juice";
import { Face, GemStrip } from "./parts";
import { LiveStrip } from "./LiveStrip";
import { BadlaStrip } from "./BadlaStrip";
import { CupNightBanner } from "./CupNight";
import { ChampionsWall } from "./ChampionsWall";
import { ScopeSheet } from "./ScopeSheet";
import { CARD_SECONDS, CatalogSubject, Pick, cardCount, encodePicks, fitCount, getCardCount, scopeLabel, setScope, useCardCount, useScope } from "./scope";
import { useBank } from "@/src/offline/bank";
import { ErrorBox, Sheet } from "./ui";
import { Friend, GangRow, go, seenText, sendChallenge, setArenaTab, useFriends, useGangs, useInbox } from "./social";
import { Glitter } from "./Glitter";
import { AllIndiaCard } from "./AllIndiaCard";
import { dailyStyleName, useDaily, useDailyLook } from "./daily";
import { WeakSprintStrip, useWeakTopics } from "./WeakSprint";
import { WeakChapters, WeakSheet } from "./WeakSheet";
import { useArenaFrameWatch, useStill } from "@/src/motion";
import { useGuestMode } from "@/src/guestMode";
import { StudentsOnly } from "./GuestDoor";
import { GuestMoved } from "./GuestMoved";
import Animated, { css } from "react-native-reanimated";
import { WC_EXAM } from "@/src/witcircle/shown";
import { ARENA_NEET } from "@/src/witcircle/arenaExam";
import { NeetQuizSoon } from "@/src/witcircle/NeetQuizSoon";

const NONE: Pick[] = [];
// The owner's PCM picture (π, atom, flask and book in a gold frame), 360 × 363 with its corners cut round (1 Dec 2026).
// NEET's is the same picture with Biology's DNA and leaf where π stands (plan/witcircle/part4/tools/pcb_tile.py).
const PCM_TILE = WC_EXAM === "NEET" ? require("../../assets/images/pcb-tile.webp") : require("../../assets/images/pcm-tile.webp");
// Its gold light (the owner, 1 Dec 2026): three soft round layers just outside the frame, one breath every ~2.2 s
// (1.1 s brighter, 1.1 s dimmer). With reduced motion, or while another screen is in front, it rests half bright.
const GLOW = css.keyframes({ from: { opacity: 0.35 }, to: { opacity: 1 } });
const GLOW_MS = 1100;
const GLOW_RINGS = [[6, 0.1], [4, 0.16], [2, 0.26]] as const; // [px outside the picture, strength]
const PICTURE_RADIUS = 0.186; // the file's own corner, 205 of 1101 px

function Sticker({ icon, label, badge, onPress, testID, delay, narrow }: { icon: GameIconName; label: string; badge: number; onPress: () => void; testID: string; delay: number; narrow?: boolean }) {
  return <Jelly testID={testID} onPress={onPress} accessibilityLabel={badge ? `${label}, ${badge}` : label} style={[styles.sticker, narrow && styles.stickerNarrow]}>
    <Alive kind="wiggle" delay={delay}><GameIcon name={icon} size={narrow ? 48 : 56} /></Alive>
    {badge ? <Badge n={badge > 99 ? "99+" : badge} testID={`${testID}-badge`} style={styles.stickerBadge} /> : null}
    <T w="heavy" size={narrow ? 10 : 11} color={arena.aqua} numberOfLines={narrow ? 2 : 1} style={styles.center}>{label}</T>{/* small phone: "Revision cards" on two lines, never cut */}
  </Jelly>;
}

function Tile({ icon, label, sub, badge, onPress, testID, delay, disabled, narrow }: { icon: GameIconName; label: string; sub: string; badge?: number; onPress: () => void; testID: string; delay: number; disabled?: boolean; narrow?: boolean }) {
  return <Jelly testID={testID} onPress={onPress} disabled={disabled} accessibilityLabel={`${label}. ${sub}`} style={styles.tile}>
    <Glitter radius={20} sparkles={2} style={styles.tileFill} inner={styles.tileInner}><LinearGradient colors={[arena.panelHi, arena.panel]} style={styles.tileFace}>
      <View pointerEvents="none" style={styles.tileGloss} />
      <Alive kind="hop" delay={delay}><GameIcon name={icon} size={narrow ? 52 : 60} /></Alive>
      {/* A long name is written a little smaller, and may take two lines on a small phone. */}
      <T testID={`${testID}-label`} w="heavy" size={label.length > 12 ? (narrow ? 10.5 : 11.5) : narrow ? 11.5 : 13} color={arena.text} numberOfLines={narrow || label.length > 12 ? 2 : 1} style={styles.center}>{label}</T>
      <T testID={`${testID}-sub`} w="bold" size={10.5} color={arena.aqua} numberOfLines={1}>{sub}</T>
    </LinearGradient></Glitter>
    {badge ? <Badge n={badge} testID={`${testID}-badge`} style={styles.tileBadge} /> : null}
  </Jelly>;
}

/** The middle mode is the owner's PCM picture itself: no card, no words on it, standing in the middle of the row
 *  as tall as the other two tiles allow (the owner, 1 Dec 2026). Its name stays for screen readers. */
function PictureTile({ label, sub, onPress, testID, disabled }: { label: string; sub: string; onPress: () => void; testID: string; disabled?: boolean }) {
  // Sized from the tile's own width (a required picture would otherwise take its natural 363 px height on the web).
  const [w, setW] = useState(0);
  const still = useStill();
  const side = Math.min(w, 132), high = Math.round(side * 363 / 360), corner = Math.round(side * PICTURE_RADIUS);
  return <Jelly testID={testID} onPress={onPress} disabled={disabled} accessibilityLabel={`${label}. ${sub}`} style={styles.tile}>
    <View style={styles.pictureSlot} onLayout={(e) => setW(Math.round(e.nativeEvent.layout.width))}>
      {side ? <View style={{ width: side, height: high }}>
        <Animated.View testID={`${testID}-glow`} pointerEvents="none" style={[styles.glow, still ? styles.glowRest
          : { animationName: GLOW, animationDuration: GLOW_MS, animationIterationCount: "infinite", animationDirection: "alternate", animationTimingFunction: "ease-in-out" }]}>
          {GLOW_RINGS.map(([out, strength]) => <View key={out} style={[styles.glowRing, { top: -out, left: -out, right: -out, bottom: -out, borderRadius: corner + out, opacity: strength }]} />)}
        </Animated.View>
        <Image testID={`${testID}-picture`} source={PCM_TILE} resizeMode="contain" style={{ width: side, height: high }} />
      </View> : null}
    </View>
  </Jelly>;
}

/** Arena tab: a game lobby with a stage, three mode tiles, your gang and friends, and one big PLAY button. */
export function LobbyTab() {
  const router = useRouter(), { user } = useAuth(), uid = user?.id || "";
  useArenaFrameWatch();
  const { width } = useWindowDimensions(), narrow = width < 360;
  const picks = useScope(), inbox = useInbox();
  const [sheet, setSheet] = useState<"" | "chapters" | "weak">(""), [pending, setPending] = useState<"" | "ai" | "solo">("");
  const [quick, setQuick] = useState<{ gang?: GangRow; friend?: Friend } | null>(null);
  const [busy, setBusy] = useState(false), [error, setError] = useState("");
  // A Rapid Fire guest (src/guestMode.ts): every game here, but friends and gangs come with signing in.
  const guest = useGuestMode(), [friendsDoor, setFriendsDoor] = useState(false);
  const cat = useCached<any>(`rf.catalog.${WC_EXAM}.portrait`, () => rf(`/catalog?exam=${WC_EXAM}`, uid));
  const prof = useGameProfile(uid), friends = useFriends(uid), gangs = useGangs(uid);
  const weak = useCached<WeakChapters>(uid ? `u.${uid}.revision.${WC_EXAM}` : null, () => rf(`/revision?exam=${WC_EXAM}`, uid), false);
  const daily = useDaily(uid), look = useDailyLook(), cardSize = Math.min(width, 560) - 32, weakTopics = useWeakTopics(uid);
  const { revalidate } = prof, { reload: reloadFriends } = friends, { reload: reloadGangs } = gangs, { reload: reloadWeak } = weak, { reload: reloadDaily } = daily, { reload: reloadTopics } = weakTopics;
  useFocusEffect(useCallback(() => { revalidate(); reloadFriends(); reloadGangs(); reloadWeak(); reloadDaily(); reloadTopics(); }, [revalidate, reloadFriends, reloadGangs, reloadWeak, reloadDaily, reloadTopics]));

  // The server's list of chapters; while it cannot be read (no line, a slow line), the chapters whose cards this phone keeps.
  const bank = useBank(), subjects: CatalogSubject[] | undefined = cat.data?.subjects || (bank.ready ? bank.subjects : undefined);
  const available = cardCount(picks, subjects);
  const chosen = useCardCount(), size = subjects ? fitCount(chosen, available) : 0;
  const can = !!uid;
  const play = (mode: "random" | "ai" | "solo", on: Pick[] = picks) => {
    const p = encodePicks(on), n = String(fitCount(getCardCount(), cardCount(on, subjects)));
    router.push(mode === "solo" ? { pathname: "/rapid/session", params: { exam: WC_EXAM, picks: p, n, r: uuid() } } : go.duel({ mode, exam: WC_EXAM, picks: p, n, r: uuid() }));
  };
  // Nothing is ever picked for the student: a mode tile always opens the picker, with every chapter unticked, and the round starts from there.
  const start = (mode: "ai" | "solo") => { setPending(mode); setSheet("chapters"); };
  // Quick Match starts from the Subjects sheet, right where the subject or chapter is chosen.
  const quickMatch = (next: Pick[]) => play("random", next);
  const challenge = async (body: { pids?: string[]; gang_id?: string }) => {
    setBusy(true); setError("");
    try { const room = await sendChallenge(uid, { ...body, picks, count: size || 30 }); setQuick(null); router.push(go.room(room)); }
    catch (e: any) { setError(e.message); }
    finally { setBusy(false); }
  };
  const ready = rewardsReady(prof.data);
  const weakCards = (weak.data?.items || []).reduce((n, row) => n + (row.remaining || 0), 0);
  const online = (friends.data?.items || []).filter((f) => f.online).length;
  const label = scopeLabel(picks);
  const cupLive = !!inbox?.cup, cupInvites = inbox?.cups?.length || 0;
  // NEET with no chapter opened by the owner yet: an honest card instead of All India Rapid (src/witcircle/NeetQuizSoon.tsx).
  // The same card while the server has not yet heard that NEET is on (a switch reaches every copy within 30 s): its 410
  // ("archived", kept by useCached as its message) is not an error a NEET student should read.
  const gone = (e: unknown) => WC_EXAM === "NEET" && typeof e === "string" && e.includes("archived in this app");
  const neetShut = WC_EXAM === "NEET" && ((!!cat.data && !cat.data.subjects?.length) || gone(cat.error));

  return <View style={styles.flex}>
    <ScrollView testID="rapid-fire-home" showsVerticalScrollIndicator={false} contentContainerStyle={styles.content}
      refreshControl={<RefreshControl refreshing={prof.refreshing} tintColor={arena.aqua} onRefresh={() => { prof.reload(); cat.reload(); friends.reload(); gangs.reload(); weak.reload(); daily.reload(); weakTopics.reload(); }} />}>
      <View style={styles.stage}>
        <GoldTitle size={36} center testID="rf-title">RAPID FIRE</GoldTitle>
        <T testID="rf-tagline" w="heavy" size={14} color={arena.aqua} style={styles.tagline}>Pen down Fight</T>
        <View style={styles.diamondRow}>
          <Sticker testID="rf-daily-quests" icon="chest" label="Quests" badge={ready} delay={600} narrow={narrow} onPress={() => setArenaTab("trophy", "rewards")} />
          <View>
            <PhoenixDiamond width={Math.min(width * 0.52, 240, width - 32 - (narrow ? 136 : 152) - 4)} color={topGem(prof.data?.diamonds)} breathe testID="rf-phoenix" />
            <Twinkles spots={[[14, 18, 16], [86, 24, 13], [50, 6, 11], [24, 78, 10], [80, 74, 12]]} />
          </View>
          <Sticker testID="rf-weak-cards" icon="target" label="Revision cards" badge={weakCards} delay={1900} narrow={narrow} onPress={() => setSheet("weak")} />
        </View>
        {/* Quick Play: a teal key like the first PLAY button. Subjects, chapters and the 30/50/100 cards are chosen on the next screen, and PLAY starts there. */}
        <Ribbon testID="rf-chapter-picker" label="Quick Play" tone="teal" onPress={() => setSheet("chapters")} />
      </View>
      {guest ? null : <GuestMoved />}
      <ErrorBox testID="rf-catalog-error" error={(gone(cat.error) ? undefined : cat.error) || (gone(prof.error) ? undefined : prof.error)} retry={() => { cat.reload(); prof.reload(); }} />

      <View style={styles.tiles}>
        <Tile testID="rf-play-friends" icon="friends" label="Play Friends" sub={guest ? (ARENA_NEET ? "App mein" : "Sign in karke") : online ? `${online} online` : "Gang or friends"} badge={online} delay={300} narrow={narrow} onPress={() => (guest ? setFriendsDoor(true) : router.push(go.challenge()))} />
        <PictureTile testID="rf-duel-ai" label={WC_EXAM === "NEET" ? "PHY CHEM BIO" : "PHY CHEM MATHS"} sub="Revision" disabled={!can} onPress={() => start("ai")} />
        <Tile testID="rf-start-button" icon="bolt" label="Solo Sprint" sub={`${chosen} cards · ${CARD_SECONDS} s`} delay={2300} narrow={narrow} disabled={!can} onPress={() => start("solo")} />
      </View>

      {/* All India Rapid: the big square right below the three mode tiles. The whole card opens today’s 45 PCM cards. */}
      {neetShut ? <NeetQuizSoon /> : <View style={styles.daily}>
        <AllIndiaCard d={daily.data} look={look} size={cardSize} sound onPress={() => router.push(go.daily())} onLongPress={() => router.push(go.dailyStyles())} />
        <Jelly testID="rf-all-india-style" accessibilityLabel={`Card style ${dailyStyleName(look)}. Change style`} onPress={() => router.push(go.dailyStyles())} style={styles.stylePill}>
          <Icon name="palette" size={14} color={arena.gold} />
          <T w="heavy" size={11.5} color={arena.text}>{dailyStyleName(look)}</T>
          <T w="bold" size={11.5} color={arena.aqua}>· Change style ›</T>
        </Jelly>
      </View>}

      <WeakSprintStrip uid={uid} narrow={narrow} />
      <CupNightBanner uid={uid} />
      <ChampionsWall uid={uid} />
      <Jelly testID="rf-knockout" accessibilityLabel={`Knockout Cup. 4, 8 or 16 players${cupLive ? ". Your cup is on" : ""}`} onPress={() => router.push(cupLive ? go.cup(inbox!.cup!) : go.cups())}>
        <Glitter radius={22} inner={styles.cupInner}><LinearGradient colors={["#5A0A14", arena.panel]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.cup}>
          <View pointerEvents="none" style={styles.tileGloss} />
          <Alive kind="breathe"><GameIcon name="trophy" size={narrow ? 48 : 64} /></Alive>
          <View style={styles.flex}>
            <T w="heavy" size={narrow ? 10 : 11} color={arena.aqua} style={styles.kicker} numberOfLines={1}>{cupLive ? "YOUR CUP IS ON" : narrow ? "NEW" : "NEW · KNOCKOUT CUP"}</T>
            <GoldTitle size={narrow ? 18 : 22}>Knockout Cup</GoldTitle>
            <T w="bold" size={narrow ? 10.5 : 11.5} color={arena.muted} numberOfLines={1}>{narrow ? "4 · 8 · 16 players" : "4 · 8 · 16 players · live bracket"}</T>
          </View>
          <View style={[styles.cupGo, narrow && styles.cupGoNarrow]}><T w="heavy" size={13} color={arena.text}>{cupLive ? "OPEN" : "PLAY"}</T></View>
        </LinearGradient></Glitter>
        {cupInvites ? <Badge n={cupInvites} testID="rf-knockout-badge" style={styles.tileBadge} /> : null}
      </Jelly>

      <LiveStrip uid={uid} />
      <BadlaStrip uid={uid} />

      {guest ? null : <>
      <SectionTitle title="Your gang & friends" action="See all" testID="rf-open-gang-tab" onAction={() => setArenaTab("gang")} />
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.people} testID="rf-people-strip">
        <Jelly testID="rf-people-add" accessibilityLabel="Add a friend or start a gang" onPress={() => setArenaTab("gang")} style={styles.person}>
          <View style={styles.add}><T w="heavy" size={28} color={arena.text}>+</T></View>
          <T w="heavy" size={11} color={arena.aqua} numberOfLines={1}>Add</T>
        </Jelly>
        {(gangs.data?.items || []).map((g) => <Jelly key={g.id} testID={`rf-people-gang-${g.id}`} accessibilityLabel={`${g.name} gang, ${g.online} online`} onPress={() => { setError(""); setQuick({ gang: g }); }} style={styles.person}>
          <Emblem id={g.emblem} size={52} />
          <T w="heavy" size={11} color={arena.text} numberOfLines={1}>{g.name}</T>
          <T w="bold" size={10} color={g.online ? arena.online : arena.faint}>{g.online} online</T>
        </Jelly>)}
        {(friends.data?.items || []).map((f) => <Jelly key={f.pid} testID={`rf-people-friend-${f.pid}`} accessibilityLabel={`${f.name}, ${seenText(f)}`} onPress={() => { setError(""); setQuick({ friend: f }); }} style={styles.person}>
          <Face p={f} size={52} />
          <T w="heavy" size={11} color={arena.text} numberOfLines={1}>{f.name}</T>
          <T w="bold" size={10} color={arena.faint}>Lv {f.level}</T>
        </Jelly>)}
        {friends.data && !friends.data.items.length && !gangs.data?.items.length ? <T testID="rf-people-empty" size={12} color={arena.muted} style={styles.peopleEmpty}>No friends yet. Tap + and bring your gang in!</T> : null}
      </ScrollView>
      </>}

      <Jelly testID="rf-vault-strip" accessibilityLabel="Diamond Vault" onPress={() => router.push("/rapid/vault" as any)}>
        <Panel flat style={styles.vault}>
          <T w="heavy" size={12} color={arena.gold} style={styles.vaultTitle}>DIAMOND VAULT</T>
          <GemStrip diamonds={prof.data?.diamonds} size={38} />
        </Panel>
      </Jelly>
      <T testID="rf-practice-note" size={10} color={arena.faint} style={styles.center}>Practice, not exam marks. Coins and diamonds are earned only by playing.</T>
    </ScrollView>

    {/* The picker always opens with nothing ticked (`NONE`); what the student then picks is kept as the lobby's choice for Play Friends, cups and gang wars. */}
    <ScopeSheet visible={sheet === "chapters"} onClose={() => { setSheet(""); setPending(""); }} subjects={subjects || []} value={NONE}
      onDone={(next) => { setScope(next); if (pending) play(pending, next); }} onPlay={uid && !pending ? quickMatch : undefined}
      action={pending === "solo" ? "START SOLO SPRINT" : pending === "ai" ? "PLAY PRACTICE RIVAL" : undefined} hint={pending ? "Pick your subjects or chapters first" : undefined} />
    <WeakSheet visible={sheet === "weak"} onClose={() => setSheet("")} chapters={weak} topics={weakTopics} />
    <Sheet visible={!!quick} onClose={() => setQuick(null)} testID="rf-quick-sheet">
      {quick?.gang ? <View style={styles.quick}>
        <Emblem id={quick.gang.emblem} size={92} />
        <GoldTitle size={24} center>{quick.gang.name}</GoldTitle>
        <T w="bold" size={13} color={arena.aqua}>{quick.gang.members} members · {quick.gang.online} online</T>
        <RaisedButton testID="rf-quick-challenge-gang" label="CHALLENGE GANG" sub={label} icon="swords" height={60} busy={busy} disabled={quick.gang.members < 2} onPress={() => challenge({ gang_id: quick.gang!.id })} style={styles.stretch} />
        <RaisedButton testID="rf-quick-open-gang" label="Open gang" tone="wine" onPress={() => { const g = quick.gang!; setQuick(null); router.push(go.gang(g.id)); }} style={styles.stretch} />
      </View> : quick?.friend ? <View style={styles.quick}>
        <Face p={quick.friend} size={92} />
        <GoldTitle size={24} center>{quick.friend.name}</GoldTitle>
        <T w="bold" size={13} color={quick.friend.online ? arena.online : arena.muted}>Level {quick.friend.level} · {seenText(quick.friend)}</T>
        <RaisedButton testID="rf-quick-challenge-friend" label="CHALLENGE" sub={label} icon="swords" height={60} busy={busy} onPress={() => challenge({ pids: [quick.friend!.pid] })} style={styles.stretch} />
        <RaisedButton testID="rf-quick-open-profile" label="View profile" tone="wine" onPress={() => { const f = quick.friend!; setQuick(null); router.push(go.player(f.pid)); }} style={styles.stretch} />
      </View> : null}
      <ErrorBox testID="rf-quick-error" error={error} />
    </Sheet>
    <Sheet visible={friendsDoor} onClose={() => setFriendsDoor(false)} testID="rf-guest-friends-sheet">
      <StudentsOnly testID="rf-guest-friends" title="Play Friends" onLeave={() => setFriendsDoor(false)} />
    </Sheet>
  </View>;
}

const styles = StyleSheet.create({
  flex: { flex: 1 }, center: { textAlign: "center" }, stretch: { alignSelf: "stretch" },
  // Room at the bottom for the Phoenix Diamond rising out of the arena bar.
  content: { paddingHorizontal: 16, paddingTop: 6, paddingBottom: 36, gap: 14 },
  stage: { alignItems: "center", gap: 2 }, tagline: { letterSpacing: 3, textTransform: "uppercase" }, kicker: { letterSpacing: 1.5 },
  cupInner: { borderBottomWidth: 4, borderBottomColor: arena.goldDeep },
  cup: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 92, paddingHorizontal: 14, paddingVertical: 10, overflow: "hidden" },
  cupGo: { height: 44, paddingHorizontal: 14, borderRadius: 14, alignItems: "center", justifyContent: "center", backgroundColor: arena.teal, borderWidth: 1.5, borderColor: arena.tealOutline, borderBottomWidth: 4, borderBottomColor: arena.tealDeep },
  cupGoNarrow: { paddingHorizontal: 10 }, stickerNarrow: { width: 68 },
  diamondRow: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", alignSelf: "stretch", marginVertical: 2 },
  sticker: { width: 76, minHeight: 84, alignItems: "center", justifyContent: "center", gap: 2 }, stickerBadge: { position: "absolute", top: 2, right: 6 },
  tiles: { flexDirection: "row", gap: 10 },
  tile: { flex: 1 }, tileInner: { borderBottomWidth: 5, borderBottomColor: arena.panelEdge },
  // The three tiles always stand equally tall: each card fills its tile, the tile as tall as the tallest of the row.
  tileFill: { flexGrow: 1 },
  // The picture is square; it fills the tile's width (at most 132 px, so a tablet stays neat), centred in the row.
  pictureSlot: { flexGrow: 1, alignItems: "center", justifyContent: "center" },
  glow: { position: "absolute", top: 0, left: 0, right: 0, bottom: 0 },
  glowRest: { opacity: 0.6 },
  glowRing: { position: "absolute", backgroundColor: arena.gold },
  tileFace: { flexGrow: 1, alignItems: "center", paddingTop: 10, paddingBottom: 10, paddingHorizontal: 4, gap: 1, overflow: "hidden" },
  tileGloss: { position: "absolute", top: 2, left: 3, right: 3, height: "38%", borderRadius: 18, backgroundColor: arena.goldSoft },
  tileBadge: { position: "absolute", top: -6, right: -4 },
  people: { gap: 6, paddingRight: 8, alignItems: "flex-start" }, person: { width: 76, alignItems: "center", gap: 2, minHeight: 84 }, peopleEmpty: { alignSelf: "center", maxWidth: 220, marginLeft: 6 },
  add: { width: 52, height: 52, borderRadius: 26, alignItems: "center", justifyContent: "center", backgroundColor: arena.teal, borderWidth: 2, borderColor: arena.tealOutline, borderBottomWidth: 5, borderBottomColor: arena.tealDeep },
  vault: { padding: 12, gap: 8 }, vaultTitle: { letterSpacing: 2, textAlign: "center" },
  quick: { alignItems: "center", gap: 10 },
  daily: { gap: 8 },
  stylePill: { flexDirection: "row", alignItems: "center", alignSelf: "center", gap: 5, minHeight: 44, paddingHorizontal: 14, borderRadius: 18, backgroundColor: arena.scrim, borderWidth: 1, borderColor: arena.rim },
});
