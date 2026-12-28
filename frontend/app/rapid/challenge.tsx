// Play Friends (Phase 24, REQ-607): the reference app's friend-challenge screen on Wit Cards' rooms, gangs and duel codes.
import { useRoundActive } from "@/src/trial/trial";
import React, { useState } from "react";
import { ActivityIndicator, StyleSheet, View } from "react-native";
import { useLocalSearchParams, useRouter } from "expo-router";
import { rf , uuid } from "@/src/jl/api/client";
import { useAuth } from "@/src/jl/auth";
import { useCached } from "@/src/jl/useCached";
import { Icon, T } from "@/src/jl/components/ui";
import { arena , PaletteContext, rapidColors } from "@/src/jl/theme";
import { Emblem } from "@/src/jl/rapid/Art";
import { Panel, RaisedButton, Ribbon, SectionTitle } from "@/src/jl/rapid/arena";
import { Jelly } from "@/src/jl/rapid/juice";
import { Check, InnerScreen, Note, PersonRow } from "@/src/jl/rapid/parts";
import { ErrorBox } from "@/src/jl/rapid/ui";
import { ScreenMotion } from "@/src/jl/motion";
import { EXAM } from "@/src/jl/exam";
import { ScopeSheet } from "@/src/jl/rapid/ScopeSheet";
import { encodePicks, scopeLabel, scopeSubjects, setScope, subjectsOf, useCardCount, useScope } from "@/src/jl/rapid/scope";
import { go, seenText, sendChallenge, setArenaTab, useFriends, useGangs } from "@/src/jl/rapid/social";

const MAX_FRIENDS = 4;

/** Play Friends: share a match link on WhatsApp (anyone can join and becomes your friend), or pick one gang or up to 4 friends. */
function Challenge() {
  const params = useLocalSearchParams<{ pid?: string; gang?: string }>();
  const router = useRouter(), uid = useAuth().user?.id || "";
  const friends = useFriends(uid), gangs = useGangs(uid);
  const cat = useCached<any>(`rf.catalog.${EXAM()}.wc`, () => rf(`/catalog?exam=${EXAM()}`, uid));
  const picks = useScope();
  const [picked, setPicked] = useState<string[]>(params.pid ? [params.pid] : []);
  const [gang, setGang] = useState(params.gang || "");
  const [sheet, setSheet] = useState(false), [busy, setBusy] = useState<"" | "send" | "link">(""), [error, setError] = useState("");
  const myFriends = friends.data?.items || [], myGangs = gangs.data?.items || [];

  const toggle = (pid: string) => { setGang(""); setPicked((now) => (now.includes(pid) ? now.filter((x) => x !== pid) : now.length < MAX_FRIENDS ? [...now, pid] : now)); };
  // Wit Cards: friends are challenged into a Match Room; a gang plays its Gang War from the gang's page; anyone else
  // gets a duel code to share on WhatsApp (the reference's open match link is not part of Wit Cards' rules).
  const send = async (code: boolean) => {
    if (code) { router.push(go.duel({ kind: "code", exam: EXAM(), picks: encodePicks(picks), n: String(count), r: uuid() })); return; }
    if (gang) { router.push(go.gang(gang)); return; }
    setBusy("send"); setError("");
    try { router.replace(go.room(await sendChallenge(uid, { pids: picked, picks }))); }
    catch (e: any) { setError(e.message); setBusy(""); }
  };
  const label = scopeLabel(picks), count = useCardCount();

  return <InnerScreen testID="challenge-screen" title="Play Friends" sub="A duel code, one gang, or up to 4 friends"
    footer={<><ErrorBox testID="challenge-error" error={error} />
      <RaisedButton testID="challenge-send" icon="swords" height={62} streak busy={busy === "send"} disabled={(!gang && !picked.length) || !!busy}
        label={gang ? "CHALLENGE GANG" : picked.length > 1 ? `CHALLENGE ${picked.length} FRIENDS` : "SEND CHALLENGE"} sub={label} onPress={() => (picks.length ? send(false) : setSheet(true))} /></>}>
    <Ribbon testID="challenge-chapter" label={label} sub={picks.length ? `${scopeSubjects(picks)} · ${count} cards · tap to change` : "Tap to pick subjects"} onPress={() => setSheet(true)} />

    <Panel gold testID="challenge-link" style={styles.link}>
      <View style={styles.linkTop}>
        <View style={styles.wa}><Icon name="whatsapp" size={26} color={arena.text} /></View>
        <View style={styles.flex}>
          <T w="heavy" size={15} color={arena.gold}>Share a duel code</T>
          <T w="bold" size={12} color={arena.text}>Send your code on WhatsApp. A friend who enters it in Rapid Fire plays you 1 v 1.</T>
        </View>
      </View>
      <RaisedButton testID="challenge-share-link" glyph="whatsapp" height={54} label="SHARE DUEL CODE" busy={busy === "link"} disabled={!!busy}
        sub="Valid for 30 minutes · 1 v 1" onPress={() => (picks.length ? send(true) : setSheet(true))} />
    </Panel>

    {myGangs.length ? <SectionTitle title="Your gangs" /> : null}
    {myGangs.map((g) => {
      const on = gang === g.id;
      return <Jelly key={g.id} testID={`challenge-gang-${g.id}`} accessibilityLabel={`${g.name}, ${g.members} members`} accessibilityState={{ selected: on }} disabled={g.members < 2}
        onPress={() => { setPicked([]); setGang(on ? "" : g.id); }} style={[styles.gang, on && styles.on]}>
        <Emblem id={g.emblem} size={48} />
        <View style={styles.flex}>
          <T w="heavy" size={15} color={arena.text} numberOfLines={1}>{g.name}</T>
          <T w="bold" size={12} color={g.online ? arena.online : arena.muted}>{g.members < 2 ? "Add members first" : `${g.members} members · ${g.online} online`}</T>
        </View>
        <Check on={on} />
      </Jelly>;
    })}

    <SectionTitle title={`Friends${picked.length ? ` (${picked.length}/${MAX_FRIENDS})` : ""}`} />
    {!friends.data && friends.loading ? <ActivityIndicator color={arena.aqua} /> : null}
    {myFriends.map((f) => <PersonRow key={f.pid} testID={`challenge-friend-${f.pid}`} p={f} sub={`Level ${f.level} · ${seenText(f)}`} selected={picked.includes(f.pid)} onPress={() => toggle(f.pid)} right={<Check on={picked.includes(f.pid)} />} />)}
    {friends.data && !myFriends.length ? <>
      <Note testID="challenge-empty">No friends yet? Share a duel code above, or add friends with a Friend Code in Gang.</Note>
      <RaisedButton testID="challenge-find-friends" label="Find friends" icon="friends" onPress={() => { setArenaTab("gang"); router.navigate("/(tabs)/quiz"); }} />
    </> : null}
    <ErrorBox testID="challenge-load-error" error={friends.error || gangs.error} retry={() => { friends.reload(); gangs.reload(); }} />

    <ScopeSheet visible={sheet} onClose={() => setSheet(false)} subjects={subjectsOf(cat.data) || []} value={picks} onDone={setScope} />
  </InnerScreen>;
}

const styles = StyleSheet.create({
  flex: { flex: 1, minWidth: 0 },
  link: { padding: 12, gap: 10 }, linkTop: { flexDirection: "row", alignItems: "center", gap: 12 },
  wa: { width: 44, height: 44, borderRadius: 22, alignItems: "center", justifyContent: "center", backgroundColor: arena.teal, borderWidth: 1.5, borderColor: arena.tealOutline },
  gang: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 68, paddingHorizontal: 12, paddingVertical: 8, borderRadius: 18, backgroundColor: arena.panel, borderWidth: 1.5, borderColor: arena.rim },
  on: { borderColor: arena.tealHi, backgroundColor: arena.panelHi },
});

export default function ChallengeRoute() {
  useRoundActive(true); // 120b (iteration 106): a live round screen holds the trial gate (10 s grace after leaving)
  return <ScreenMotion><PaletteContext.Provider value={rapidColors}><Challenge /></PaletteContext.Provider></ScreenMotion>;
}
