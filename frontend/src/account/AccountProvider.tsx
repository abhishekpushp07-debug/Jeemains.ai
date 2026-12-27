// Accounts state (pockets b, k, l, x): the guest identity, the session token in secure storage (web: local storage),
// the signed-in account, and the exam kept in step with the account. A dead session falls back quietly to guest.
import { PinNotice } from "@/src/account/PinNotice";
import { turnOff as turnOffReminder } from "@/src/reminder/night";
import { createContext, startTransition, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";

import { AccountInfo, call } from "@/src/account/api";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { readGuestMarks } from "@/src/witcards/data";
import { readDays } from "@/src/witcards/streak";
import { storage } from "@/src/utils/storage";

const TOKEN_KEY = "wc_session_token"; // secure namespace, plain characters only
const GUEST_KEY = "witcards.guest_id";
const NAME_KEY = "witcards.account_name";
const PHONE_KEY = "witcards.account_phone";

type Result = { ok: true; message?: string } | { ok: false; detail: string; status: number; retryAfter: number };
type Session = { token: string; account: AccountInfo; recovery_code?: string };

type Ctx = {
  ready: boolean;
  account: AccountInfo | null;
  token: string | null;
  guestId: string | null;
  pendingCode: string | null; // shown once on the recovery code screen, then cleared
  clearPendingCode: () => void;
  create: (f: { name: string; phone: string; pin: string; pin2: string }) => Promise<Result>;
  signIn: (f: { phone: string; pin: string }) => Promise<Result>;
  forgotPin: (f: { phone: string; pin: string; pin2: string }) => Promise<Result>;
  changePin: (f: { current_pin: string; pin: string; pin2: string }) => Promise<Result>;
  newCode: (pin: string) => Promise<Result>;
  signOut: () => Promise<void>;
  deleteAccount: (f: { pin: string; confirm: string }) => Promise<Result>;
  notice: string | null; // root (Phase 71): why this phone was signed out (a PIN reset elsewhere)
  clearNotice: () => void;
};

const AccountContext = createContext<Ctx | null>(null);
export const useAccount = () => {
  const ctx = useContext(AccountContext);
  if (!ctx) throw new Error("useAccount outside AccountProvider");
  return ctx;
};

const newGuestId = () => "g-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 12) + Math.random().toString(36).slice(2, 8);

export function AccountProvider({ children }: { children: React.ReactNode }) {
  const { exam, setExam, ready: prefsReady } = usePrefs();
  const [ready, setReady] = useState(false);
  const [account, setAccount] = useState<AccountInfo | null>(null);
  const [guestId, setGuestId] = useState<string | null>(null);
  const [pendingCode, setPendingCode] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const token = useRef<string | null>(null);
  const [tokenState, setTokenState] = useState<string | null>(null);
  const savedExam = useRef<string | null>(null);

  const dropSession = useCallback(async () => {
    token.current = null;
    setTokenState(null);
    savedExam.current = null;
    setAccount(null);
    await Promise.all([storage.secureRemove(TOKEN_KEY), storage.removeItem(NAME_KEY), storage.removeItem(PHONE_KEY)]);
  }, []);

  const keep = useCallback(async (s: Session) => {
    token.current = s.token;
    setTokenState(s.token);
    savedExam.current = s.account.exam;
    setAccount(s.account);
    if (s.account.exam) setExam(s.account.exam); // the account's saved exam wins on any phone (REQ-169)
    await Promise.all([storage.secureSet(TOKEN_KEY, s.token), storage.setItem(NAME_KEY, s.account.name), storage.setItem(PHONE_KEY, s.account.phone_masked)]);
    if (s.recovery_code) setPendingCode(s.recovery_code);
  }, [setExam]);

  // First open: make (or read) the guest identity, then check the saved session.
  useEffect(() => {
    if (!prefsReady) return;
    let alive = true;
    (async () => {
      const stored = await storage.getItem(GUEST_KEY, "");
      let gid: string = typeof stored === "string" ? stored : "";
      if (gid.length < 8) {
        gid = newGuestId();
        await storage.setItem(GUEST_KEY, gid);
      }
      if (!alive) return;
      startTransition(() => setGuestId(gid)); // Phase 106 part 2: the start's follow-up renders run in time slices
      // Phase 71 (REQ-7102): past 5 new guests per network a day the server keeps the guest but never pays its offline rounds; a guest_id
      // in an ok reply (none today) would be adopted
      void call<{ guest_id?: string; reused?: boolean }>("POST", "/guest", { guest_id: gid, ...(exam ? { exam } : {}) }).then(async (r) => {
        const back = r.ok ? r.data?.guest_id : undefined;
        if (alive && back && back !== gid) {
          await storage.setItem(GUEST_KEY, back);
          setGuestId(back);
        }
      });
      const saved = await storage.secureGet(TOKEN_KEY, "");
      if (typeof saved === "string" && saved) {
        token.current = saved;
        const me = await call<AccountInfo>("GET", "/me", undefined, saved);
        if (!alive) return;
        if (me.ok) {
          setTokenState(saved);
          savedExam.current = me.data.exam;
          setAccount(me.data);
          if (me.data.exam) setExam(me.data.exam);
          // P118 REQ-11808: this phone stays signed in after someone reset the PIN by number; it is told and can set a new one
          if (me.data.pin_reset_notice) setNotice("Your PIN was changed by a reset with your number. If this wasn't you, set a new PIN now. Deleting the account is paused for 7 days.");
        } else if (me.status === 401) {
          if (me.detail.startsWith("Your PIN was changed")) setNotice(me.detail); // Phase 71: said once, then a guest again
          await dropSession(); // REQ-175: a guest again
        } else {
          const [name, phone] = await Promise.all([storage.getItem(NAME_KEY, ""), storage.getItem(PHONE_KEY, "")]);
          if (typeof name === "string" && name && typeof phone === "string" && phone) setAccount({ name, phone_masked: phone, exam: null, created_at: "" });
        }
      }
      if (alive) startTransition(() => setReady(true));
    })();
    return () => { alive = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [prefsReady]);

  // A signed-in student's exam is saved to the account (REQ-169).
  useEffect(() => {
    if (!account || !exam || !token.current || savedExam.current === exam) return;
    savedExam.current = exam;
    void call<AccountInfo>("PUT", "/me/exam", { exam }, token.current).then((r) => { if (!r.ok && r.status === 401) void dropSession(); });
  }, [account, exam, dropSession]);

  const fail = useCallback(async (r: { status: number; detail: string; retryAfter: number }, authed: boolean): Promise<Result> => {
    if (authed && r.status === 401 && r.detail === "Session ended") await dropSession();
    return { ok: false, detail: r.detail, status: r.status, retryAfter: r.retryAfter };
  }, [dropSession]);

  const create = useCallback<Ctx["create"]>(async (f) => {
    const r = await call<Session>("POST", "/account/create", { ...f, exam, guest_id: guestId, ...(await readGuestMarks()), story_days: await readDays() });
    if (!r.ok) return fail(r, false);
    await keep(r.data);
    return { ok: true };
  }, [exam, guestId, keep, fail]);

  const signIn = useCallback<Ctx["signIn"]>(async (f) => {
    const r = await call<Session>("POST", "/account/signin", { ...f, exam, guest_id: guestId, ...(await readGuestMarks()), story_days: await readDays() });
    if (!r.ok) return fail(r, false);
    await keep(r.data);
    return { ok: true };
  }, [exam, guestId, keep, fail]);

  const forgotPin = useCallback<Ctx["forgotPin"]>(async (f) => {
    const r = await call<{ message?: string }>("POST", "/account/forgot-pin", f); // Revision 2: no code, no sign-in; "Go to sign in"
    return r.ok ? { ok: true, message: r.data?.message } : fail(r, false); // Phase 71: the message says rewards are held 24 h
  }, [fail]);

  const changePin = useCallback<Ctx["changePin"]>(async (f) => {
    const r = await call("POST", "/account/change-pin", f, token.current);
    if (r.ok) setAccount((a) => (a ? { ...a, pin_reset_notice: false } : a)); // P118: the reset is answered; the old PIN is needed again
    return r.ok ? { ok: true } : fail(r, true);
  }, [fail]);

  const newCode = useCallback<Ctx["newCode"]>(async (pin) => {
    const r = await call<{ recovery_code: string }>("POST", "/account/recovery-code", { pin }, token.current);
    if (!r.ok) return fail(r, true);
    setPendingCode(r.data.recovery_code);
    return { ok: true };
  }, [fail]);

  const signOut = useCallback(async () => {
    const t = token.current;
    await dropSession();
    void turnOffReminder().catch(() => undefined); // Phase 71: the night reminder belongs to the signed-in student
    if (t) void call("POST", "/account/signout", undefined, t);
  }, [dropSession]);

  const deleteAccount = useCallback<Ctx["deleteAccount"]>(async (f) => {
    const r = await call("POST", "/account/delete", f, token.current);
    if (!r.ok) return fail(r, true);
    await dropSession();
    void turnOffReminder().catch(() => undefined);
    return { ok: true };
  }, [dropSession, fail]);

  const clearPendingCode = useCallback(() => setPendingCode(null), []);
  const clearNotice = useCallback(() => setNotice(null), []);

  const value = useMemo(() => ({ ready, account, token: tokenState, guestId, pendingCode, clearPendingCode, create, signIn, forgotPin, changePin, newCode, signOut, deleteAccount, notice, clearNotice }),
    [ready, account, tokenState, guestId, pendingCode, clearPendingCode, create, signIn, forgotPin, changePin, newCode, signOut, deleteAccount, notice, clearNotice]);
  return <AccountContext.Provider value={value}>{children}<PinNotice /></AccountContext.Provider>;
}
