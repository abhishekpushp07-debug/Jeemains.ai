import React from "react";
import { useLocalSearchParams } from "expo-router";
import { ExamHub } from "@/src/components/ExamHub";
import { JeeMainPage } from "@/src/highchance/JeeMainPage";
import { BitsatHub } from "@/src/score200/BitsatHub";

// JEE Main has its own page (the High chance button and six boxes); BITSAT has the hub's boxes in its own dark navy
// and cyan (its Score 200 card's look); COMEDK and any new exam keep the hub.
export default function ExamHubRoute() {
  const { slug } = useLocalSearchParams<{ slug: string }>();
  return slug === "jee-main" ? <JeeMainPage /> : slug === "bitsat" ? <BitsatHub /> : <ExamHub slug={slug} />;
}
