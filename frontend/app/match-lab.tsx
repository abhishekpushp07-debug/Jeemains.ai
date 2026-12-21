// Phase 90 (REQ-9026): the Match lab - never in a production build (__DEV__ is false there); in the preview only with
// EXPO_PUBLIC_DEV_ROUTES=1 (the same gate as /design-lab). No link from any screen.
// EXPO_PUBLIC_MATCH_PERF_EXPORT=1 is a BUILD-TIME flag used only for the local production-web perf export (REQ perf trace);
// it is inlined at export time and never set for a deploy build, so a published app has no lab.
import { Redirect } from "expo-router";

import { DEV_ROUTES } from "@/app/design-lab";
import { MatchLab } from "@/src/match/ui/MatchLab";

export default function MatchLabScreen() {
  if (!DEV_ROUTES && process.env.EXPO_PUBLIC_MATCH_PERF_EXPORT !== "1") return <Redirect href="/" />;
  return <MatchLab />;
}
