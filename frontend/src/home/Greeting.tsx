// Greeting (pocket p): by the phone's clock. Before 12:00 morning, 12:00–16:59 afternoon, from 17:00 evening.
import { useEffect, useState } from "react";
import { View } from "react-native";

import { useAccount } from "@/src/account/AccountProvider";
import { T } from "@/src/type/Text";

export function greetingFor(hour: number) {
  if (hour < 12) return "Good morning";
  if (hour < 17) return "Good afternoon";
  return "Good evening";
}

export function Greeting({ compact }: { compact: boolean }) {
  const [hour, setHour] = useState(() => new Date().getHours());
  const { account } = useAccount();
  useEffect(() => {
    const t = setInterval(() => setHour(new Date().getHours()), 60_000);
    return () => clearInterval(t);
  }, []);
  return (
    <View testID="home-greeting" style={{ gap: 2 }}>
      <T testID="home-greeting-text" variant="display" accessibilityRole="header" style={compact ? { fontSize: 28, lineHeight: 34 } : undefined}>{greetingFor(hour)}</T>
      <T testID="home-greeting-name" variant="headline" tone="secondary" style={{ fontFamily: "Geist-400" }} numberOfLines={1}>{account?.name ?? "Guest"}</T>
    </View>
  );
}
