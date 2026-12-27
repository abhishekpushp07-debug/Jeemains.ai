// Change PIN (pocket p): current PIN + new PIN twice. Every other session of the account is signed out.
import { useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { View } from "react-native";

import { formError } from "@/src/account/api";
import { useAccount } from "@/src/account/AccountProvider";
import { AuthShell, ErrorLine, PinField, PrimaryButton, useCountdown } from "@/src/account/ui";
import { useNote } from "@/src/note/Note";

export default function ChangePin() {
  const router = useRouter();
  const note = useNote();
  const { account, ready, changePin } = useAccount();
  const [cur, setCur] = useState("");
  const [pin, setPin] = useState("");
  const [pin2, setPin2] = useState("");
  const [error, setError] = useState("");
  const [wait, setWait] = useState(0);
  const [busy, setBusy] = useState(false);
  // P118: only the server decides (GET /me pin_reset_notice): this phone was signed in before a reset by number, so it may
  // set a new PIN without the old one. A plain link with ?reset=1 changes nothing.
  const afterReset = account?.pin_reset_notice === true;
  const left = useCountdown(wait);
  useEffect(() => { if (ready && !account) router.replace("/me"); }, [ready, account, router]);

  const go = async () => {
    if (busy || left > 0) return;
    const problem = (afterReset ? "" : formError({ pin: cur })) || formError({ pin, pin2 });
    setError(problem);
    if (problem) return;
    setBusy(true);
    const r = await changePin({ current_pin: cur, pin, pin2 });
    setBusy(false);
    if (!r.ok) { setError(r.detail); setWait(r.status === 429 ? r.retryAfter || 900 : 0); if (r.status === 401) setCur(""); return; }
    router.back();
    setTimeout(() => note("PIN changed"), 450); // after the screen change, so the note belongs to Me
  };

  return (
    <AuthShell testID="change-pin-screen" title="Change PIN" subtitle="Other phones signed in to this account will be signed out.">
      <View style={{ gap: 14 }}>
        {afterReset ? null : <PinField testID="change-current-pin-input" label="Current PIN" value={cur} onChangeText={setCur} checking={busy} />}
        <PinField testID="change-pin-input" label="New 4-digit PIN" value={pin} onChangeText={setPin} />
        <PinField testID="change-confirm-pin-input" label="Confirm new PIN" value={pin2} onChangeText={setPin2} onSubmitEditing={() => void go()} />
        <ErrorLine testID="change-error" text={error} />
        <PrimaryButton testID="change-submit" label="Change PIN" onPress={() => void go()} busy={busy} disabled={left > 0} />
      </View>
    </AuthShell>
  );
}
