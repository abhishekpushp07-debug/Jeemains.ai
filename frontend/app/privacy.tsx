// Privacy (pocket v, REQ-173): a short summary, then the full policy (Phase 71, one text with /api/legal/privacy.html).
import { useRouter } from "expo-router";
import { View } from "react-native";

import { useAccount } from "@/src/account/AccountProvider";
import { LegalDoc } from "@/src/account/LegalDoc";
import { AuthShell, Card, LinkButton } from "@/src/account/ui";
import { T } from "@/src/type/Text";

const POINTS: { id: string; title: string; text: string }[] = [
  { id: "stored", title: "What we store", text: "Your name, your mobile number, a hash of your PIN (never the PIN itself), your exam choice and your progress in the app." },
  { id: "otp", title: "No SMS, no OTP", text: "Wit Cards never sends an SMS or OTP. Your PIN protects sign-in. If you forget it, Forgot PIN on the sign-in screen lets you set a new one. We don't verify that the number is yours." },
  { id: "use", title: "How it's used", text: "Only to sign you in and keep your progress on any phone. We don't sell or share it." },
  { id: "guest", title: "Guest use", text: "You can use everything as a guest. A guest is a random id on this phone, with no name or number." },
  { id: "delete", title: "Deleting your account", text: "Signed in, open Me → Delete account, enter your PIN and type DELETE. Your name, number, PIN and recovery code are erased at once, every session ends, and your personal progress (scores, streaks, coins, friends, dream college, rank details) is deleted. The number can then make a new account." },
];

export default function Privacy() {
  const router = useRouter();
  const { account } = useAccount();
  return (
    <AuthShell testID="privacy-screen" title="Privacy & account deletion">
      <T variant="headline" testID="privacy-short-heading">In short</T>
      {POINTS.map((p) => (
        <Card key={p.id} testID={`privacy-${p.id}`}>
          <T variant="headline">{p.title}</T>
          <T variant="callout" tone="secondary">{p.text}</T>
        </Card>
      ))}
      <T variant="headline" testID="privacy-full-heading">The full policy</T>
      <LegalDoc doc="privacy" testID="privacy-full" />
      <LinkButton testID="privacy-terms-link" label="Terms of use" onPress={() => router.push("/terms")} />
      <View>
        {account ? <LinkButton testID="privacy-delete-link" label="Delete my account" onPress={() => router.push("/delete-account")} /> : null}
      </View>
    </AuthShell>
  );
}
