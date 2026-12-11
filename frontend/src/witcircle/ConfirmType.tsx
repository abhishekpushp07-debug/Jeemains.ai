// Witcircle part 2: an existing student (signed in before Witcircle, so no type yet) is asked their class once, on Home.
// They start as JEE, today's app; jeelive.ai's profile has no class, so it is asked. Only after this phone has read the
// account's type (./sync.ts): a choice made on their other phone is never asked again. "Baad mein" asks again next time
// the app opens; nothing changes until they choose. Shown only while the owner has "confirm" on.
import React, { useState } from "react";
import { StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import { useAuth } from "@/src/auth";
import { T } from "@/src/components/ui";
import { DSheet, ListRow, Pill } from "@/src/components/design";
import { ARENA } from "@/src/arenaMode";
import { useGuestMode } from "@/src/guestMode";
import { colors, space } from "@/src/theme";
import { useWcSwitches } from "./exam";
import { useTypeSynced, syncType } from "./sync";
import { CLASSES, chooseType, type Klass, useStudentType } from "./type";
import { CLASS_WORDS, targetYear } from "./words";

const ICON = { "11": "school-outline", "12": "book-open-variant", dropper: "calendar-clock" } as const;

export function ConfirmType() {
  const router = useRouter();
  const { user } = useAuth();
  const guest = useGuestMode();
  const sw = useWcSwitches();
  const t = useStudentType();
  const synced = useTypeSynced();
  const [later, setLater] = useState(false);
  const uid = user?.id ?? "";
  const show = !ARENA && !guest && sw.confirm && !!uid && synced === uid && !t && !later;

  const pick = (cls: Klass) => { chooseType("JEE", cls); void syncType(uid); };
  return (
    <DSheet visible={show} onClose={() => setLater(true)} title="Tumhari taiyari" testID="wc-confirm" closeTestID="wc-confirm-later">
      <View style={st.body}>
        <T size={14} color={colors.muted}>Tum JEE ki taiyari karte aaye ho. Kaunsi class mein ho? Isse tumhara quiz aur rank sahi banega.</T>
        <View style={st.rows}>
          {CLASSES.map(c => <ListRow key={c} testID={`wc-confirm-${c}`} icon={ICON[c]} label={`JEE · ${CLASS_WORDS[c]}`} sub={`JEE ${targetYear(c)} ki taiyari`} onPress={() => pick(c)} />)}
        </View>
        {sw.neet ? <Pill testID="wc-confirm-neet" label="NEET ki taiyari? Badlo" kind="light" onPress={() => { setLater(true); router.push({ pathname: "/choose", params: { edit: "1" } }); }} /> : null}
        <Pill testID="wc-confirm-skip" label="Baad mein" kind="light" onPress={() => setLater(true)} />
      </View>
    </DSheet>
  );
}

const st = StyleSheet.create({ body: { gap: space.lg, paddingBottom: space.sm }, rows: { gap: space.sm } });
