// Recovery code (pocket n): shown once after sign-up, a reset or "New recovery code". Never stored on the phone.
import * as Clipboard from "expo-clipboard";
import { useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";

import { useAccount } from "@/src/account/AccountProvider";
import { AuthShell, Card, LinkButton, PrimaryButton } from "@/src/account/ui";
import { PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export default function RecoveryCode() {
  const router = useRouter();
  const { colors } = useTheme();
  const { pendingCode, clearPendingCode } = useAccount();
  const [code] = useState(pendingCode); // keep it on this screen even after the provider forgets it
  const [copied, setCopied] = useState(false);
  useEffect(() => { if (!code) router.replace("/home"); }, [code, router]);
  useEffect(() => () => clearPendingCode(), [clearPendingCode]);
  if (!code) return null;

  const copy = async () => { await Clipboard.setStringAsync(code); setCopied(true); };
  const done = () => { clearPendingCode(); router.dismissAll?.(); router.replace("/home"); };

  return (
    <AuthShell testID="recovery-screen" brand title="Your recovery code">
      <Card testID="recovery-card">
        <T variant="eyebrow" tone="tertiary">RECOVERY CODE</T>
        <T testID="recovery-code-text" selectable variant="display" style={styles.code} accessibilityLabel={`Recovery code ${code.split("").join(" ")}`}>{code}</T>
        <PressScale testID="recovery-copy-button" accessibilityRole="button" accessibilityLabel="Copy" onPress={() => void copy()} style={[styles.copy, { borderColor: colors.hairline, backgroundColor: colors.glassTop }]}>
          <Icon name={copied ? "check" : "copy"} size={18} color={colors.text} />
          <T variant="label">{copied ? "Copied" : "Copy"}</T>
        </PressScale>
      </Card>
      <View style={styles.note}>
        <Icon name="shield" size={18} color={colors.iconMuted} />
        <T testID="recovery-note" variant="callout" tone="secondary" style={{ flex: 1 }}>Save this code. It is the only way to reset your PIN.</T>
      </View>
      <PrimaryButton testID="recovery-saved-button" label="I have saved it" onPress={done} />
      <LinkButton testID="recovery-privacy-link" label="Privacy policy & account deletion" onPress={() => router.push("/privacy")} />
    </AuthShell>
  );
}

const styles = StyleSheet.create({
  code: { fontFamily: "Geist-700", letterSpacing: 3, fontVariant: ["tabular-nums"] },
  copy: { flexDirection: "row", alignItems: "center", gap: 8, alignSelf: "flex-start", minHeight: 44, paddingHorizontal: 16, borderRadius: 22, borderWidth: 1 },
  note: { flexDirection: "row", gap: 10, alignItems: "flex-start" },
});
