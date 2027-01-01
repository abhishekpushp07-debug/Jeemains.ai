// Phase 142 (REQ-14201, 14202, 14212, 14214): the Formula chapter chooser (the Phase 138 ChapterChooser): the exam's subject
// chips, Class 11 / Class 12 chapters in syllabus order, each with its formula and fact counts; a chapter with no live card is
// "Soon" and disabled. Used as the Formula screen and, in a sheet, to switch chapters from a Formula page.
import { useEffect, useMemo, useState } from "react";

import { ChapterChooser, type ChooserSection, type ChooserTab } from "@/src/kit/ChapterChooser";
import { chaptersOf, EXAM_SUBJECTS, type MatchSubjectId, SUBJECT, type Syllabus } from "@/src/match/ui/setup/subjects";
import { subjectHueKey, useHues } from "@/src/tint/tint";
import { loadSyllabus, peekSyllabus } from "@/src/witcards/data";

import { countMeta, type FormulaCounts, loadFormulaCounts, peekCounts } from "./api";

export function FormulaChooser({ exam, current, onPick, testID, bottomPad }: { exam: "JEE" | "NEET"; current?: string; onPick: (id: string) => void; testID: string; bottomPad?: number }) {
  const hues = useHues();
  const [syl, setSyl] = useState<Syllabus | null | undefined>(() => peekSyllabus(exam));
  const [counts, setCounts] = useState<FormulaCounts | null | undefined>(() => peekCounts(exam));
  const [tab, setTab] = useState<MatchSubjectId>(EXAM_SUBJECTS[exam][0]);
  useEffect(() => {
    let live = true;
    void loadSyllabus(exam).then((v) => { if (live) setSyl(v); });
    void loadFormulaCounts(exam).then((v) => { if (live) setCounts(v); });
    return () => { live = false; };
  }, [exam]);
  useEffect(() => { // the chooser opens on the current chapter's subject
    if (!current || !syl) return;
    const hit = EXAM_SUBJECTS[exam].find((id) => chaptersOf(syl, id).some((g) => g.chapters.some((c) => c.id === current)));
    if (hit) setTab(hit);
  }, [current, syl, exam]);
  useEffect(() => { if (!EXAM_SUBJECTS[exam].includes(tab)) setTab(EXAM_SUBJECTS[exam][0]); }, [exam, tab]);
  const tabs: ChooserTab[] = EXAM_SUBJECTS[exam].map((id) => ({ id, label: SUBJECT[id].name, icon: SUBJECT[id].icon }));
  const sections: ChooserSection[] = useMemo(() => (syl ? chaptersOf(syl, tab) : []).map((g) => ({
    title: String(g.cls),
    data: g.chapters.map((c) => {
      const n = counts?.[c.id];
      return { id: c.id, name: c.name, meta: countMeta(n), soon: counts != null && !n, current: c.id === current };
    }),
  })), [syl, tab, counts, current]);
  const accent = hues[subjectHueKey(SUBJECT[tab].group ?? SUBJECT[tab].syllabus)].stroke;
  return <ChapterChooser testID={testID} tabs={tabs} tab={tab} onTab={(id) => setTab(id as MatchSubjectId)} sections={sections} accent={accent}
    loading={syl === undefined || counts === undefined} onPick={onPick} bottomPad={bottomPad} />;
}
