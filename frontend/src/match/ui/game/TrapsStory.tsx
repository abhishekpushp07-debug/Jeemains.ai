// Phase 98b, DEV ONLY (/match/lab-traps, DEV_ROUTES builds): the results screen with a MOCKED round that has a TRAPS row
// and a NOT FINISHED row, built from the chapter's real pack, so "Open card" / star / Report run on the real row kit
// (live content has no seated look-alike traps at the levels the preview reaches). Never shipped: gated on __DEV__.
import { useRouter } from "expo-router";
import { useEffect, useMemo, useState } from "react";
import { ScrollView, StyleSheet } from "react-native";

import { useAccount } from "@/src/account/AccountProvider";
import type { SetDef, Summary } from "@/src/match/engine";
import { loadPack } from "@/src/match/state/api";
import { type CardRef, resolveCards } from "@/src/match/state/cards";
import { WorldScreen } from "@/src/match/ui/World";
import { T } from "@/src/type/Text";
import { ReportSheet, type ReportTile } from "./Learning";
import { CardChooser } from "./Overlays";
import { Results } from "./Results";
import { chapterRoute, srcIdsOf, useRowKit } from "./rowKit";
import type { Result } from "./useMatchGame";

export function TrapsStory({ chapter }: { chapter: string }) {
  const router = useRouter();
  const { token, guestId } = useAccount(), who = useMemo(() => ({ token, guestId }), [token, guestId]);
  const [sets, setSets] = useState<SetDef[] | null>(null), [n, setN] = useState(0), [chooser, setChooser] = useState<CardRef[] | null>(null), [report, setReport] = useState<ReportTile | null>(null);
  useEffect(() => { void loadPack(chapter).then((p) => setSets(p?.sets ?? [])); }, [chapter]);
  const byId = useMemo(() => new Map((sets ?? []).map((s) => [s.set_id, s])), [sets]);
  useEffect(() => { if (sets?.length) void resolveCards(sets.slice(0, 3).flatMap((s) => srcIdsOf(byId, s.set_id))).then(() => setN((x) => x + 1)); }, [sets, byId]);
  const go = (c: CardRef) => { setChooser(null); router.push({ pathname: c.route.pathname, params: c.route.params } as never); };
  const kit = useRowKit(byId, n, (cs) => { if (cs.length > 1 && cs.length <= 3) setChooser(cs); else go(cs[0]); }, setReport, (id) => router.push(chapterRoute(id) as never));
  if (!sets) return <T testID="match-lab-traps-loading">Loading…</T>;
  if (sets.length < 3) return <T testID="match-lab-traps-empty">This chapter has too few sets.</T>;
  const [a, b, u] = sets, f = a.fact_pool[0];
  const sum = { lives: 0, livesUsed: 5, rescued: [], score: 40, moves: 12, level: 31, window: { level: 31, lo: 1, hi: 1, floor: 1, widened: false }, completed: [],
    unfinished: [{ set: u.set_id, anchor: u.anchor.text, absorbed: [], missing: u.fact_pool.slice(0, 2).map((x) => x.fact_id) }],
    traps: [{ fact: f.text, hit: b.anchor.text, belongs: a.anchor.text, correction: `It belongs to ${a.anchor.text}.` }] } as unknown as Summary;
  const r: Result = { summary: sum, practice: false, levels: [], reward: null, revise: false, traps: [{ set: a.set_id, factId: f.fact_id, trapSet: b.set_id }],
    round: { outcome: "failed", stars: 0, score: 40, timeBonus: 0, best: 40, nextLevel: 31, livesLost: 5, leftS: 0, verified: true, client: { score: 40, stars: 0 } } as Result["round"] };
  return (
    <>
      <ScrollView contentContainerStyle={styles.body}>
        <T testID="match-lab-traps-note" variant="caption" tone="secondary">DEV story: a MOCKED round result (traps + not finished) on the real row kit.</T>
        <Results r={r} byId={byId} learned={[]} names={{}} onOpen={() => {}} hasCard={() => false} onCard={() => {}} onNext={() => {}} onAgain={() => {}} onSetup={() => router.back()} reduce kit={kit} />
      </ScrollView>
      {chooser ? <CardChooser cards={chooser} onPick={go} onClose={() => setChooser(null)} /> : null}
      {report ? <ReportSheet tile={report} who={who} onClose={() => setReport(null)} /> : null}
    </>
  );
}
export function TrapsStoryScreen({ chapter }: { chapter: string }) { return <WorldScreen testID="match-lab-traps"><TrapsStory chapter={chapter} /></WorldScreen>; }
const styles = StyleSheet.create({ body: { gap: 12, padding: 12, paddingTop: 40, maxWidth: 640, alignSelf: "center", width: "100%" } });
