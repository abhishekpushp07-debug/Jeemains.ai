// Share invite (Revision 3, r3-h): the phone's share sheet with a short invite and the app's own link (from config).
// No share sheet (e.g. a desktop browser) → copy to the clipboard and say "Link copied".
import * as Clipboard from "expo-clipboard";
import { Platform, Share } from "react-native";

import type { ShareConfig } from "@/src/home/homeConfig";
import type { Exam } from "@/src/prefs/PrefsProvider";

export const inviteText = (cfg: ShareConfig, exam: Exam) => cfg.message[exam].replace("{url}", cfg.url);

/** Returns "shared", "copied" or "cancelled". */
export async function shareInvite(cfg: ShareConfig, exam: Exam): Promise<"shared" | "copied" | "cancelled"> {
  const text = inviteText(cfg, exam);
  if (Platform.OS === "web") {
    const nav = typeof navigator !== "undefined" ? navigator : undefined;
    if (nav?.share) {
      try { await nav.share({ text }); return "shared"; } catch (e) { if ((e as Error)?.name === "AbortError") return "cancelled"; }
    }
    try { await nav?.clipboard?.writeText(text); } catch { await Clipboard.setStringAsync(text); }
    return "copied";
  }
  try {
    const r = await Share.share({ message: text });
    return r.action === Share.dismissedAction ? "cancelled" : "shared";
  } catch {
    await Clipboard.setStringAsync(text);
    return "copied";
  }
}
