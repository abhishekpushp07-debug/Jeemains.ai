// Phase 23: the thin data adapter under the ported arena UI. The ported screens call rf(path, uid, opts) as the
// reference app did; every call goes to Wit Cards' own tested /api/rf server with this device's account or guest id.
import { rf as ownRf, uuid as ownUuid, Who } from "@/src/rapid/api";
import { SHOP_LOOK } from "@/src/jl/rapid/shopLook";

let who: Who = { token: null, guestId: null };
/** Set by useAuth (src/jl/auth.tsx) on every render, so a call always carries the account that is signed in now. */
// Phase 39b: the arena can ask before this phone's guest id exists (a first launch); those calls wait for it instead of
// reaching the server with no player (a 401). Signed-in or guest, every call carries who is playing.
let known: (() => void) | null = null;
let whoKnown = new Promise<void>((r) => { known = r; });
export const setWho = (next: Who) => {
  who = next;
  if (next.token || next.guestId) { known?.(); known = null; }
  else if (!known) whoKnown = new Promise<void>((r) => { known = r; });
};
// Waits for the guest id at most 10 s; then fails like an offline call (the caller's error + Retry), never a 401.
const withWho = <T,>(go: () => Promise<T>): Promise<T> => (who.token || who.guestId ? go()
  : new Promise<void>((ok, no) => {
    const t = setTimeout(() => no(new Error("Network error")), 10000);
    void whoKnown.then(() => { clearTimeout(t); ok(); });
  }).then(go));
export const getWho = () => who;

export const BACKEND = (process.env.EXPO_PUBLIC_BACKEND_URL ?? "") as string;
export const RF_BASE = `${BACKEND}/api/rf`;
export const uuid = ownUuid;

type Method = "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
export function rf<T = any>(path: string, _uid?: string, opts: { method?: string; body?: unknown } = {}): Promise<T> {
  return withWho(() => send<T>(path, opts));
}

function send<T>(path: string, opts: { method?: string; body?: unknown }): Promise<T> {
  const method = (["POST", "PUT", "PATCH", "DELETE"].includes(opts.method || "") ? opts.method : "GET") as Method;
  const body = opts.body as Record<string, any> | undefined;
  // Phase 25 (Store): the old app's Store speaks in item_id and /profile/avatar; ours takes { id, slot, rid } on the same
  // tested routes (one charge per buy, by rid). The /shop read is redrawn in the old app's shape by shopOf.
  if (method === "POST" && path === "/shop/buy") return ownRf<T>(path, who, { method, body: { id: body?.item_id, rid: ownUuid() } });
  if (method === "POST" && path === "/shop/equip") return ownRf<T>(path, who, { method, body: { id: body?.item_id ?? null, slot: body?.slot } });
  if (method === "POST" && path === "/profile/avatar") return ownRf<T>("/shop/equip", who, { method, body: { id: body?.avatar } });
  if (method === "GET" && path === "/shop") return ownRf<any>(path, who).then(shopOf) as Promise<T>;
  if (method === "GET" && path.startsWith("/duels?")) return ownRf<any>(path, who).then(matchesOf) as Promise<T>;
  return ownRf<T>(path, who, { method, body });
}

/** Our /shop in the old app's shape: avatars apart, owned ids, what is equipped, and each item's icon and colours. */
export function shopOf(d: any) {
  const items = (d.items || []) as any[];
  return {
    ...d,
    items: items.filter((i) => i.slot !== "avatar").map((i) => ({ ...SHOP_LOOK[i.id], ...i })),
    avatars: items.filter((i) => i.slot === "avatar").map(({ id, title, rarity, price, gems }) => ({ id, title, rarity, price, gems })),
    owned: items.filter((i) => i.owned).map((i) => i.id),
    equipped: { frame: d.look?.frame ?? null, entry: d.look?.entry ?? null, theme: d.theme ?? null },
    avatar: d.look?.avatar,
  };
}

/** Our match history (/duels) in the old app's row shape: each player's score, won / tie, cup and gang flags. */
export function matchesOf(d: any) {
  return { ...d, items: (d.items || []).map((m: any) => ({
    ...m, won: m.verdict === "win", tie: m.verdict === "tie", cup: m.mode === "cup", team: m.mode === "gang",
    scores: m.players > 2 ? [{ you: true, score: m.score }, ...Array.from({ length: m.players - 1 }, () => ({ you: false, score: 0 }))]
      : [{ you: true, score: m.score }, { you: false, name: m.vs_bot ? "Practice rival" : m.vs || "Rival", score: m.their_score ?? 0 }],
  })) };
}

