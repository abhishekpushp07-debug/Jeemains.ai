import React from "react";
import { useLocalSearchParams } from "expo-router";
import { ExamHub } from "@/src/components/ExamHub";
import { JeeMainPage } from "@/src/highchance/JeeMainPage";

// JEE Main has its own page (the High chance button and six boxes); BITSAT, COMEDK and any new exam keep the hub.
export default function ExamHubRoute() {
  const { slug } = useLocalSearchParams<{ slug: string }>();
  return slug === "jee-main" ? <JeeMainPage /> : <ExamHub slug={slug} />;
}
