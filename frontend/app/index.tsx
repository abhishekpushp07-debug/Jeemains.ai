import { Redirect } from "expo-router";

import { Screen } from "@/src/layout/Screen";
import { usePrefs } from "@/src/prefs/PrefsProvider";

// Start: the saved exam opens Home; none (or unreadable) opens the chooser.
export default function Index() {
  const { ready, exam } = usePrefs();
  if (!ready) return <Screen testID="start-screen" />;
  return <Redirect href={exam ? "/home" : "/choose"} />;
}
