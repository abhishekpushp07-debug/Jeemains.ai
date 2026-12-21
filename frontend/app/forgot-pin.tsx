// Forgot PIN (Revision 2, REQ-205): like the old app. Mobile number + new PIN twice → "Your new PIN is set." → Go to sign in.
// (The recovery-code version is dormant on the server: RECOVERY_CODE_ENABLED.)
import { useRouter } from "expo-router";
import { useState } from "react";
import { View } from "react-native";

import { formError } from "@/src/account/api";
import { useAccount } from "@/src/account/AccountProvider";
import { AuthShell, Card, ErrorLine, PhoneField, PinField, PrimaryButton } from "@/src/account/ui";
import { T } from "@/src/type/Text";
import { soft, useExamHue } from "@/src/tint/tint";

export default function ForgotPin() {
  const ex = useExamHue(); // Phase 34c: the buttons' rim in the exam's hue
  const router = useRouter();
  const { forgotPin } = useAccount();
  const [phone, setPhone] = useState("");
  const [pin, setPin] = useState("");
  const [pin2, setPin2] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(false);
  const [doneText, setDoneText] = useState("Your new PIN is set.");

  const go = async () => {
    if (busy) return;
    const problem = formError({ phone, pin, pin2 });
    setError(problem);
    if (problem) return;
    setBusy(true);
    const r = await forgotPin({ phone, pin, pin2 });
    setBusy(false);
    if (!r.ok) { setError(r.detail); return; }
    if (r.ok && r.message) setDoneText(r.message); // Phase 71: includes the 24 h hold on leaderboard and battle rewards
    setPin(""); setPin2(""); setDone(true);
  };

  const toSignIn = () => (router.canGoBack() ? router.back() : router.replace({ pathname: "/entry", params: { mode: "signin" } }));

  return (
    <AuthShell testID="forgot-screen" brand title="Forgot PIN?" subtitle="Enter your mobile number and create a new 4-digit PIN.">
      {done ? (
        <View style={{ gap: 14 }}>
          <Card testID="forgot-done"><T testID="forgot-done-text" variant="headline">{doneText}</T></Card>
          <PrimaryButton accent={soft(ex)} testID="forgot-goto-signin" label="Go to sign in" onPress={toSignIn} />
        </View>
      ) : (
        <View style={{ gap: 14 }}>
          <PhoneField testID="forgot-phone-input" label="Mobile number" value={phone} onChangeText={setPhone} />
          <PinField testID="forgot-pin-input" label="New 4-digit PIN" value={pin} onChangeText={setPin} />
          <PinField testID="forgot-confirm-pin-input" label="Confirm new PIN" value={pin2} onChangeText={setPin2} onSubmitEditing={() => void go()} />
          <ErrorLine testID="forgot-error" text={error} />
          <PrimaryButton accent={soft(ex)} testID="forgot-submit" label="Set new PIN" onPress={() => void go()} busy={busy} />
        </View>
      )}
    </AuthShell>
  );
}
