// Phase 32: the Colleges data on the phone. The index is fetched once, kept on the phone with its ETag (works offline
// after the first load) and refreshed quietly; a college page is fetched on open and kept for the run. The one primary
// Dream college lives on the account (a guest's on this phone, merged once on sign-up by the server).
import { useEffect, useState } from "react";

import { useWho } from "@/src/duel/api";
import { rk } from "@/src/rank/api";
import { storage } from "@/src/utils/storage";
import { rank as rankRows } from "./search";

export const BASE = process.env.EXPO_PUBLIC_BACKEND_URL;
export const img = (path?: string | null) => (path ? `${BASE}${path}` : undefined);

export type Credit = { title: string; author: string; license: string; license_url: string | null; source_page: string | null };
export type Picture = { kind: "real" | "representative" | "drawing"; thumb: string; full: string; preview: string; colour: string; width: number; height: number; caption: string; credit: Credit | null };
export type IndexRow = { id: string; name: string; short: string; city: string; state: string; type: string; exams: string[]; nirf: number | string | null; has_content: boolean; hero_thumb?: string; preview?: string; aliases?: string[] };
export type Section = { status: "published" | "coming soon"; from?: string; data?: any; picture?: Picture | null; updated?: string };
export type College = IndexRow & { hero: Picture | null; sections: Record<string, Section>; sources: string[]; last_updated: string | null; rank_ids: Record<string, string> };

export const SECTIONS = ["about", "rankings", "admission", "fees", "cutoffs", "courses", "placements", "campus_life", "scholarships", "special"] as const;
export const SECTION_TITLE: Record<string, string> = { about: "About", rankings: "Rankings", admission: "Admission process", fees: "Fees", cutoffs: "Cut offs & seats",
  courses: "Courses & branches", placements: "Placements", campus_life: "Campus life", scholarships: "Scholarships", special: "Special mentions" };
export const EXAM_LABEL: Record<string, string> = { jee: "JEE Main", adv: "JEE Adv", wb: "WBJEE", comedk: "COMEDK", bitsat: "BITSAT" };
export const NA = "Not available";

const KEY = "witcards.colleges.index.v1";
let index: IndexRow[] | null = null;
let loading: Promise<IndexRow[]> | null = null;

async function loadIndex(): Promise<IndexRow[]> {
  let saved: { etag: string; rows: IndexRow[] } | null = null;
  try { const raw = await storage.getItem(KEY, ""); if (raw) saved = JSON.parse(String(raw)); } catch { /* fresh */ }
  if (saved && !index) index = saved.rows;
  try {
    const res = await fetch(`${BASE}/api/colleges/index`, { headers: saved ? { "If-None-Match": saved.etag } : {} });
    if (res.status === 304 && saved) return saved.rows;
    if (!res.ok) throw new Error(String(res.status));
    const body = await res.json();
    const etag = res.headers.get("etag") ?? "";
    index = body.colleges as IndexRow[];
    void storage.setItem(KEY, JSON.stringify({ etag, rows: index }));
    return index;
  } catch (e) {
    if (saved) return saved.rows; // offline: the copy on the phone
    throw e;
  }
}

/** The whole index: the phone's copy at once (if any), then the server's when it differs. */
export function useIndex() {
  const [rows, setRows] = useState<IndexRow[] | null>(index);
  const [error, setError] = useState<string | null>(null);
  const [tries, setTries] = useState(0);
  useEffect(() => {
    let live = true;
    setError(null);
    loading ??= loadIndex().finally(() => { loading = null; });
    if (!rows) void storage.getItem(KEY, "").then((raw) => { if (live && raw && !index) { try { setRows(JSON.parse(String(raw)).rows); } catch { /* wait */ } } });
    loading.then((r) => { if (live) setRows(r); }).catch(() => { if (live && !index) setError("Colleges load nahi hue. Internet check karke Retry dabao."); });
    return () => { live = false; };
  }, [tries]); // eslint-disable-line react-hooks/exhaustive-deps
  return { rows, error, retry: () => setTries((t) => t + 1) };
}

const pages = new Map<string, College>();
export function useCollege(id: string) {
  const [c, setC] = useState<College | null>(pages.get(id) ?? null);
  const [error, setError] = useState<string | null>(null);
  const [tries, setTries] = useState(0);
  useEffect(() => {
    let live = true;
    setError(null);
    fetch(`${BASE}/api/colleges/${encodeURIComponent(id)}`).then(async (r) => {
      if (!r.ok) throw new Error(r.status === 404 ? "Ye college nahi mila." : "Load nahi hua.");
      const d = (await r.json()) as College;
      pages.set(id, d);
      if (live) setC(d);
    }).catch((e) => { if (live && !pages.has(id)) setError(`${e.message} Retry dabao.`); });
    return () => { live = false; };
  }, [id, tries]);
  return { c, error, retry: () => setTries((t) => t + 1) };
}
export const cachedCollege = (id: string) => pages.get(id) ?? null;

export function search(rows: IndexRow[], q: string, type: string | null, state: string | null, exam: string | null) {
  return rankRows(rows.filter((c) => (!type || c.type === type) && (!state || c.state === state) && (!exam || c.exams.includes(exam))), q);
}

// ---------- the primary Dream college ----------
export type Dream = { college_id: string | null; at: number; college: (IndexRow & { hero: Picture | null }) | null };
const DKEY = "witcards.colleges.dream";
let dream: Dream = { college_id: null, at: 0, college: null };
let bucket = "";
const ls = new Set<(d: Dream) => void>();
const publish = (d: Dream) => { dream = d; ls.forEach((f) => f(d)); if (bucket) void storage.setItem(`${DKEY}.${bucket}`, JSON.stringify(d)); };

export function useDream() {
  const who = useWho();
  const [d, setD] = useState<Dream>(dream);
  useEffect(() => { ls.add(setD); return () => { ls.delete(setD); }; }, []);
  useEffect(() => {
    if (!who.token && !who.guestId) return;
    void (async () => {
      const b = who.token ? "account" : "guest";
      if (bucket !== b) {
        bucket = b;
        dream = { college_id: null, at: 0, college: null };
        try { const raw = await storage.getItem(`${DKEY}.${b}`, ""); if (raw) dream = JSON.parse(String(raw)); } catch { /* fresh */ }
        ls.forEach((f) => f(dream));
      }
      try {
        const server = await rk<Dream>("/colleges/dream/me", who);
        if (server.at > dream.at) publish(server);
        else if (dream.at > server.at) void rk<Dream>("/colleges/dream/me", who, { method: "PUT", body: { college_id: dream.college_id, at: dream.at } }).then(publish).catch(() => {});
      } catch { /* offline: the phone's copy */ }
    })();
  }, [who.token, who.guestId]); // eslint-disable-line react-hooks/exhaustive-deps
  const set = async (college: Dream["college"]) => {
    const next: Dream = { college_id: college?.id ?? null, at: Date.now(), college };
    publish(next); // at once on screen; the server confirms
    try { publish(await rk<Dream>("/colleges/dream/me", who, { method: "PUT", body: { college_id: next.college_id, at: next.at } })); } catch { /* kept on the phone, sent next time */ }
  };
  return { dream: d, set };
}
