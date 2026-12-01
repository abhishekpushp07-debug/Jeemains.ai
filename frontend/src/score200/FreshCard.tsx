// Weightage Precised Mocks (the website's name): the student asks jeelive.ai for a new weightage paper of this track on the recipe of the published mock
// they pick (the same chapters, five-point difficulty mix, figures and routes; questions they have not seen first). The
// website makes and checks it; the app only asks and opens it. Shown only while the website says it can make one; the
// papers asked for before are listed under it and open like every mock.
import React, { useEffect, useRef, useState } from "react";
import { ActivityIndicator, ScrollView, StyleSheet, View } from "react-native";
import { Press, T } from "@/src/components/ui";
import { colors } from "@/src/theme";
import { uuid } from "@/src/api/client";
import { Fresh, makeFresh } from "./data";
import { MockRow } from "./MockRow";
import { MOCKS, MOCK_META, Track } from "./tracks";

const pad = (n: number) => String(n).padStart(2, "0");
const CHIP = 46, GAP = 8, CHIP_STEP = CHIP + GAP;

export function FreshCard({ track, fresh, start, sample, onMade, onOpen }: {
  track: Track; fresh: Fresh[]; start: number; sample: boolean; onMade: (paper: string) => void; onOpen: (f: Fresh) => void;
}) {
  const key = useRef({ ref: 0, id: "" });
  const chips = useRef<React.ElementRef<typeof ScrollView>>(null);
  // The next-up mock's recipe until the student picks one (it follows the list when that refreshes).
  const [mine, setMine] = useState<number | null>(null);
  const ref = mine ?? start;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const L = track.look;
  // The picked chip in view: three chips before it show, so a recipe of Mock 07 … 24 is never off the screen.
  useEffect(() => { chips.current?.scrollTo({ x: Math.max(0, (ref - 3) * CHIP_STEP), animated: false }); }, [ref]);
  const choose = (n: number) => { if (busy || n === ref) return; setError(""); setMine(n); };
  const make = async () => {
    if (busy) return;
    if (sample) { setError("Preview: the website makes the real paper."); return; }
    // The same key for every retry of this one request; another recipe is another request.
    if (key.current.ref !== ref || !key.current.id) key.current = { ref, id: uuid() };
    setBusy(true);
    setError("");
    try {
      const paper = await makeFresh(track.id, key.current.id, ref);
      key.current = { ref: 0, id: "" };
      onMade(paper);
    } catch (e: any) {
      setError(e?.message || "Paper ban nahi paaya. Dobara try karo.");
    } finally {
      setBusy(false);
    }
  };
  return <View testID={`s200-fresh-${track.id}`} style={styles.card}>
    <T w="heavy" size={10} color={L.gold} style={styles.caps}>WEIGHTAGE PRECISED MOCKS</T>
    <T testID={`s200-fresh-${track.id}-title`} w="heavy" size={18} color={colors.custom_s2Ink}>{`Create ${track.name} mock`}</T>
    <T size={13.5} color={colors.custom_s2Muted} style={{ lineHeight: 20 }}>A new 75-question paper on the recipe of the mock you pick: the same chapters, difficulty mix and figures, with the questions you have not seen first.</T>
    <T w="bold" size={10.5} color={colors.custom_s2Faint} style={styles.caps}>RECIPE OF</T>
    <ScrollView ref={chips} horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips}>
      {Array.from({ length: MOCKS }, (_, i) => i + 1).map(n => {
        const on = n === ref;
        return <Press key={n} testID={`s200-fresh-${track.id}-ref-${n}`} onPress={() => choose(n)} disabled={busy} accessibilityLabel={`Recipe of Mock ${n}`}
          accessibilityState={{ selected: on }} style={[styles.chip, on && { backgroundColor: L.action, borderColor: L.action }]}>
          <T w="bold" size={13} color={on ? L.onAction : colors.custom_s2Muted}>{pad(n)}</T>
        </Press>;
      })}
    </ScrollView>
    <Press testID={`s200-fresh-${track.id}-make`} onPress={make} disabled={busy} accessibilityLabel={`Create my mock on Mock ${ref}'s recipe`} style={[styles.button, { backgroundColor: L.action }]}>
      {busy ? <ActivityIndicator color={L.onAction} /> : <T w="bold" size={15} color={L.onAction}>{`Create my mock · Mock ${pad(ref)} recipe`}</T>}
    </Press>
    {error ? <T testID={`s200-fresh-${track.id}-error`} w="semibold" size={13} color={L.light} style={{ lineHeight: 19 }}>{error}</T> : null}
    {fresh.map((f, i) => <MockRow key={f.paper} testID={`s200-fresh-${track.id}-${i}`} m={f} track={track} badge={`W${f.number ?? fresh.length - i}`}
      label={`Weightage Precised Mock #${f.number ?? fresh.length - i}`}
      meta={f.reference ? `Mock ${pad(f.reference)} recipe · 75 Qs` : MOCK_META} onPress={() => onOpen(f)} />)}
  </View>;
}

const styles = StyleSheet.create({
  card: { gap: 10, padding: 18, borderRadius: 22, borderWidth: 1, borderColor: colors.custom_s2GlassLine, backgroundColor: colors.custom_s2Glass },
  caps: { letterSpacing: 2 },
  chips: { gap: GAP, paddingRight: 4 },
  chip: { width: CHIP, height: 44, borderRadius: 12, alignItems: "center", justifyContent: "center", borderWidth: 1, borderColor: colors.custom_s2GlassLine, backgroundColor: colors.custom_s2Glass },
  button: { minHeight: 48, borderRadius: 999, alignItems: "center", justifyContent: "center", paddingHorizontal: 16, marginTop: 2 },
});
