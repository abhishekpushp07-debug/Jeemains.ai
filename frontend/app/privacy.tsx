// Privacy (pocket v, REQ-173): short and honest. The full policy comes in Phase 41.
import { useRouter } from "expo-router";
import { View } from "react-native";

import { useAccount } from "@/src/account/AccountProvider";
import { AuthShell, Card, LinkButton } from "@/src/account/ui";
import { T } from "@/src/type/Text";

const POINTS: { id: string; title: string; text: string }[] = [
  { id: "stored", title: "What we store", text: "Your name, your mobile number, a hash of your PIN (never the PIN itself), a hash of your recovery code, your exam choice and your progress in the app." },
  { id: "otp", title: "No SMS, no OTP", text: "Wit Cards never sends an SMS or OTP. Your PIN protects sign-in, and your recovery code is the only way to reset it. We don't verify that the number is yours." },
  { id: "use", title: "How it's used", text: "Only to sign you in and keep your progress on any phone. We don't sell or share it." },
  { id: "guest", title: "Guest use", text: "You can use everything as a guest. A guest is a random id on this phone, with no name or number." },
  { id: "delete", title: "Deleting your account", text: "Signed in, open Me → Delete account, enter your PIN and type DELETE. Your name, number, PIN and recovery code are erased at once and every session ends. The number can then make a new account." },
];

export default function Privacy() {
  const router = useRouter();
  const { account } = useAccount();
  return (
    <AuthShell testID="privacy-screen" title="Privacy & account deletion">
      {POINTS.map((p) => (
        <Card key={p.id} testID={`privacy-${p.id}`}>
          <T variant="headline">{p.title}</T>
          <T variant="callout" tone="secondary">{p.text}</T>
        </Card>
      ))}
      <View>
        {account ? <LinkButton testID="privacy-delete-link" label="Delete my account" onPress={() => router.push("/delete-account")} /> : null}
      </View>
    </AuthShell>
  );
}
