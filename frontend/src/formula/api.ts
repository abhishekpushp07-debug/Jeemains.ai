// Phase 142 (REQ-14201..14218): chapter-wise Formula data. Both reads are public, ETag-cached on the server; this session keeps
// its copy in memory so a chapter opened again renders in its first frame.
import { call } from "@/src/account/api";

export type FormulaItem = { id: string; title: string; gist: string; sec: string; svg?: string; asked_in?: string; beyond_ncert?: boolean; must_know?: boolean; figure?: { url: string; w?: number; h?: number } };
export type FormulaTopic = { key: string; title: string; section?: string | null; items: FormulaItem[] };
export type FormulaChapter = { chapter_id: string; name: string; exam: "JEE" | "NEET"; kind?: "fact" | "formula"; topics: FormulaTopic[]; facts: FormulaItem[]; fact_topics?: { key: string; title: string; section?: string | null }[]; glyphs: Record<string, string> };
export type FormulaCounts = Record<string, { formulas: number; facts: number; kind?: "fact" | "formula" }>;

const mem = new Map<string, unknown>();
export const peekFormula = (id: string) => mem.get(`ch.${id}`) as FormulaChapter | undefined;
export const peekCounts = (exam: string) => mem.get(`counts.${exam}`) as FormulaCounts | undefined;

export async function loadFormulaCounts(exam: "JEE" | "NEET"): Promise<FormulaCounts | null> {
  const r = await call<{ chapters: FormulaCounts }>("GET", `/formula/chapters?exam=${exam}`);
  if (!r.ok) return peekCounts(exam) ?? null;
  mem.set(`counts.${exam}`, r.data.chapters);
  return r.data.chapters;
}

export async function loadFormulaChapter(id: string): Promise<FormulaChapter | null> {
  const r = await call<FormulaChapter>("GET", `/formula/chapter/${encodeURIComponent(id)}`);
  if (!r.ok) return null;
  mem.set(`ch.${id}`, r.data);
  return r.data;
}

// Phase 143 (REQ-14316): a fact-led chapter reads "N top facts"; a formula-led one "N formulas · M facts"
export const countMeta = (c?: { formulas: number; facts: number; kind?: string }) =>
  !c ? undefined : c.kind === "fact" ? `${c.facts} top facts` : [c.formulas ? `${c.formulas} formulas` : "", c.facts ? `${c.facts} facts` : ""].filter(Boolean).join(" · ");
