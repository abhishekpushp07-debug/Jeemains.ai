// Phase 94a (REQ-9401): Match setup, behind the Match gate (dev preview routes, or the `match.enabled` flag).
import { MatchGate } from "@/src/match/ui/setup/gate";
import { MatchSetup } from "@/src/match/ui/setup/MatchSetup";

export default function MatchSetupScreen() {
  return <MatchGate><MatchSetup /></MatchGate>;
}
