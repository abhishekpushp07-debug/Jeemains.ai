// Witcircle: the owner's switches as this phone has them (GET /api/app/switches "witcircle", backend/witcircle.py), and
// the exam the app is shown in. Until the answer arrives, and whenever it cannot be read, everything new is off: JEE,
// today's app. Safe mode wins over every other switch.
import { useSyncExternalStore } from "react";
import { appSwitches, onAppSwitches } from "@/src/api/client";
import { ARENA } from "@/src/arenaMode";
import { type Exam, useStudentType } from "./type";

// neet: NEET can be chosen and shown. choose: the first-open question, Home's exam chip, Account → "Meri taiyari".
// confirm: an existing student without a type is asked their class once on Home.
// brand: the Witcircle name and placeholder mark (./WitcircleMark.tsx).
export type WcSwitches = { safe: boolean; neet: boolean; choose: boolean; confirm: boolean; brand: boolean };

export function wcSwitchesOf(all: Record<string, unknown> | null): WcSwitches {
  const w = (all?.witcircle ?? null) as Partial<WcSwitches> | null;
  // The browser arena (/api/arena) is jeelive.ai's own Rapid Fire: always today's JEELIVE, whatever the switches say.
  const safe = ARENA || w?.safe === true;
  return { safe, neet: !safe && w?.neet === true, choose: !safe && w?.choose === true, confirm: !safe && w?.confirm === true, brand: !safe && w?.brand === true };
}

const useAll = () => useSyncExternalStore(onAppSwitches, appSwitches, appSwitches);
export const useWcSwitches = () => wcSwitchesOf(useAll());

/** The exam this phone shows: the student's NEET only while the owner has NEET on and safe mode off; else JEE. */
export function useExam(): Exam {
  const s = useWcSwitches();
  return useStudentType()?.exam === "NEET" && s.neet ? "NEET" : "JEE";
}
