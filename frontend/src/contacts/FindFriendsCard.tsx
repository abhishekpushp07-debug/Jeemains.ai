// "Dost dhundo" on the Mission tab (Android and iPhone; src/contacts/contacts.ts says what leaves the phone). First a
// short card; its button opens the whole sheet (what is read, where it goes, who sees it, how to stop) with
// "Haan, contacts do" and "Abhi nahi". Only after that yes does the phone ask for its permission: refused once, the
// sheet offers one more ask; refused again (or "don't ask"), a "Settings kholo" button. Then the contacts go in parts
// with a progress bar, and the card lists the friends already on JEELIVE (Add friend / Challenge), an invite the
// student sends themselves, and "Contacts band karo". Hidden for guests, on the web, and when the owner's switch is off.
import React, { useCallback, useEffect, useRef, useState } from "react";
import { AppState, Linking, Platform, Share, StyleSheet, useWindowDimensions, View } from "react-native";
import { useFocusEffect, useRouter } from "expo-router";
import { Press, T } from "@/src/components/ui";
import { DCard, DSheet, IconCircle, Pill } from "@/src/components/design";
import { colors, space } from "@/src/theme";
import { useAuth } from "@/src/auth";
import { studentId } from "@/src/guestMode";
import { go } from "@/src/rapid/social";
import { INVITE, SHEET } from "./copy";
import { type AccessState, type ContactsState, type Found, type Sent, SUPPORTED, accessState, addFriend, askAccess, readState, recordYes, sendContacts, stopContacts, weekDue } from "./contacts";
import { branded } from "@/src/witcircle/brand";

const SHOWN = 5;
const n = (x: number) => x.toLocaleString("en-IN");
const TRY_LATER = "Abhi nahi ho paaya. Thodi der baad phir try karo.";

export function FindFriendsCard() {
  const { user } = useAuth();
  const uid = studentId(user?.id);
  const router = useRouter();
  const narrow = useWindowDimensions().width < 360; // the friend's second line drops "Rapid Fire:" so the name shows
  const [st, setSt] = useState<ContactsState | null>(null);
  const [sheet, setSheet] = useState(false);
  const [access, setAccess] = useState<AccessState | null>(null);
  const [sending, setSending] = useState<Sent | null>(null);
  const [note, setNote] = useState("");
  const [sheetNote, setSheetNote] = useState("");
  const [all, setAll] = useState(false);
  const [stopping, setStopping] = useState(false);
  const [busy, setBusy] = useState("");
  const flight = useRef(false);

  const load = useCallback(async () => {
    if (!uid) return;
    try { setSt(await readState(uid)); } catch { /* the card keeps what it showed */ }
  }, [uid]);

  const send = useCallback(async (quiet: boolean) => {
    if (!uid || flight.current) return;
    flight.current = true;
    if (!quiet) { setNote(""); setSending({ sent: 0, total: 0, dayFull: false }); }
    try {
      const r = await sendContacts(uid, (p) => { if (!quiet) setSending(p); });
      if (r.dayFull) setNote("Aaj ke 5,000 contacts bhej diye. Baaki agli baar apne aap jaayenge.");
    } catch { if (!quiet) setNote("Contacts nahi bhej paaye. Thodi der baad phir try karo."); }
    finally { flight.current = false; setSending(null); await load(); }
  }, [uid, load]);

  useFocusEffect(useCallback(() => {
    if (!uid || !SUPPORTED) return;
    let live = true;
    (async () => {
      const s = await readState(uid).catch(() => null);
      if (!live || !s) return;
      setSt(s);
      if (!s.consent) return;
      const a = await accessState().catch(() => null);
      if (live) setAccess(a);
      if (s.on && a === "granted" && (await weekDue(uid))) void send(true); // the weekly send: new and changed contacts only
    })();
    return () => { live = false; };
  }, [uid, send]));

  // Back from the phone's Settings: the permission is read again, so "Settings kholo" goes once it is given.
  useEffect(() => {
    if (!uid || !SUPPORTED || !st?.consent) return;
    const sub = AppState.addEventListener("change", (s) => {
      if (s === "active") accessState().then(setAccess).catch(() => {});
    });
    return () => sub.remove();
  }, [uid, st?.consent]);

  const yes = async () => {
    if (!uid) return;
    setBusy("yes"); setSheetNote("");
    try {
      const a = await askAccess();
      setAccess(a);
      if (a !== "granted") return;
      await recordYes(uid);
      setSheet(false);
      setSt((s) => (s ? { ...s, consent: { version: s.version, ts: Date.now() / 1000 } } : s));
      await send(false);
    } catch { setSheetNote(TRY_LATER); }
    finally { setBusy(""); }
  };

  const add = async (f: Found) => {
    if (!uid) return;
    setBusy(f.pid); setNote("");
    try { await addFriend(uid, f.pid); await load(); } catch (e: any) { setNote(e?.message || TRY_LATER); }
    finally { setBusy(""); }
  };

  const stop = async () => {
    if (!uid) return;
    setBusy("stop");
    try { await stopContacts(uid); setStopping(false); setAccess(null); setNote(""); await load(); } catch { setNote(TRY_LATER); setStopping(false); }
    finally { setBusy(""); }
  };

  const settings = () => { if (Platform.OS !== "web") void Linking.openSettings(); };

  if (!SUPPORTED || !uid || !st || (!st.on && !st.consent)) return null;

  const sheetView = <DSheet visible={sheet} onClose={() => setSheet(false)} title="Dost dhundo" testID="contacts-sheet">
    <T size={14} color={colors.muted} style={{ lineHeight: 20 }}>Aapke contacts mein se kaunse dost pehle se JEELIVE par hain, ye dikhane ke liye:</T>
    {SHEET.map((p) => <View key={p.title} style={styles.point} testID={`contacts-sheet-${p.icon}`}>
      <IconCircle icon={p.icon} color={colors.custom_mBlueMid} bg={colors.custom_royalTint} line={colors.custom_royalTintLine} size={36} />
      <View style={{ flex: 1, gap: 2 }}>
        <T w="heavy" size={14.5}>{p.title}</T>
        <T size={13} color={colors.muted} style={{ lineHeight: 19 }}>{p.body}</T>
      </View>
    </View>)}
    {access === "denied" ? <T testID="contacts-denied" w="semibold" size={13} color={colors.error}>Phone ne ijaazat nahi di. Bina ijaazat ke dost nahi dhoonde ja sakte.</T> : null}
    {access === "blocked" ? <T testID="contacts-blocked" w="semibold" size={13} color={colors.error}>Ijaazat ab sirf phone ki Settings se di ja sakti hai: Settings mein Contacts on karo, phir yahan wapas aao.</T> : null}
    {sheetNote ? <T testID="contacts-sheet-note" w="semibold" size={13} color={colors.error}>{sheetNote}</T> : null}
    <View style={{ gap: space.sm }}>
      {access === "blocked"
        ? <>
          <Pill testID="contacts-settings" label="Settings kholo" kind="brand" icon="cog-outline" onPress={settings} />
          <Pill testID="contacts-yes" label="Ijaazat de di, aage chalo" kind="outline" busy={busy === "yes"} onPress={yes} />
        </>
        : <Pill testID="contacts-yes" label={access === "denied" ? "Ek baar aur poochho" : "Haan, contacts do"} kind="brand" busy={busy === "yes"} onPress={yes} />}
      <Pill testID="contacts-not-now" label="Abhi nahi" kind="outline" onPress={() => setSheet(false)} />
    </View>
  </DSheet>;

  if (!st.consent) {
    return <DCard testID="contacts-card" style={{ gap: space.md }}>
      <View style={styles.head}>
        <IconCircle icon="account-multiple-plus-outline" color={colors.custom_mBlueMid} bg={colors.custom_royalTint} line={colors.custom_royalTintLine} size={44} />
        <View style={{ flex: 1, gap: 2 }}>
          <T w="heavy" size={17}>Dost dhundo</T>
          <T size={13} color={colors.muted} style={{ lineHeight: 19 }}>Dekho kaunse dost pehle se JEELIVE par hain, aur unhe Rapid Fire mein challenge karo.</T>
        </View>
      </View>
      <Pill testID="contacts-start" label="Dost dhundo" kind="brand" icon="account-search-outline" onPress={() => { setSheetNote(""); setSheet(true); }} />
      {sheetView}
    </DCard>;
  }

  const friends = st.friends;
  const shown = all ? friends : friends.slice(0, SHOWN);
  const pct = sending && sending.total ? Math.round((100 * sending.sent) / sending.total) : 0;
  return <DCard testID="contacts-card" style={{ gap: space.md }}>
    <View style={styles.head}>
      <IconCircle icon="account-multiple-check-outline" color={colors.custom_mBlueMid} bg={colors.custom_royalTint} line={colors.custom_royalTintLine} size={44} />
      <View style={{ flex: 1, gap: 2 }}>
        <T testID="contacts-title" w="heavy" size={17}>{friends.length ? `${n(friends.length)} dost JEELIVE par` : "Dost dhundo"}</T>
        <T testID="contacts-sub" size={13} color={colors.muted}>
          {sending ? (sending.total ? `Contacts bhej rahe hain… ${n(sending.sent)}/${n(sending.total)}` : "Contacts padh rahe hain…") : `${n(st.kept)} contacts dekhe gaye`}
        </T>
      </View>
    </View>
    {sending ? <View style={styles.track} testID="contacts-progress" accessibilityRole="progressbar" accessibilityValue={{ min: 0, max: 100, now: pct }}>
      <View style={[styles.fill, { width: `${pct}%` }]} />
    </View> : null}
    {!st.on ? <T testID="contacts-off" size={13} color={colors.muted}>Contacts abhi band hain. Jo dost mile the, wo yahan dikhte rahenge.</T> : null}
    {st.on && access && access !== "granted" && !sending ? <View style={{ gap: space.sm }}>
      <T testID="contacts-need-access" size={13} color={colors.muted}>Naye contacts dekhne ke liye phone ki ijaazat chahiye.</T>
      <Pill testID="contacts-access" size="sm" kind="outline" label={access === "blocked" ? "Settings kholo" : "Ijaazat do"}
        onPress={access === "blocked" ? settings : () => { setSheetNote(""); setSheet(true); }} />
    </View> : null}
    {!sending && !friends.length ? <T testID="contacts-none" size={13.5} color={colors.custom_softText}>Abhi koi contact JEELIVE par nahi mila. Dost ko bulao!</T> : null}
    {shown.length ? <View style={styles.list}>
      {shown.map((f, i) => <View key={f.pid} testID={`contacts-friend-${f.pid}`} style={[styles.row, i > 0 && styles.rowLine]}>
        <View style={{ flex: 1, gap: 1 }}>
          <T w="bold" size={15} numberOfLines={1}>{f.saved_as || f.name}</T>
          <T size={12} color={colors.muted} numberOfLines={1}>{`${narrow ? "" : "Rapid Fire: "}${f.name} · Level ${f.level}${f.online ? " · Online" : ""}`}</T>
        </View>
        {f.friend
          ? <Pill testID={`contacts-challenge-${f.pid}`} size="sm" kind="outline" label="Challenge" icon="sword-cross" onPress={() => router.push(go.challenge({ pid: f.pid }))} />
          : <Pill testID={`contacts-add-${f.pid}`} size="sm" kind="brand" label="Add friend" busy={busy === f.pid} onPress={() => add(f)} />}
      </View>)}
    </View> : null}
    {friends.length > SHOWN ? <Press testID="contacts-more" onPress={() => setAll((a) => !a)} style={styles.link} accessibilityLabel={all ? "Kam dikhao" : "Sab dost dikhao"}>
      <T w="semibold" size={13.5} color={colors.custom_mBlueMid}>{all ? "Kam dikhao" : `Sab ${n(friends.length)} dikhao`}</T>
    </Press> : null}
    {note ? <T testID="contacts-note" w="semibold" size={13} color={colors.custom_softText}>{note}</T> : null}
    <Pill testID="contacts-invite" label="Dost ko bulao" kind="outline" icon="share-variant" onPress={() => { void Share.share({ message: branded(INVITE) }).catch(() => {}); }} />
    <Press testID="contacts-stop" onPress={() => setStopping(true)} style={styles.link} accessibilityLabel="Contacts band karo">
      <T w="semibold" size={13} color={colors.muted}>Contacts band karo</T>
    </Press>
    {sheetView}
    <DSheet visible={stopping} onClose={() => setStopping(false)} title="Contacts band karein?" testID="contacts-stop-sheet">
      <T size={14} color={colors.muted} style={{ lineHeight: 20 }}>Bhejna ruk jaayega aur aapke bheje number aur naam JEELIVE se mita diye jaayenge. Jo dost ban chuke hain, wo dost hi rahenge.</T>
      <Pill testID="contacts-stop-yes" label="Haan, band karo" kind="danger" busy={busy === "stop"} onPress={stop} />
      <Pill testID="contacts-stop-no" label="Rehne do" kind="outline" onPress={() => setStopping(false)} />
    </DSheet>
  </DCard>;
}

const styles = StyleSheet.create({
  head: { flexDirection: "row", alignItems: "center", gap: space.md },
  point: { flexDirection: "row", gap: space.md, alignItems: "flex-start" },
  track: { height: 8, borderRadius: 4, backgroundColor: colors.custom_royalTint, overflow: "hidden" },
  fill: { height: 8, borderRadius: 4, backgroundColor: colors.custom_mBlueMid },
  list: { borderRadius: 16, borderWidth: 1, borderColor: colors.custom_cardLine },
  row: { flexDirection: "row", alignItems: "center", gap: space.sm, paddingHorizontal: space.md, paddingVertical: space.sm, minHeight: 60 },
  rowLine: { borderTopWidth: 1, borderTopColor: colors.custom_barLine },
  link: { minHeight: 44, alignItems: "center", justifyContent: "center" },
});
