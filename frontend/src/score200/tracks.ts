// Score 200 (Home's old BITSAT tile): two target mock tracks for JEE Main, each with its own 24 fixed mocks, taken in
// order (Mock 1 … Mock 24). Every mock is a full JEE Main paper: per subject 20 MCQ + 5 numerical (75 questions),
// 3 hours, +4 / −1, no rank, counted in the Dream College meter. The owner gives the website 1,800 questions a track;
// the website makes the 24 papers. This file only holds what the screens show.
import { colors } from "@/src/theme";

export type TrackId = "wingfire" | "bloodline";
/** night → deep → mid → bright: the track's dark-to-bright ramp; gold: its highlight; light: the silk's gloss. */
export type Look = { night: string; deep: string; mid: string; bright: string; gold: string; light: string; glow: string; line: string; action: string; onAction: string };
/** action = the fill of the card's arrow and the "Make my paper" button; onAction = the ink on it and on Start. */
export type Track = {
  id: TrackId; name: string; caps: string; title: string; tag: string; target: number; correct: number; promise: string;
  noteTab: string; noteTitle: string; note: string; motif: "wing" | "blade"; look: Look;
};

export const MOCKS = 24;
export const MOCK_META = "75 Qs · 3 hrs";

export const TRACKS: Record<TrackId, Track> = {
  wingfire: {
    id: "wingfire", name: "WingFire", caps: "WINGFIRE", title: "WingFire.", tag: "Fly to 200", target: 200, correct: 50, promise: "Built for 50+ correct",
    noteTab: "— Why WingFire", noteTitle: "Only the questions that matter.",
    note: "High-frequency questions, picked with precision for a 200+ score. Every mock is precisely designed to get you at least 50 correct.",
    motif: "wing",
    look: { night: colors.custom_wfNight, deep: colors.custom_wfDeep, mid: colors.custom_wfMid, bright: colors.custom_wfBright, gold: colors.custom_wfGold,
      light: colors.custom_wfLight, glow: colors.custom_wfGlow, line: colors.custom_wfLine, action: colors.custom_wfGold, onAction: colors.custom_wfInk },
  },
  bloodline: {
    id: "bloodline", name: "Bloodline", caps: "BLOODLINE", title: "Bloodline.", tag: "Push to 160", target: 160, correct: 40, promise: "Built for 40+ correct",
    noteTab: "— Why Bloodline", noteTitle: "Lock in the scoring questions.",
    note: "For students who want the questions that score: easier-to-crack question types and the concepts JEE repeats again and again. Every mock is precisely designed to get you at least 40 correct.",
    motif: "blade",
    look: { night: colors.custom_blNight, deep: colors.custom_blDeep, mid: colors.custom_blMid, bright: colors.custom_blBright, gold: colors.custom_blLight,
      light: colors.custom_blLight, glow: colors.custom_blGlow, line: colors.custom_blLine, action: colors.custom_blBright, onAction: colors.custom_s2Ink },
  },
};

export const TRACK_ORDER: TrackId[] = ["wingfire", "bloodline"];
/** The six design phases of both banks, four mocks each (Mocks 01-04 … 21-24), shown as the mocks' group names. */
export const PHASES = ["Accuracy baseline", "Fluency", "Route recognition", "Timed selection", "Mixed transfer", "Readiness check"];
export const PER_PHASE = 4;
export const isTrack = (s?: string): s is TrackId => s === "wingfire" || s === "bloodline";
