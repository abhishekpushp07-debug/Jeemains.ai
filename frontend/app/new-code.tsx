// New recovery code (pocket h, from Me): needs the PIN; the old code stops working.
import { useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { View } from "react-native";

import { formError } from "@/src/account/api";
import { useAccount } from "@/src/account/AccountProvider";
import { AuthShell, ErrorLine, PinField, PrimaryButton, useCountdown } from "@/src/account/ui";

export default function NewCode() {
  const router = useRouter();
  const { account, ready, newCode } = useAccount();
  const [pin, setPin] = useState("");
  const [error, setError] = useState("");
  const [wait, setWait] = useState(0);
  const [busy, setBusy] = useState(false);
  const left = useCountdown(wait);
  useEffect(() => { if (ready && !account) router.replace("/me"); }, [ready, account, router]);

  const go = async () => {
    if (busy || left > 0) return;
    const problem = formError({ pin });
    setError(problem);
    if (problem) return;
    setBusy(true);
    const r = await newCode(pin);
    setBusy(false);
    if (!r.ok) { setError(r.detail); setWait(r.status === 429 ? r.retryAfter || 900 : 0); setPin(""); return; }
    router.replace("/recovery-code");
  };

  return (
    <AuthShell testID="new-code-screen" title="New recovery code" subtitle="Enter your PIN. Your old recovery code will stop working.">
      <View style={{ gap: 14 }}>
        <PinField testID="new-code-pin-input" label="PIN" value={pin} onChangeText={setPin} onSubmitEditing={() => void go()} />
        <ErrorLine testID="new-code-error" text={error} />
        <PrimaryButton testID="new-code-submit" label="Show new code" onPress={() => void go()} busy={busy} disabled={left > 0} />
      </View>
    </AuthShell>
  );
}
