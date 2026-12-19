import React, { useState } from "react";
import { Linking, StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import { useAuth } from "@/src/auth";
import { resetForgottenPin } from "@/src/api/client";
import { useAccountSite } from "@/src/api/accountSite";
import { WC_EXAM } from "@/src/witcircle/shown";
import { cleanPhone, pinFormError, useAuthSubmit, validPhone, validPin, waitText } from "@/src/authPin";
import { AuthShell } from "@/src/components/auth/AuthShell";
import { PhoneField, PinField } from "@/src/components/auth/Fields";
import { Button, ErrorBox, Header, Icon, T } from "@/src/components/ui";
import { colors, space } from "@/src/theme";
import { ARENA, HOME_ROUTE } from "@/src/arenaMode";

const NEET_SITE = "https://neetlive.ai/";

/** Forgot PIN: mobile number, new PIN, confirm PIN, done. The student is signed in straight away. A NEET account's PIN
 *  is NeetLive's own (backend jl_sites.py): it is made new on NeetLive, and this screen says so and opens it. */
export default function ForgotPin() {
  const site = useAccountSite();
  const [jee, setJee] = useState(false); // a NEET student on a JEE account: its PIN is made new here, as always
  return !jee && (site ?? (!ARENA && WC_EXAM === "NEET" ? "neetlive" : "jeelive")) === "neetlive" ? <NeetPin onJee={() => setJee(true)} /> : <JeePin />;
}

function NeetPin({ onJee }: { onJee: () => void }) {
  const router = useRouter();
  const back = () => router.canGoBack() ? router.back() : router.replace("/entry");
  return <AuthShell testID="forgot-pin-screen">
    <Header testID="forgot-pin-header" backTestID="forgot-pin-back" title="Forgot PIN?" eyebrow="NEET account" onBack={back} />
    <View style={styles.hero}>
      <Icon name="lock-reset" size={38} color={colors.brandText} />
      <T testID="forgot-pin-title" size={26} w="heavy">NEET PIN naya banao.</T>
      <T testID="forgot-pin-neet-description" size={14} color={colors.muted}>{"Aapka NEET account neetlive.ai ka hai, isliye uska PIN wahin “Forgot PIN” se naya banta hai. Naya PIN bana kar yahan usi number se sign in karo. Aapke tests aur results safe rehte hain."}</T>
    </View>
    <View style={styles.section}>
      <Button testID="forgot-pin-neet-open" label="neetlive.ai kholo" icon="open-in-new" onPress={() => { void Linking.openURL(NEET_SITE); }} />
      <Button testID="forgot-pin-neet-signin" label="Sign in par wapas" icon="arrow-left" kind="secondary" onPress={back} />
      <Button testID="forgot-pin-neet-jee" label="Mera account JEE wala hai" icon="lock-reset" kind="ghost" onPress={onJee} />
    </View>
  </AuthShell>;
}

function JeePin() {
  const { signIn, lastPhone } = useAuth();
  const router = useRouter();
  const [typed, setTyped] = useState<string | null>(null); // null: the number kept from the last sign-in is shown
  const phone = typed ?? lastPhone;
  const [pin, setPin] = useState("");
  const [confirm, setConfirm] = useState("");
  const [saved, setSaved] = useState(false); // new PIN saved, but signing in needs another try
  const submit = useAuthSubmit();
  const back = () => router.canGoBack() ? router.back() : router.replace("/entry");
  const home = () => { if (router.canDismiss()) router.dismissAll(); router.replace(HOME_ROUTE); };
  const go = () => submit.run(() => pinFormError(phone, pin, confirm), async () => {
    const number = cleanPhone(phone);
    await resetForgottenPin(number, pin, confirm);
    try { await signIn(number, pin); }
    catch { setSaved(true); setPin(""); setConfirm(""); return; }
    setPin(""); setConfirm(""); home();
  });
  if (saved) return <AuthShell testID="forgot-pin-screen">
    <View testID="forgot-pin-success" style={styles.section}>
      <Icon name="shield-check-outline" size={44} color={colors.success} />
      <T testID="forgot-pin-success-title" size={26} w="heavy">Your new PIN is set.</T>
      <T testID="forgot-pin-success-description" size={15} color={colors.muted}>Sign in with your mobile number and the new PIN. Your tests and results are unchanged.</T>
      <Button testID="forgot-pin-signin-button" label="Go to sign in" icon="arrow-right" onPress={() => router.dismissTo("/entry")} />
    </View>
  </AuthShell>;
  return <AuthShell testID="forgot-pin-screen">
    <Header testID="forgot-pin-header" backTestID="forgot-pin-back" title="Forgot PIN?" eyebrow="Account access" onBack={submit.busy ? undefined : back} />
    <View style={styles.hero}>
      <Icon name="lock-reset" size={38} color={colors.brandText} />
      <T testID="forgot-pin-title" size={26} w="heavy">Set a new PIN.</T>
      <T testID="forgot-pin-description" size={14} color={colors.muted}>Enter your mobile number and choose a new 4-digit PIN. Your tests and results stay with your account.</T>
    </View>
    <View style={styles.section}>
      <PhoneField testID="forgot-pin-phone-input" value={phone} onChange={setTyped} disabled={submit.busy} />
      <PinField testID="forgot-pin-new-input" label="New 4-digit PIN" value={pin} onChange={setPin} disabled={submit.busy} />
      <PinField testID="forgot-pin-confirm-input" label="Confirm new PIN" value={confirm} onChange={setConfirm} disabled={submit.busy} onSubmit={go} />
      <ErrorBox testID="forgot-pin-error" error={submit.error} />
      {submit.retrySeconds > 0 ? <T testID="forgot-pin-rate-limit" size={13} color={colors.warning}>Please wait {waitText(submit.retrySeconds)} before trying again.</T> : null}
      <Button testID="forgot-pin-submit" label="Set new PIN" icon="check" onPress={go} busy={submit.busy}
        disabled={!validPhone(phone) || !validPin(pin) || !validPin(confirm) || submit.retrySeconds > 0} />
    </View>
  </AuthShell>;
}
const styles = StyleSheet.create({ hero: { gap: space.md }, section: { gap: space.lg } });
