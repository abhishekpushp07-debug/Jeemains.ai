// Witcircle (plan/plan.md v4), part 1: the student's type, their exam and class. Kept on this phone the moment it is
// chosen, so it works offline and before sign-in, and on the student's account once they have a Rapid Fire pass
// (./sync.ts, backend/witcircle.py). The newer choice wins, by the time it was made. No type yet = JEE, today's app.
import { useSyncExternalStore } from "react";
import { storage } from "@/src/utils/storage";

export type Exam = "JEE" | "NEET";
export type Klass = "11" | "12" | "dropper";
export type StudentType = { exam: Exam; cls: Klass; at: number };

const KEY = "wc.type.v1";
const EXAMS: Exam[] = ["JEE", "NEET"];
export const CLASSES: Klass[] = ["11", "12", "dropper"];
let current: StudentType | null = null;
let reading: Promise<StudentType | null> | null = null;
const listeners = new Set<() => void>();
const emit = () => listeners.forEach(l => { try { l(); } catch { /* a listener's trouble is its own */ } });

/** A kept or received type, or null when it is not one (a wrong value is never used: the account's, or JEE, is). */
export function validType(v: unknown): StudentType | null {
  const t = v as StudentType | null;
  return t && EXAMS.includes(t.exam) && CLASSES.includes(t.cls) && Number.isFinite(t.at) && t.at > 0 ? { exam: t.exam, cls: t.cls, at: t.at } : null;
}

/** Read once when the app starts (then kept in memory: no screen waits for it). */
export function loadType(): Promise<StudentType | null> {
  return reading ??= storage.getItem<string | null>(KEY, null).then(raw => {
    let kept: StudentType | null = null;
    try { kept = validType(raw ? JSON.parse(raw) : null); } catch { /* not a type: as if none */ }
    if (kept && (!current || kept.at > current.at)) { current = kept; emit(); }
    return current;
  }, () => current);
}

export const studentType = () => current;
/** "neet.11" for the server (X-WC-Type), "" before a type is chosen. */
export const typeCode = () => (current ? `${current.exam.toLowerCase()}.${current.cls}` : "");

/** Takes a type when it is newer than this phone's (a choice made now, or the account's newer one). */
export function adoptType(t: StudentType | null): boolean {
  const ok = validType(t);
  if (!ok || (current && ok.at <= current.at)) return false;
  current = ok;
  void storage.setItem(KEY, JSON.stringify(ok));
  emit();
  return true;
}

export const chooseType = (exam: Exam, cls: Klass) => adoptType({ exam, cls, at: Math.max(Date.now(), (current?.at ?? 0) + 1) });

const subscribe = (listener: () => void) => { listeners.add(listener); return () => { listeners.delete(listener); }; };
export const useStudentType = () => useSyncExternalStore(subscribe, studentType, studentType);
