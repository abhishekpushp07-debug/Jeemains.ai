// The Rank Card of a shift paper (JEE Main · 2027 Jan / Apr Attempt), in Analysis: the All India rank in this mock and
// out of how many, the top percentage, the ranked score, the day and shift, memory based or NTA official. On the whole
// paper (75 questions, 300 marks) also the expected JEE Main percentile and rank from the Rank tab's own predictor (2026
// data, a normal paper, the category saved in "Meri details"). A part paper shows the mock rank only. In the Rank tab's
// card family (src/rank/MetalCard.tsx), sent to WhatsApp as a photo (src/shareCard.ts).
// Which shift a paper belongs to is told by our server (GET /api/shift/paper/<set id>); a paper it does not know gets no card.
import React, { useEffect, useMemo, useRef, useState } from "react";
import { View } from "react-native";
import { useRouter } from "expo-router";
import { ApiError, BACKEND } from "@/src/api/client";
import { nameOf, useAuth } from "@/src/auth";
import { useCached } from "@/src/useCached";
import { useBoard } from "@/src/analysis/Leaderboard";
import { RANK_NOTE } from "@/src/analysis/format";
import { Pill } from "@/src/components/design";
import { T } from "@/src/components/ui";
import { CardRef, shareCard } from "@/src/shareCard";
import { useShareLink } from "@/src/mission/stats";
import { estimate, fmtPct, fmtRange, JeeEstimate } from "@/src/rank/api";
import { useRankProfile } from "@/src/rank/profile";
import { CardButtons, Eyebrow, Hairline, MetalCard, SerifBig, Small } from "@/src/rank/MetalCard";
import { colors, rankColors, space } from "@/src/theme";
import { count, marks } from "./api";

type PaperLook = { found: false } | {
  found: true; shift: string; day: string; n: number; time: string; label: string; count: number; of: number | null;
  maximum: number; complete: boolean; expected_rank: boolean;
};

const getPaper = (setId: string) => async (signal: AbortSignal): Promise<PaperLook> => {
  let res: Response;
  try {
    res = await fetch(`${BACKEND}/api/shift/paper/${encodeURIComponent(setId)}`, { signal, headers: { Accept: "application/json" } });
  } catch (e: any) {
    if (e?.name === "AbortError") throw e;
    throw new ApiError("Connection interrupted.", 0);
  }
  if (res.status === 404) return { found: false };
  if (!res.ok) throw new ApiError("Not loaded.", res.status);
  const d = await res.json().catch(() => null);
  const ok = d && /^\d{4}-\d{2}-\d{2}-s[1-9]$/.test(d.shift) && typeof d.day === "string" && Number.isInteger(d.n) && typeof d.label === "string"
    && Number.isInteger(d.count) && d.count > 0 && Number.isFinite(d.maximum) && d.maximum > 0;
  return ok ? { found: true, shift: d.shift, day: d.day.slice(0, 16), n: d.n, time: typeof d.time === "string" ? d.time.slice(0, 30) : "",
    label: d.label.slice(0, 20), count: d.count, of: Number.isInteger(d.of) ? d.of : null, maximum: d.maximum, complete: d.complete === true,
    expected_rank: d.expected_rank === true } : { found: false };
};

/** "Top 2.7%": the share of students at or above this rank, rounded up to a tenth (never 0). */
const topShare = (rank: number, n: number) => `${Math.max(0.1, Math.ceil((rank / n) * 1000) / 10)}%`;

/** Nothing unless our server knows this paper as a shift paper, and this attempt is the paper itself (a "Galtiyan dobara"
 *  retry of only some of its questions is never ranked). */
export function ShiftRankCard({ attemptId, setId, questions, score, maximum }: { attemptId: string; setId: string; questions: number; score: number; maximum: number }) {
  const load = useMemo(() => getPaper(setId), [setId]);
  const info = useCached<PaperLook>(`shift.paper.${setId}`, load).data;
  if (!info || !info.found || questions !== info.count) return null;
  return <Card attemptId={attemptId} info={info} score={score} maximum={maximum} />;
}

function Card({ attemptId, info, score, maximum }: { attemptId: string; info: Extract<PaperLook, { found: true }>; score: number; maximum: number }) {
  const router = useRouter();
  const { user } = useAuth();
  const link = useShareLink();
  const profile = useRankProfile();
  const ref: CardRef = useRef<React.ComponentRef<typeof View>>(null);
  const board = useBoard(attemptId);
  const you = board?.state === "ready" && board.you && Number.isInteger(board.you.rank) && board.you.rank >= 1 && Number.isInteger(board.n) && board.n >= board.you.rank ? board.you : null;
  const n: number = you ? board.n : 0;
  const ranked = you && typeof you.score === "number" ? you.score : score;
  const [est, setEst] = useState<JeeEstimate | null>(null);
  const category = profile.jee.category, pwd = profile.jee.pwd;
  // Before the rank is ready the card shows the score and one line only (the plan); the expected rank comes with it.
  const showExpected = info.expected_rank && !!you;
  useEffect(() => {
    if (!showExpected) return;
    let live = true;
    estimate({ exam: "jee", marks: Math.max(-75, Math.min(300, Math.round(ranked))), level: "normal", category, pwd })
      .then(d => { if (live && d.exam === "jee") setEst(d); }).catch(() => { /* the card stays without the estimate */ });
    return () => { live = false; };
  }, [showExpected, ranked, category, pwd]);
  const r = showExpected ? est?.result : undefined;
  const part = info.of && info.of > info.count ? `${info.count} / ${info.of}` : "";
  const where = `${info.day} · Shift ${info.n}`;
  const wait = board && board.state !== "ready" ? RANK_NOTE[board.state] : "";

  const share = () => shareCard(ref, {
    filename: "JEELIVE-Shift-Rank-Card.png",
    caption: [
      `🎯 Mera JEELIVE.AI Rank Card · JEE Main ${where} (${info.label})`,
      you ? `All India Rank #${count(you.rank)} / ${count(n)} · Top ${topShare(you.rank, n)}` : `Score ${marks(ranked)} / ${maximum}`,
      ...(you ? [`Score ${marks(ranked)} / ${maximum}`] : []),
      ...(r ? [`Expected JEE Main: ${fmtPct(r.percentile)} percentile · rank ${fmtRange(r.crl)}`] : []),
      "", `Tum bhi yeh shift paper do 👉 ${link}`,
    ].join("\n"),
  });

  return <View testID="shift-rank-card" style={{ gap: space.md }}>
    <MetalCard testID="shift-rank-face" cardRef={ref} badge={info.label.toUpperCase()} foot={<>
      <View style={{ flex: 1, minWidth: 0, gap: 3 }}>
        <Eyebrow>STUDENT</Eyebrow>
        <T testID="shift-rank-name" w="semibold" size={14} color={rankColors.custom_rankSilver} numberOfLines={1}>{nameOf(user)}</T>
      </View>
      <View style={{ flex: 1, minWidth: 0, gap: 3 }}>
        <Eyebrow>{`JEE MAIN · SHIFT ${info.n}`}</Eyebrow>
        <T testID="shift-rank-when" size={12.5} color={rankColors.custom_rankSilverMuted} numberOfLines={2}>{info.day}{info.time ? ` · ${info.time.replace(/ /g, "\u00a0")}` : ""}</T>
      </View>
    </>}>
      <View style={{ gap: 2 }}>
        <Eyebrow>{you ? "ALL INDIA RANK · IS MOCK MEIN" : "SCORE · IS MOCK MEIN"}</Eyebrow>
        <SerifBig testID="shift-rank-big">{you ? `#${count(you.rank)}` : `${marks(ranked)} / ${maximum}`}</SerifBig>
      </View>
      <Hairline testID="shift-rank-line" label={you ? `TOP ${topShare(you.rank, n)} · ${count(n)} ${n === 1 ? "STUDENT" : "STUDENTS"}` : (wait || "All India rank thodi der mein").toUpperCase()} />
      <View style={{ flexDirection: "row", flexWrap: "wrap", gap: space.md }}>
        {you ? <Small testID="shift-rank-score" label="Score" value={`${marks(ranked)} / ${maximum}`} /> : null}
        <Small testID="shift-rank-paper" label={part ? "Part paper" : "Paper"} value={part ? `${part} sawaal` : `${info.count} sawaal`} />
      </View>
      {r ? <>
        <Hairline testID="shift-rank-expected" label="EXPECTED JEE MAIN · 2026 DATA" />
        <View style={{ flexDirection: "row", flexWrap: "wrap", gap: space.md }}>
          <Small testID="shift-rank-pct" label="Percentile" value={fmtPct(r.percentile)} />
          <Small testID="shift-rank-crl" label="Rank (CRL)" value={fmtRange(r.crl)} />
        </View>
      </> : null}
    </MetalCard>
    {/* The notes sit on the result's light page, so they take its own colours (not the Rank tab's dark ones). */}
    <View testID="shift-rank-notes" style={{ gap: 4 }}>
      {[
        "Rank sirf pehle attempt ka banta hai; re-attempt se nahi badalta.",
        part && "Part paper: is par sirf is mock ka rank. Expected JEE Main rank poore paper par aata hai.",
        r && "Expected rank 2026 ke data par, normal paper aur Meri details ki category se. Guarantee nahi.",
      ].filter(Boolean).map(n => <T key={n as string} size={12} color={colors.custom_eyebrow}>{n}</T>)}
    </View>
    <CardButtons prefix="shift-rank" onShare={share} />
    {r ? <Pill testID="shift-rank-colleges" size="sm" kind="outline" icon="school-outline" label="College predictor"
      onPress={() => router.push({ pathname: "/(tabs)/rank", params: { tool: "college", at: String(Date.now()) } })} /> : null}
  </View>;
}
