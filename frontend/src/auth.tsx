import React, { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
import { AppState } from "react-native";
import { advanceAuthEpoch, ApiError, api, backFromBounce, clearAssetCache, clearRapidAccess, guestPass, moveGuest, post, resetSessionHandle, setAssetAccount, setAuthLostHandler,
  setWebLostHandler, setWebStudent, webSession, webSignOut, webStatus, websiteSignIn, type WebPass } from "@/src/api/client";
import { ARENA } from "@/src/arenaMode";
import { setGuestMode } from "@/src/guestMode";
import { ARENA_NEET } from "@/src/witcircle/arenaExam";
import { storage } from "@/src/utils/storage";
import { draftIndex, discardAllDrafts } from "@/src/drafts";
import { flushDreams, setDreamAccount } from "@/src/dream/store";
import { identify, reset as resetTracker } from "@/src/jlTracker";
import { unlinkPush } from "@/src/push/push";

// A busy or unreachable server is not a signed-out student: the session check retries by itself (honouring the
// server's Retry-After, spread a little so a crowd does not come back at the same second) before showing an error.
const SESSION_RETRIES = [2000, 5000, 10000, 20000];
// The browser arena never keeps a player waiting on the website (the website's point 8): after one quick retry it plays
// as a guest.
const ARENA_RETRIES = [2000];
const transient = (e: any) => e instanceof ApiError && (e.status === 0 || e.status === 408 || e.status === 429 || e.status >= 500);
const pause = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));
// After a session ends by itself the sign-in screen keeps the number, so coming back needs only the PIN.
const LAST_PHONE = "jl_last_phone", ENDED = "jl_session_ended";
const shownPhone = (p: unknown) => { const n = typeof p === "string" ? p.replace(/[^\d+]/g, "") : ""; return /^\+91\d{10}$/.test(n) ? n.slice(3) : n; };
// The account the analytics were last told about in this run (src/jlTracker.ts): told once per sign-in or session
// restore, not again on every return to the app.
let identified = "";

export type User = { id: string; name: string; phone?: string; role: string; exam?: string; access_type?: string; pin_set?: boolean; display_name?: string | null };
/** The name the app shows for a student: the name chosen on jeelive.ai (display_name), or "Learner" when there is none.
 *  The website's `name` field is never shown (owner and website, 28 Nov 2026: the same rule on both sides). */
export const nameOf = (u?: Pick<User, "display_name"> | null) => (typeof u?.display_name === "string" && u.display_name.trim()) || "Learner";
type Ctx = {
  user: User | null; ready: boolean; expired: boolean; sessionError: string; signOutWarning: string;
  lastPhone: string; forgetPhone: () => void;
  signIn: (phone: string, pin: string) => Promise<User>;
  signUp: (phone: string, pin: string, confirm: string) => Promise<User>;
  changePin: (phone: string, pin: string, confirm: string) => Promise<void>;
  signOut: (drafts: "keep" | "discard", serverEnded?: boolean) => Promise<void>;
  checkSession: () => Promise<void>;
  pendingDraftCount: () => Promise<number>;
  /** Rapid Fire as "Guest N", with no account (the sign-in screen's Quiz key). */
  playAsGuest: () => Promise<User>;
};
const AuthContext = createContext<Ctx | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [ready, setReady] = useState(false);
  const [expired, setExpired] = useState(false);
  const [sessionError, setSessionError] = useState("");
  const [signOutWarning, setSignOutWarning] = useState("");
  const [lastPhone, setLastPhone] = useState("");
  const generation = useRef(0), checking = useRef<Promise<void> | null>(null);
  const signedIn = useRef(false), ended = useRef(false);
  // A Rapid Fire guest is in front (see enterGuest below).
  const guest = useRef(false);
  // The browser arena's jeelive.ai student (backend/rf_website.py): `web` while one is in front; `watchWeb` while this
  // browser has a website sign-in to keep an eye on (its student, or a guest while the website is out of reach);
  // `bounced`: this load already asked the website once (contract point 2: one bounce per arena load at most).
  const web = useRef(false), watchWeb = useRef(false), bounced = useRef(backFromBounce);
  const invalidateProbe = useCallback(() => { generation.current++; checking.current = null; }, []);

  const forgetPrivateProfile = useCallback(async (purgeDownloads = false) => {
    // Signing out (purgeDownloads) also removes the phone copy of the dreams; an expired session keeps it to sync later.
    clearAssetCache(purgeDownloads); clearRapidAccess(); setDreamAccount(null, purgeDownloads); signedIn.current = false; setUser(null);
    await storage.removeItem("jl_user");
    // Pending drafts remain partitioned by the original server-issued user ID.
  }, []);
  // A session that ended by itself (7 days unused, or ended by the server): the number stays for the sign-in screen.
  // A fresh install that never had an account here is not "ended"; it just shows sign-in.
  const sessionEnded = useCallback(async (version: number, known = false) => {
    const saved = await storage.getItem<string | null>("jl_user", null);
    if (version !== generation.current) return;
    if (known || saved || ended.current) {
      let phone = await storage.getItem<string | null>(LAST_PHONE, null);
      if (!phone && saved) { // accounts signed in before the number was kept: take it from the saved profile
        try { phone = shownPhone(JSON.parse(saved)?.phone) || null; } catch { phone = null; }
        if (phone) await storage.setItem(LAST_PHONE, phone);
      }
      if (version !== generation.current) return;
      if (phone) setLastPhone(phone);
      ended.current = true; setExpired(true);
      await storage.setItem(ENDED, true);
    }
    await forgetPrivateProfile();
  }, [forgetPrivateProfile]);
  const acceptUser = useCallback(async (u: User, version = generation.current, explicit = false) => {
    if (!u || typeof u.id !== "string" || !u.id) throw new Error("The account response could not be verified. Please sign in again.");
    if (version !== generation.current) return u;
    await storage.setItem("jl_user", JSON.stringify(u));
    if (version !== generation.current) return u;
    if (explicit) await storage.removeItem("jl_signed_out");
    if (ended.current) { ended.current = false; await storage.removeItem(ENDED); }
    if (version !== generation.current) return u;
    signedIn.current = true;
    if (guest.current) { guest.current = false; setGuestMode(false); } // signing in or up: the student's own account (the guest's play moves over, below)
    setAssetAccount(u.id); setDreamAccount(u.id);
    setUser(u); setExpired(false); setSessionError(""); setSignOutWarning(""); setReady(true);
    if (identified !== u.id) { identified = u.id; identify(u.id); } // the website's user id only, never the number
    return u;
  }, []);
  // Rapid Fire guests (backend/rf_guest.py; the owner, 7 Dec 2026): no account, "Guest N", Rapid Fire only. In the app
  // a guest is chosen with the sign-in screen's Quiz key and lasts while the app runs; in the browser arena anyone
  // without a session plays as a guest at once. A guest never asks the website anything (src/guestMode.ts keeps it to
  // Rapid Fire), and nothing the website says about sessions ends a guest.
  const enterGuest = useCallback(async (version: number) => {
    const pass = await guestPass();
    if (version !== generation.current) return null;
    const u: User = { id: pass.user_id, name: pass.guest.name, display_name: pass.guest.name, role: "guest" };
    guest.current = true; setGuestMode(true); signedIn.current = false;
    setUser(u); setExpired(false); setSessionError(""); setReady(true);
    return u;
  }, []);
  // The browser arena's way: no session, so a guest (a guest that cannot be made leaves the sign-in screen, with its Quiz key).
  const arenaGuest = useCallback(async (version: number) => { if (ARENA) await enterGuest(version).catch(() => null); }, [enterGuest]);
  const playAsGuest = useCallback(async () => {
    generation.current++; advanceAuthEpoch();
    const u = await enterGuest(generation.current);
    if (!u) throw Object.assign(new Error("An older request was stopped."), { name: "AbortError" });
    return u;
  }, [enterGuest]);
  const acceptWeb = useCallback(async (pass: WebPass, version: number) => {
    if (version !== generation.current) return;
    setWebStudent(pass.user_id); web.current = true; watchWeb.current = true;
    await acceptUser({ id: pass.user_id, name: pass.user.name, display_name: pass.user.name, role: "student" }, version);
  }, [acceptUser]);
  // That website sign-in ended (signed out there, someone else signed in, PIN changed, blocked, deleted) or could not be
  // checked for a minute: the browser plays as its own guest from now on, with nothing of the student's left in view.
  const leaveWeb = useCallback(async (code: string) => {
    if (!web.current) return;
    generation.current++; advanceAuthEpoch();
    web.current = false; setWebStudent(null); watchWeb.current = code === "unverified";
    clearAssetCache(false); clearRapidAccess(); setDreamAccount(null, false); signedIn.current = false;
    await storage.removeItem("jl_user");
    await arenaGuest(generation.current);
    if (!guest.current) setUser(null);
  }, [arenaGuest]);
  // The browser arena on opening: the website's student if this browser has one, else one silent bounce to the website,
  // else the guest. The website out of reach never blocks the game (contract point 11).
  const arenaSession = useCallback(async (version: number) => {
    if (web.current) return; // the 25-second look keeps a student's sign-in true
    try {
      await acceptWeb(await webSession(), version);
    } catch (error: any) {
      if (version !== generation.current) return;
      const code = error instanceof ApiError ? error.code : undefined;
      if ((code === "no_link" || code === "link_ended") && !bounced.current) {
        bounced.current = true; websiteSignIn("none");
        await pause(8000); // on its way to the website and back; a page that never left plays on as a guest
        if (version !== generation.current) return;
      }
      // Our own server out of reach or busy (not a 401): the 25-second watch asks again and brings the student in.
      watchWeb.current = code === "unverified" || !(error instanceof ApiError && error.status === 401);
      await arenaGuest(version);
      if (version === generation.current && !guest.current && error instanceof ApiError && error.status === 0) setSessionError("Couldn't check your session. Connect to the internet and retry.");
    }
  }, [acceptWeb, arenaGuest]);
  const checkSession = useCallback((): Promise<void> => {
    if (checking.current) return checking.current;
    const version = generation.current;
    const probe = (async () => {
    try {
      if (guest.current) return; // a guest never asks the website about a session
      // The browser arena follows the jeelive.ai sign-in, never a PIN of its own; opened for NEET it plays as a guest at
      // once (the neetlive.ai sign-in is not joined to it: no bounce to jeelive.ai).
      if (ARENA) return ARENA_NEET ? await arenaGuest(version) : await arenaSession(version);
      if (await storage.getItem<boolean>("jl_signed_out", false)) { await arenaGuest(version); return; }
      setSessionError("");
      for (let attempt = 0; ; attempt++) {
        try {
          const s = await api<{ user: User | null }>("/auth/session");
          if (version !== generation.current) return;
          if (s?.user) await acceptUser(s.user, version);
          else { advanceAuthEpoch(); await sessionEnded(version); await arenaGuest(version); }
          return;
        } catch (error: any) {
          const retries = ARENA ? ARENA_RETRIES : SESSION_RETRIES;
          if (version !== generation.current || !transient(error) || attempt >= retries.length) throw error;
          await pause(Math.max(error.retryAfterMs || 0, retries[attempt]) + Math.random() * 1500);
          if (version !== generation.current) return;
        }
      }
    } catch (error: any) {
      if (version === generation.current && error?.name !== "AbortError") {
        if (error instanceof ApiError && error.status === 401) { advanceAuthEpoch(); await sessionEnded(version); }
        else if (error instanceof ApiError && error.status === 429) setSessionError("Abhi bahut students ek saath aa rahe hain. Aapka saved kaam safe hai, thodi der baad Retry dabao.");
        else if (error instanceof ApiError && error.status >= 500) setSessionError("Server abhi busy hai. Aapka account aur saved kaam safe hai, thodi der baad Retry dabao.");
        else setSessionError("Couldn't check your session. Connect to the internet and retry, or sign in below.");
        await arenaGuest(version);
      }
    } finally { if (version === generation.current) setReady(true); }
    })();
    checking.current = probe;
    void probe.finally(() => { if (checking.current === probe) checking.current = null; });
    return probe;
  }, [acceptUser, sessionEnded, arenaGuest, arenaSession]);

  useEffect(() => {
    // The browser arena's look at its jeelive.ai sign-in: every 25 s and whenever the tab is seen again (contract point 8).
    // The NEET arena has no website sign-in to look at.
    if (!ARENA || ARENA_NEET) return;
    let alive = true;
    setWebLostHandler(code => { void leaveWeb(code); });
    const look = async () => {
      if (!alive || !watchWeb.current) return;
      const state = await webStatus();
      if (!alive || state === null) return; // our own server could not be asked: the next look
      if (web.current) { if (state !== "on") await leaveWeb(state); return; }
      if (state === "on") { // the website answers again: the student is back
        const version = ++generation.current; advanceAuthEpoch();
        try { await acceptWeb(await webSession(), version); } catch { /* the next look */ }
      } else if (state !== "unverified") watchWeb.current = false;
    };
    const timer = setInterval(() => void look(), 25000);
    const seen = () => { if (document.visibilityState === "visible") void look(); };
    document.addEventListener("visibilitychange", seen);
    return () => { alive = false; clearInterval(timer); document.removeEventListener("visibilitychange", seen); setWebLostHandler(null); };
  }, [leaveWeb, acceptWeb]);

  useEffect(() => {
    // A cached profile is not proof of authentication; never render it first.
    let mounted = true;
    Promise.resolve().then(() => { if (mounted) void checkSession(); });
    // A guest, and the browser arena's jeelive.ai student (whose sign-in is the website link's, watched above), never lose it here.
    setAuthLostHandler(() => { if (guest.current || web.current) return; invalidateProbe(); setReady(true); void sessionEnded(generation.current, true); });
    const listener = AppState.addEventListener("change", state => { if (state === "active") void checkSession(); });
    return () => { mounted = false; invalidateProbe(); advanceAuthEpoch(); setAuthLostHandler(null); listener.remove(); };
  }, [checkSession, sessionEnded, invalidateProbe]);
  useEffect(() => {
    // The kept number and the "session ended" note survive an app restart until the next sign-in.
    void Promise.all([storage.getItem<string | null>(LAST_PHONE, null), storage.getItem<boolean>(ENDED, false)]).then(([phone, was]) => {
      if (phone) setLastPhone(current => current || phone);
      if (was && !signedIn.current) { ended.current = true; setExpired(true); }
    });
  }, []);

  const authenticate = useCallback(async (path: string, body: { phone: string; pin: string; confirm_pin?: string }) => {
    generation.current++; advanceAuthEpoch();
    const version = generation.current;
    const u = await post<User>(path, body);
    if (version !== generation.current) throw Object.assign(new Error("An older sign-in request was stopped."), { name: "AbortError" });
    generation.current++; advanceAuthEpoch(); // Ignore requests begun mid-login.
    const accepted = await acceptUser(u, generation.current, true);
    const phone = shownPhone(body.phone);
    if (phone) { setLastPhone(phone); await storage.setItem(LAST_PHONE, phone); }
    // This phone's guest play comes along (backend/wc_guest_move.py); a sign-in never waits for it, and a failed try
    // (no line) is tried again at the next sign-in.
    void moveGuest(accepted.id).catch(() => {});
    return accepted;
  }, [acceptUser]);
  const signIn = useCallback((phone: string, pin: string) => authenticate("/auth/phone", { phone, pin }), [authenticate]);
  const signUp = useCallback((phone: string, pin: string, confirm: string) => authenticate("/auth/phone/signup", { phone, pin, confirm_pin: confirm }), [authenticate]);
  const changePin = useCallback(async (phone: string, pin: string, confirm: string) => {
    if (!user) throw new Error("Sign in before changing your PIN.");
    await post("/auth/pin", { phone, new_pin: pin, confirm_pin: confirm });
    // Canonical endpoint rotates cookies and revokes other sessions. Never log out
    // the current session or replace/reset the learner or their academic records.
    const current = await api<User>("/auth/me");
    if (current.id !== user.id) throw new Error("Session identity changed unexpectedly. Please sign in again.");
    await acceptUser(current);
  }, [user, acceptUser]);

  const signOut = useCallback(async (drafts: "keep" | "discard", serverEnded = false) => {
    if (ARENA && web.current) { // the browser's jeelive.ai student: this browser stops being theirs (the website sign-in is the website's)
      await flushDreams();
      generation.current++; advanceAuthEpoch();
      web.current = false; watchWeb.current = false; bounced.current = true; setWebStudent(null);
      await webSignOut();
      await forgetPrivateProfile(true); identified = ""; resetTracker();
      await arenaGuest(generation.current);
      return;
    }
    if (user) await unlinkPush(user.id); // this phone stops getting that account's notifications (at most 3 s)
    await flushDreams(); // the last dream changes go up while the session still works
    generation.current++; advanceAuthEpoch();
    if (user && drafts === "discard") await discardAllDrafts(user.id);
    // Prevent native cookies left after an offline logout from silently signing
    // this installation back in. A successful explicit login removes this guard.
    await storage.setItem("jl_signed_out", true);
    // An account deletion already ended this device's session on the server.
    if (!serverEnded) {
      try { await post("/auth/logout", {}); setSignOutWarning(""); }
      catch { setSignOutWarning("Signed out on this device. Server sign-out couldn't be confirmed while offline."); }
    } else setSignOutWarning("");
    await forgetPrivateProfile(true); await resetSessionHandle(); setExpired(false);
    identified = ""; resetTracker(); // the next events on this phone belong to nobody until someone signs in
    // Signing out on purpose leaves no number behind (a shared phone stays private).
    ended.current = false; setLastPhone("");
    await Promise.all([storage.removeItem(LAST_PHONE), storage.removeItem(ENDED)]);
    await arenaGuest(generation.current); // the browser arena goes back to its Guest number
  }, [user, forgetPrivateProfile, arenaGuest]);
  const forgetPhone = useCallback(() => { setLastPhone(""); void storage.removeItem(LAST_PHONE); }, []);
  const pendingDraftCount = useCallback(async () => user ? (await draftIndex(user.id)).length : 0, [user]);
  const value = useMemo(() => ({ user, ready, expired, sessionError, signOutWarning, lastPhone, forgetPhone, signIn, signUp, changePin, signOut, checkSession, pendingDraftCount, playAsGuest }),
    [user, ready, expired, sessionError, signOutWarning, lastPhone, forgetPhone, signIn, signUp, changePin, signOut, checkSession, pendingDraftCount, playAsGuest]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
export function useAuth() { const ctx = useContext(AuthContext); if (!ctx) throw new Error("useAuth outside AuthProvider"); return ctx; }