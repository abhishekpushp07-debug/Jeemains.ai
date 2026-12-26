// Phase 34b: one of Home's story rings, full screen (src/stories). Closing goes back to Home. The row is read once, so
// a change meanwhile never reorders the stories under the student's thumb. A link to a ring that has no story yet (or
// a mistyped one) goes to Home.
import { useLocalSearchParams, useRouter } from "expo-router";
import { PressClassic } from "@/src/glass/Glass";
import React, { useCallback, useEffect, useState } from "react";

import { encodePicks, uuid } from "@/src/rapid/api";
import { viewerRow, type Slide } from "@/src/stories/api";
import { loadSyllabus } from "@/src/witcards/data";
import { Viewer } from "@/src/stories/Viewer";

export default function StoryScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const router = useRouter();
  const [stories] = useState(() => viewerRow(String(id)));
  const start = stories.findIndex((s) => s.id === id);
  useEffect(() => { if (start < 0) router.replace("/home"); }, [start, router]);
  const close = useCallback(() => { if (router.canGoBack()) router.back(); else router.replace("/home"); }, [router]);
  // "Is chapter ka Rapid Fire": a Solo Sprint on the slide's chapter, in the viewer's place (Back returns to Home).
  const rapid = useCallback((s: Slide) => {
    const exam = String(id).startsWith("neet-") ? "NEET" : "JEE";
    void loadSyllabus(exam).then((syl) => {
      let subject: string | null = null;
      for (const sub of syl?.subjects ?? []) for (const g of sub.groups ?? [{ classes: sub.classes ?? [] }]) for (const c of g.classes) {
        const hit = c.chapters.find((x) => x.id === s.chapter_id);
        if (hit) subject = hit.subject;
      }
      if (!subject) return;
      router.replace({ pathname: "/rapid/session", params: { exam, picks: encodePicks([{ subject, chapter: s.chapter_id ?? null }]), n: "30", r: uuid() } });
    });
  }, [id, router]);
  if (start < 0) return null;
  return <PressClassic.Provider value><Viewer stories={stories} start={start} onClose={close} onRapid={rapid} /></PressClassic.Provider>;
}
