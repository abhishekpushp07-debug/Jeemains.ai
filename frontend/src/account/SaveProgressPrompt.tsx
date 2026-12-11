// Sign-in pop-up (pocket u, REQ-170/171): "Save your progress" after a guest finishes a game. After "Not now" it
// stays away for the next 3 finished games. Wired into the first real game in Phase 13 via useSaveProgressPrompt().
import { useRouter } from "expo-router";
import { useCallback, useEffect, useState } from "react";
import { Modal, Pressable, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { LinkButton, PrimaryButton } from "@/src/account/ui";
import { promptAfterGame, PromptState, START } from "@/src/account/promptRule";
import { GlassCard } from "@/src/glass/Glass";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { storage } from "@/src/utils/storage";

const KEY = "witcards.save_prompt_skip";

/** Call onGameFinished() when any game ends; render <SaveProgressPrompt {...prompt} /> once on the screen. */
export function useSaveProgressPrompt() {
  const { account } = useAccount();
  const [state, setState] = useState<PromptState>(START);
  const [open, setOpen] = useState(false);
  useEffect(() => { void storage.getItem(KEY, 0).then((n) => setState({ skip: typeof n === "number" ? n : 0 })); }, []);

  const onGameFinished = useCallback(() => {
    const { next, show } = promptAfterGame(state, { signedIn: !!account });
    setState(next);
    void storage.setItem(KEY, next.skip);
    if (show) setOpen(true);
  }, [state, account]);

  const notNow = useCallback(() => {
    const next = { skip: 3 };
    setState(next);
    void storage.setItem(KEY, next.skip);
    setOpen(false);
  }, []);

  return { open, onGameFinished, notNow, close: () => setOpen(false) };
}

/** `solid`: an opaque card, for screens whose busy art would show through the glass (the Rapid Fire arena). */
export function SaveProgressPrompt({ open, notNow, close, solid }: { open: boolean; notNow: () => void; close: () => void; solid?: boolean }) {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  const go = (mode: "signup" | "signin") => { close(); router.push({ pathname: "/entry", params: { mode } }); };
  return (
    <Modal visible={open} transparent animationType="fade" onRequestClose={notNow} statusBarTranslucent>
      <Pressable testID="save-prompt-scrim" accessibilityLabel="Not now" style={[styles.scrim, { backgroundColor: colors.shadow }]} onPress={notNow} />
      <View pointerEvents="box-none" style={[styles.wrap, { paddingBottom: insets.bottom + 16 }]}>
        <GlassCard testID="save-prompt" style={[styles.card, solid ? { backgroundColor: colors.surface } : null]}>
          <T testID="save-prompt-title" variant="title">Save your progress</T>
          <T variant="callout" tone="secondary">Make a free account with your mobile number and a PIN. Your progress stays with you on any phone.</T>
          <PrimaryButton testID="save-prompt-create" label="Create account" onPress={() => go("signup")} />
          <View style={styles.row}>
            <LinkButton testID="save-prompt-signin" label="Sign in" onPress={() => go("signin")} />
            <LinkButton testID="save-prompt-not-now" label="Not now" onPress={notNow} />
          </View>
        </GlassCard>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  scrim: { ...StyleSheet.absoluteFill },
  wrap: { flex: 1, justifyContent: "flex-end", paddingHorizontal: 16 },
  card: { padding: 20, gap: 12 },
  row: { flexDirection: "row", justifyContent: "space-between" },
});
