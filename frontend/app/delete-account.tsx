// Delete account (pocket q): PIN + typing DELETE. Erases name, number, PIN and code; ends every session.
import { useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { View } from "react-native";

import { formError } from "@/src/account/api";
import { useAccount } from "@/src/account/AccountProvider";
import { AuthShell, Card, ErrorLine, Field, PinField, PrimaryButton, useCountdown } from "@/src/account/ui";
import { useNote } from "@/src/note/Note";
import { T } from "@/src/type/Text";

export default function DeleteAccount() {
  const router = useRouter();
  const note = useNote();
  const { account, ready, deleteAccount } = useAccount();
  const [pin, setPin] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState("");
  const [wait, setWait] = useState(0);
  const [busy, setBusy] = useState(false);
  const [gone, setGone] = useState(false);
  const left = useCountdown(wait);
  useEffect(() => { if (ready && !account && !gone) router.replace("/me"); }, [ready, account, gone, router]);

  const go = async () => {
    if (busy || left > 0) return;
    const problem = formError({ pin }) || (confirm.trim() !== "DELETE" ? 'Type "DELETE" to confirm' : "");
    setError(problem);
    if (problem) return;
    setBusy(true);
    setGone(true);
    const r = await deleteAccount({ pin, confirm: confirm.trim() });
    setBusy(false);
    if (!r.ok) { setGone(false); setError(r.detail); setWait(r.status === 429 ? r.retryAfter || 900 : 0); setPin(""); return; }
    router.dismissTo("/me"); // back to the Me already open underneath (no second Me)
    setTimeout(() => note("Your account is deleted"), 450);
  };

  return (
    <AuthShell testID="delete-screen" title="Delete account">
      <Card testID="delete-card">
        <T variant="callout" tone="secondary">This erases your name, mobile number, PIN and recovery code, and signs you out on every phone. It cannot be undone. The app keeps working for you as a guest.</T>
      </Card>
      <View style={{ gap: 14 }}>
        <PinField testID="delete-pin-input" label="PIN" value={pin} onChangeText={setPin} />
        <Field testID="delete-confirm-input" label='Type "DELETE" to confirm' value={confirm} onChangeText={setConfirm} autoCapitalize="characters" autoCorrect={false} maxLength={6} placeholder="DELETE" onSubmitEditing={() => void go()} />
        <ErrorLine testID="delete-error" text={error} />
        <PrimaryButton testID="delete-submit" label="Delete my account" onPress={() => void go()} busy={busy} disabled={left > 0} />
      </View>
    </AuthShell>
  );
}
