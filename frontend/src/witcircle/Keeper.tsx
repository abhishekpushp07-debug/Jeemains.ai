// Witcircle: keeps the student's type on their account (./sync.ts) when someone signs in, a guest starts, or the app
// opens with a session. Draws nothing.
import { useEffect } from "react";
import { useAuth } from "@/src/auth";
import { syncType } from "./sync";

export function WitcircleKeeper() {
  const { user, ready } = useAuth();
  const uid = user?.id;
  useEffect(() => { if (ready && uid) void syncType(uid); }, [ready, uid]);
  return null;
}
