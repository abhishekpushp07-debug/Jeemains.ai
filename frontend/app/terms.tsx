// Phase 71 (REQ-7106): Terms of use - reachable from Me, the sign-in screen and Privacy.
import { useRouter } from "expo-router";

import { LegalDoc } from "@/src/account/LegalDoc";
import { AuthShell, LinkButton } from "@/src/account/ui";

export default function Terms() {
  const router = useRouter();
  return (
    <AuthShell testID="terms-screen" title="Terms of use">
      <LegalDoc doc="terms" testID="terms-doc" />
      <LinkButton testID="terms-privacy-link" label="Privacy policy & account deletion" onPress={() => router.push("/privacy")} />
    </AuthShell>
  );
}
