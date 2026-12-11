// Gangs (Phase 16): types, the 8 emblems, and small glass pieces shared by the gang screens.
import { Image } from "expo-image";
import * as Linking from "expo-linking";
import { StyleSheet, View } from "react-native";

import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export const EMBLEMS = ["lion", "eagle", "thunder", "crown", "shield", "dragon", "wolf", "rocket"] as const;
export type Emblem = (typeof EMBLEMS)[number];
const ART: Record<Emblem, number> = {
  lion: require("@/assets/emblems/lion.webp"), eagle: require("@/assets/emblems/eagle.webp"), thunder: require("@/assets/emblems/thunder.webp"),
  crown: require("@/assets/emblems/crown.webp"), shield: require("@/assets/emblems/shield.webp"), dragon: require("@/assets/emblems/dragon.webp"),
  wolf: require("@/assets/emblems/wolf.webp"), rocket: require("@/assets/emblems/rocket.webp"),
};
export const EMBLEM_NAME: Record<Emblem, string> = { lion: "Lion", eagle: "Eagle", thunder: "Thunder", crown: "Crown", shield: "Shield", dragon: "Dragon", wolf: "Wolf", rocket: "Rocket" };

export type Record3 = { wins: number; losses: number; ties: number };
export type GangItem = Record3 & { id: string; name: string; emblem: Emblem; kind: "gang" | "batch"; members: number; leader?: boolean; online?: number };
export type GangMember = { pid: string; name: string; level: number; online: boolean; leader: boolean; you: boolean };
export type GangDetail = { member: true; id: string; name: string; emblem: Emblem; kind: "gang" | "batch"; is_leader: boolean; max: number; members: GangMember[]; online: number;
  record: Record3; invite_code: string; board: { pid: string; name: string; you: boolean; wins: number; played: number }[];
  recent: { id: string; label: string; rival: string; emblem: Emblem; us: number; them: number; result: "won" | "lost" | "tie"; finished_at: string }[] };
export type GangPreview = { member: false; id: string; name: string; emblem: Emblem; kind: "gang" | "batch"; size: number; max: number; leader: string; record: Record3 };

export const inviteLink = (g: { id: string; invite_code: string }) => Linking.createURL("/rapid/join-gang", { queryParams: { g: g.id, c: g.invite_code } });
export const inviteText = (g: GangDetail) => `Join my gang "${g.name}" on Wit Cards Rapid Fire! Open this link in the Wit Cards app: ${inviteLink(g)} · Gang code ${g.id}`;

export function EmblemBadge({ emblem, size = 44, testID }: { emblem: Emblem; size?: number; testID?: string }) {
  const { colors } = useTheme();
  return (
    <View testID={testID} style={[styles.badge, { width: size, height: size, borderRadius: size * 0.3, backgroundColor: colors.glassTop, borderColor: colors.hairline }]}>
      <Image source={ART[emblem] ?? ART.lion} style={{ width: size * 0.82, height: size * 0.82 }} contentFit="contain" accessibilityLabel={`${EMBLEM_NAME[emblem] ?? "Gang"} emblem`} />
    </View>
  );
}

export function RecordLine({ r, testID }: { r: Record3; testID?: string }) {
  const { colors } = useTheme();
  return (
    <View testID={testID} style={styles.rec}>
      <T variant="label" style={{ color: colors.emerald }}>{r.wins}W</T>
      <T variant="label" style={{ color: colors.ruby }}>{r.losses}L</T>
      <T variant="label" tone="secondary">{r.ties}T</T>
    </View>
  );
}

const styles = StyleSheet.create({
  badge: { alignItems: "center", justifyContent: "center", borderWidth: 1, overflow: "hidden" },
  rec: { flexDirection: "row", gap: 10, alignItems: "center" },
});
