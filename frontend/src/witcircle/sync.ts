// Witcircle: the type on the player's account (GET / PUT /api/rf/wc/type, backend/witcircle.py). The newer choice wins:
// the account's newer one is taken by this phone; this phone's newer one goes to the account. A guest's choice is kept
// on the guest, and moves into the account at sign-in the same way. Offline or without a pass: the phone's choice
// stands and is sent the next time (the next sign-in or app start).
import { useSyncExternalStore } from "react";
import { rf } from "@/src/api/client";
import { adoptType, loadType, studentType, validType } from "./type";

let flight: Promise<void> | null = null;
// The player whose account's type this phone has read (""= none yet). Home asks an existing student their class only
// after that (src/witcircle/ConfirmType.tsx): a choice made on their other phone is never overwritten by a new question.
let synced = "";
const listeners = new Set<() => void>();
const subscribe = (l: () => void) => { listeners.add(l); return () => { listeners.delete(l); }; };
const read = () => synced;
export const useTypeSynced = () => useSyncExternalStore(subscribe, read, read);

export function syncType(uid: string): Promise<void> {
  if (!uid) return Promise.resolve();
  return flight ??= (async () => {
    try {
      await loadType();
      const theirs = validType((await rf<{ type: unknown }>("/wc/type", uid))?.type);
      const mine = studentType();
      if (synced !== uid) { synced = uid; listeners.forEach(l => l()); }
      if (theirs && (!mine || theirs.at > mine.at)) { adoptType(theirs); return; }
      if (mine && (!theirs || mine.at > theirs.at)) {
        const saved = validType((await rf<{ type: unknown }>("/wc/type", uid, { method: "PUT", body: mine }))?.type);
        if (saved) adoptType(saved); // the account kept a newer one (another phone): this phone takes it
      }
    } catch { /* offline, or no pass yet: tried again next time */ }
  })().finally(() => { flight = null; });
}
