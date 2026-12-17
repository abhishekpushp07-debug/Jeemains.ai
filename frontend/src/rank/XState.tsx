// NEET: the home state (domicile) picker and, for a state whose seats fill on its own merit list (Kerala, Tamil Nadu,
// Telangana, Jharkhand, J&K), that state rank's box. Looks like the JEE tools' college chooser and uses the same sheet.
// (Kept free of TargetMarks.tsx so the tools' files do not import each other in a ring.)
import React, { useMemo, useState } from "react";
import { StyleSheet } from "react-native";
import { Press, T } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { rankColors as colors, radius, space } from "@/src/theme";
import { useAccent } from "./accent";
import { CollegeSearch } from "./CollegeSearch";
import { NumberField } from "./controls";
import { ownList, XMeta, XProfile } from "./xApi";

const NONE = "-"; // the sheet's "no home state" row (picking the chosen state again keeps it)

export function StatePick({ m, p, set, prefix }: { m: XMeta; p: XProfile; set: (x: Partial<XProfile>) => void; prefix: string }) {
  const a = useAccent();
  const [open, setOpen] = useState(false);
  const options = useMemo(() => [
    ...(p.homeState ? [{ key: NONE, title: "Home state hatao", sub: "Sirf MCC (All India) seats dikhengi", find: "none" }] : []),
    ...(m.states ?? []).map(s => ({
      key: s.name, title: s.name, find: s.list,
      sub: s.seats ? `${s.seats} state seats · ${s.list === "AIR" ? "NEET AIR se" : `${s.list} se`}` : "State seats abhi nahi: MCC ki seats dikhengi",
    })),
  ], [m, p.homeState]);
  const label = p.homeState || "Home state (domicile) chuno";
  return <>
    <Press testID={`${prefix}-state`} onPress={() => setOpen(true)} scaleTo={0.99} style={[st.chooser, a && { borderColor: a.line }]}
      accessibilityRole="button" accessibilityLabel={p.homeState ? `Home state ${p.homeState}. Badlo` : label}>
      <Glyph name="home-variant-outline" size={20} color={a ? a.text : colors.custom_rankSilver} stroke={1.5} />
      <T w="bold" size={15} color={p.homeState ? colors.onSurface : colors.custom_softText} numberOfLines={2} style={{ flex: 1 }}>{label}</T>
      <Glyph name="chevron-down" size={16} color={a ? a.text : colors.muted} />
    </Press>
    <CollegeSearch visible={open} title="Home state (domicile)" options={options} picked={new Set(p.homeState ? [p.homeState] : [])}
      hint="State ka naam likho" none="Koi state nahi mila." testID={`${prefix}-state-sheet`}
      onPick={k => set(k === NONE ? { homeState: "", stateRank: "" } : { homeState: k, stateRank: k === p.homeState ? p.stateRank : "" })}
      onClose={() => setOpen(false)} />
  </>;
}

/** The home state's own merit rank, when its seats fill on one. */
export function StateRankField({ m, p, set, prefix, onSubmit }: { m: XMeta; p: XProfile; set: (x: Partial<XProfile>) => void; prefix: string; onSubmit?: () => void }) {
  const own = ownList(m, p);
  if (!own) return null;
  return <NumberField testID={`${prefix}-state-rank`} label={own.ask ?? own.list} value={p.stateRank} onChange={v => set({ stateRank: v })}
    placeholder="state merit list se" max={6} onSubmit={onSubmit} />;
}

const st = StyleSheet.create({
  chooser: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 52, paddingHorizontal: space.md, borderRadius: radius.pill,
    borderWidth: 1, borderColor: colors.custom_rankSilverLine, backgroundColor: colors.custom_cardRaised },
});
