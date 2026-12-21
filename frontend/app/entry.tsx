// Entry (pocket m): "Sign in" and "Create account" tabs, the reference app's flow and words, Home's glass look.
import { useLocalSearchParams, useRouter } from "expo-router";
import { ComponentRef, useRef, useState } from "react";
import { StyleSheet, TextInput, View } from "react-native";

import { formError } from "@/src/account/api";
import { useAccount } from "@/src/account/AccountProvider";
import { AuthShell, ErrorLine, Field, LinkButton, PhoneField, PinField, PrimaryButton, useCountdown } from "@/src/account/ui";
import { Segmented } from "@/src/glass/Glass";
import { T } from "@/src/type/Text";
import { soft, useExamHue } from "@/src/tint/tint";

type Mode = "signin" | "signup";
const TABS: { value: Mode; label: string; testID: string }[] = [
  { value: "signin", label: "Sign in", testID: "entry-tab-signin" },
  { value: "signup", label: "Create account", testID: "entry-tab-signup" },
];
const TAKEN = "This number already has an account. Sign in instead.";

export default function Entry() {
  const ex = useExamHue(); // Phase 34c: the button's rim in the exam's hue
  const router = useRouter();
  const params = useLocalSearchParams<{ mode?: string }>();
  const { create, signIn } = useAccount();
  const [mode, setMode] = useState<Mode>(params.mode === "signup" ? "signup" : "signin");
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [pin, setPin] = useState("");
  const [pin2, setPin2] = useState("");
  const [error, setError] = useState("");
  const [wait, setWait] = useState(0);
  const [busy, setBusy] = useState(false);
  const [ready, setReady] = useState(false); // Phase 27b: "Account ready ✓" + confetti before moving on
  const left = useCountdown(wait);
  const phoneRef = useRef<ComponentRef<typeof TextInput>>(null);
  const pinRef = useRef<ComponentRef<typeof TextInput>>(null);
  const pin2Ref = useRef<ComponentRef<typeof TextInput>>(null);
  const signup = mode === "signup";

  const switchTo = (m: Mode) => { setMode(m); setPin(""); setPin2(""); setError(""); };

  const go = async () => {
    if (busy || left > 0) return;
    const problem = formError(signup ? { name, phone, pin, pin2 } : { phone, pin });
    setError(problem);
    if (problem) return;
    setBusy(true);
    const r = signup ? await create({ name: name.trim(), phone, pin, pin2 }) : await signIn({ phone, pin });
    setBusy(false);
    if (!r.ok) {
      setError(r.detail);
      setWait(r.status === 429 ? r.retryAfter || 900 : 0);
      if (r.status === 401) setPin("");
      return;
    }
    setPin(""); setPin2("");
    const leave = () => { if (router.canGoBack()) router.back(); else router.replace("/home"); }; // Revision 2: no recovery code screen after sign-up
    if (signup) { setReady(true); setTimeout(leave, 950); } else leave();
  };

  return (
    <AuthShell testID="entry-screen" brand title={signup ? "Start your next chapter." : "Welcome back."}
      subtitle={signup ? "Create your Wit Cards account with your mobile number and a 4-digit PIN." : "Sign in with your mobile number and PIN."}>
      <Segmented testID="entry-tabs" accessibilityLabel="Sign in or create account" options={TABS} value={mode} onChange={switchTo} />
      <View style={styles.form}>
        {signup ? <Field testID="entry-name-input" label="Your name" value={name} onChangeText={setName} autoCapitalize="words" autoComplete="name"
          maxLength={30} returnKeyType="next" onSubmitEditing={() => phoneRef.current?.focus()} placeholder="Name" /> : null}
        <PhoneField ref={phoneRef} testID="entry-phone-input" label="Mobile number" value={phone} onChangeText={setPhone} returnKeyType="next" onSubmitEditing={() => pinRef.current?.focus()} />
        <PinField ref={pinRef} testID="entry-pin-input" label={signup ? "Create a 4-digit PIN" : "PIN"} value={pin} onChangeText={setPin} checking={busy && !signup}
          returnKeyType={signup ? "next" : "go"} onSubmitEditing={() => (signup ? pin2Ref.current?.focus() : void go())} />
        {signup ? <PinField ref={pin2Ref} testID="entry-confirm-pin-input" label="Confirm PIN" value={pin2} onChangeText={setPin2} returnKeyType="go" onSubmitEditing={() => void go()} />
          : <LinkButton testID="entry-forgot-pin" label="Forgot PIN?" align="flex-end" onPress={() => { setPin(""); router.push("/forgot-pin"); }} />}
        <ErrorLine testID="entry-error" text={error} />
        {error === TAKEN ? <LinkButton testID="entry-goto-signin" label="Go to Sign in" onPress={() => switchTo("signin")} /> : null}
        <PrimaryButton accent={soft(ex)} testID="entry-submit" label={signup ? "Create account" : "Sign in"} onPress={() => void go()} busy={busy} disabled={left > 0}
          arrow={!signup} glow busyLabel={signup ? "Creating…" : "Checking…"} done={ready} doneLabel={signup ? "Account ready" : undefined} />
      </View>
      <View style={styles.footer}>
        <T testID="entry-pin-notice" variant="caption" tone="secondary" style={styles.center}>Your PIN protects sign-in. No OTP is sent.</T>
        <LinkButton testID="entry-privacy-link" label="Privacy policy & account deletion" onPress={() => { setPin(""); setPin2(""); router.push("/privacy"); }} />
        <LinkButton testID="entry-terms-link" label="Terms of use" onPress={() => { setPin(""); setPin2(""); router.push("/terms"); }} />
      </View>
    </AuthShell>
  );
}

const styles = StyleSheet.create({
  form: { gap: 14 },
  footer: { gap: 4, alignItems: "center", marginTop: 4 },
  center: { textAlign: "center" },
});
