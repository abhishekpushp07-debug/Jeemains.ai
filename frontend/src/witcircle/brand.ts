// The app's own name in what students share and in share cards: "Witcircle" while the owner's name switch (brand) is
// on, "JEELIVE.AI" while it is off; the jeelive.ai website's arena always reads as safe mode, so it stays JEELIVE.AI.
// Read at the moment of sharing. Links stay jeelive.ai: JEE tests and accounts live there.
import { appSwitches } from "@/src/api/client";
import { wcSwitchesOf } from "./exam";

export const brandOn = (): boolean => wcSwitchesOf(appSwitches()).brand;
export const appName = (): string => (brandOn() ? "Witcircle" : "JEELIVE.AI");
/** A share text with the app's name as it is now ("JEELIVE.AI" -> "Witcircle" while the name switch is on). */
export const branded = (text: string): string => (brandOn() ? text.replace(/JEELIVE\.AI/g, "Witcircle") : text);
/** A shared file's name ("JEELIVE-Crown.png" -> "Witcircle-Crown.png" while the name switch is on). */
export const brandedFile = (name: string): string => (brandOn() ? name.replace(/^JEELIVE(?=[-_])/, "Witcircle") : name);
