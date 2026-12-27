// Phase 90 (REQ-9026): the Match lab - never in a production build (__DEV__ is false there); in the preview only with
// EXPO_PUBLIC_DEV_ROUTES=1 (the same gate as /design-lab). No link from any screen.
// EXPO_PUBLIC_MATCH_PERF_EXPORT=1 is a BUILD-TIME flag used only for the local production-web perf export (REQ perf trace);
// it is inlined at export time and never set for a deploy build, so a published app has no lab.
import { Redirect } from "expo-router";

import { DEV_ROUTES } from "@/app/design-lab";
import { PREVIEW_BACKEND } from "@/src/devRoutes";
// Phase 95 (REQ-9513): the lab module is required only behind a STATIC condition, so a production build folds it to
// null and Metro never bundles src/match/ui/MatchLab (verified by grepping the production web export).
const Lab: React.ComponentType | null = __DEV__ || process.env.EXPO_PUBLIC_MATCH_PERF_EXPORT === "1"
  // eslint-disable-next-line @typescript-eslint/no-require-imports -- a static require is what lets the build drop the lab
  ? (require("@/src/match/ui/MatchLab") as typeof import("@/src/match/ui/MatchLab")).MatchLab : null;

export default function MatchLabScreen() {
  if (!Lab || !PREVIEW_BACKEND || (!DEV_ROUTES && process.env.EXPO_PUBLIC_MATCH_PERF_EXPORT !== "1")) return <Redirect href="/" />;
  return <Lab />;
}
