import AsyncStorage from "@react-native-async-storage/async-storage";
import { BACKEND } from "@/src/api/client";
import { trackingOff } from "@/src/jlTracker";
import type { StoryId } from "./config";

export type TapButton = "open" | "main" | "second" | "card";

/** Counts one story open or button tap on our server (backend/stories.py POST /api/app/stories/tap): only the story,
 *  the button and an owner card's id; no student, no name. Nothing is sent when the student has turned analytics off
 *  (Settings > Privacy keeps "jl_optout"; read here each time, as taps are few, so it is right from the first tap). */
export function countTap(story: StoryId, button: TapButton, card?: string) {
  if (!BACKEND || trackingOff()) return;
  AsyncStorage.getItem("jl_optout").then(off => {
    if (off === "1" || trackingOff()) return;
    return fetch(`${BACKEND}/api/app/stories/tap`, {
      method: "POST", headers: { "Content-Type": "application/json" }, keepalive: true,
      body: JSON.stringify(card ? { story, button, card } : { story, button }),
    });
  }).catch(() => {});
}
