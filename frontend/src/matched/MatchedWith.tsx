// Under one of our questions in a Matched paper (the test player, and the solutions after it): the JEE Main question it
// matched, without options. Drawn on every phone for a Matched paper: one the website marks as such (test_kind
// "matched"), one this phone has seen named by a Matched shift (./api.ts keeps their ids), or one in Matched's public
// list (read once per run of the app). Any other paper shows nothing.
import React, { useEffect, useMemo, useState } from "react";
import { View } from "react-native";
import { useCached } from "@/src/useCached";
import { colors } from "@/src/theme";
import { MatchedShift, getPaper, inMatchedList, isMatchedPaper, shortDay, yearOf } from "./api";
import { QuestionBlock } from "./QuestionBlock";
import { BOX, SideHead, cardStyles } from "./parts";

/** `paper` = the paper's id on the website (the attempt's set_id), `kind` = its test_kind as the website sent it,
 *  `qid` = the question on screen, `open` = the JEE question's own answer and solution are shown too (after the paper is
 *  submitted). */
export function MatchedWith({ paper, kind, qid, width, open = false }: { paper?: string | null; kind?: string | null; qid: string; width: number; open?: boolean }) {
  const [known, setKnown] = useState(false);
  useEffect(() => {
    let live = true;
    setKnown(false);
    if (paper && kind === "matched") setKnown(true);
    else if (paper) void isMatchedPaper(paper).then(async yes => { const ok = yes || await inMatchedList(paper); if (live) setKnown(ok); });
    return () => { live = false; };
  }, [paper, kind]);
  // Kept in memory while the app is open: one read for the whole paper.
  const d = useCached<MatchedShift>(known && paper ? `matched.paper.${paper}` : null, getPaper(paper || ""), false).data;
  const hit = useMemo(() => d?.items.find(it => it.ours.some(o => o.qid === qid)), [d, qid]);
  if (!d || !hit) return null;
  // A mock mixes shifts: each of its questions says its own day and shift.
  const day = hit.day || d.day, shift = hit.shift || d.shift;
  return <View testID="matched-with" style={[cardStyles.panel, cardStyles.jee]}>
    <SideHead label={`JEE MAIN ${yearOf(day)} MEIN AAYA`} tint={colors.custom_flame} detail={`${shortDay(day)} · Shift ${shift}${hit.n ? ` · Q${hit.n}` : ""}`} testID="matched-with-where" />
    <QuestionBlock key={qid} side={hit.jee} width={Math.max(1, width - 2 * BOX)} testID="matched-with-jee" open={open} paper={colors.custom_flameSoft} />
  </View>;
}
