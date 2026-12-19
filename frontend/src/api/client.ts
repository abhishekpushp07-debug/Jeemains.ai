import { AppState, Platform } from "react-native";
import * as Crypto from "expo-crypto";
import Constants from "expo-constants";
import { storage } from "@/src/utils/storage";
import { PrivateAssetQueue } from "@/src/assets/PrivateAssetQueue";
import { Image as ExpoImage } from "expo-image";
import { clearImageGrants, imageGrant, registerImageGrants } from "@/src/assets/assetGrants";
import { configureImageDisk, purgeImageDisk } from "@/src/assets/deviceCache/cache";
import { ImageResponse, loadOriginalImage } from "@/src/assets/imageDownload";
import { resources } from "@/src/resourceCache";
import { requestDeadline, RequestDeadlineError } from "./requestDeadline";
import { ARENA } from "@/src/arenaMode";
import { isGuestId } from "@/src/guestMode";
import { ARENA_NEET } from "@/src/witcircle/arenaExam";
import { wcHeaders } from "@/src/witcircle/build";
import { WC_EXAM } from "@/src/witcircle/shown";
import { noteAccountSite } from "./accountSite";

// Every platform talks to jeelive.ai through our thin pass-through proxy: browsers cannot carry jeelive.ai
// cookies cross-origin, and some phones cannot reach jeelive.ai directly ("Connection interrupted" at sign-in).
// The proxy keeps this device's jeelive.ai cookies in a server-side jar named by the X-JL-Sid handle.
const WEB = Platform.OS === "web";
const SURFACE = Platform.OS === "ios" ? "ios" : Platform.OS === "android" ? "android" : "web";
const extra = Constants.expoConfig?.extra;
const CANONICAL_API = (extra?.jeeliveApi || process.env.EXPO_PUBLIC_JEELIVE_API) as string;
// The browser arena is served by our own server, so it always talks to the server it came from.
export const BACKEND = (ARENA ? window.location.origin : extra?.backendUrl || process.env.EXPO_PUBLIC_BACKEND_URL) as string;
// A build made without its server address fails every request the same way as being offline: say which it is.
const NO_SERVER = "This app build is missing its server address. Please install the latest build.";
const offline = (message: string) => new ApiError(BACKEND ? message : NO_SERVER, 0);
const BASE = `${BACKEND}/api/jl`;
// The app's NEET section signs in and signs up with NeetLive's number + PIN (backend jl_sites.py): a NEET run asks our
// server for NeetLive. A session already signed in stays on its own website, whatever is asked.
const ASK_SITE: Record<string, string> = !ARENA && WC_EXAM === "NEET" ? { "X-JL-Site": "neetlive" } : {};
export const websiteHomeUrl = () => new URL("/", CANONICAL_API).href;
/** Where the browser arena's "Back" and Home go: neetlive.ai for the NEET arena (src/witcircle/arenaExam.ts), else jeelive.ai. */
export const arenaHomeUrl = () => (ARENA_NEET ? "https://neetlive.ai/" : websiteHomeUrl());
export const RF_BASE = `${BACKEND}/api/rf`;

export const uuid = () => Crypto.randomUUID();

export class ApiError extends Error {
  status: number;
  retryAfterMs: number;
  code?: string;
  // The whole refusal as the website wrote it (pack v7 §2.7: its new end time and clock, the question it names).
  info?: Record<string, any>;
  constructor(message: string, status = 0, retryAfterMs = 0, code?: string, info?: Record<string, any>) {
    super(message);
    this.status = status;
    this.retryAfterMs = retryAfterMs;
    this.code = code;
    this.info = info;
  }
}

// The handle unlocks this device's cookie jar, so on a phone it lives in the Keychain.
const SID_KEY = "jl_sid", SID_AFTER_UNLOCK = "jl_sid_after_unlock";
let sid: string | null = null;
let sidFlight: Promise<string> | null = null;
// A handle written by an older build could be read only while the iPhone is unlocked: written once more while the app is
// on screen, it can be read after the phone's first unlock too, so the background run (src/offline/background.ts) works
// with the phone locked (owner, 28 Nov 2026). Only a handle that really is in the Keychain is written again.
async function keepHandleReadableLocked(found: string) {
  if (await storage.getItem<boolean>(SID_AFTER_UNLOCK, false) || await storage.secureGet<string | null>(SID_KEY, null) !== found) return;
  if (await storage.secureSet(SID_KEY, found)) await storage.setItem(SID_AFTER_UNLOCK, true);
}
async function sessionHandle() {
  if (sid) return sid;
  if (!sidFlight) sidFlight = (async () => {
    // A phone whose Keychain refuses the write keeps it in app storage, so it is not signed out on every launch.
    const found = (WEB ? null : await storage.secureGet<string | null>(SID_KEY, null)) || await storage.getItem<string | null>(SID_KEY, null);
    if (!found) {
      // Off screen (the phone's background run, a locked iPhone) the Keychain may refuse to be read: a new handle made
      // then would sign this phone out. A handle is made only while the app is on screen (a first launch simply retries).
      if (!WEB && AppState.currentState !== "active") throw offline("Connection interrupted. Please try again.");
      sid = uuid(); if (WEB || !await storage.secureSet(SID_KEY, sid)) await storage.setItem(SID_KEY, sid);
      return sid;
    }
    sid = found;
    if (!WEB) {
      if (AppState.currentState === "active") void keepHandleReadableLocked(found);
      else { const seen = AppState.addEventListener("change", state => { if (state === "active") { seen.remove(); void keepHandleReadableLocked(found); } }); }
    }
    return sid;
  })().finally(() => { sidFlight = null; });
  return sidFlight;
}
// Whether this phone's signed-in account may open the Witcircle control room (the website's own admin check, asked by
// the server with this phone's website session; backend/wc_control.py). Any trouble reads as "no".
export async function mayOpenControlRoom(): Promise<boolean> {
  try {
    const r = await fetch(`${BACKEND}/api/owner/witcircle/me`, { headers: { "X-JL-Sid": await sessionHandle() } });
    return r.ok && (await r.json())?.owner === true;
  } catch {
    return false;
  }
}
export async function resetSessionHandle() {
  sid = null;
  noteAccountSite(null); // the next session says its website again
  if (!WEB) await storage.secureRemove(SID_KEY);
  await storage.removeItem(SID_KEY);
}

async function headers(json: boolean) {
  const h: Record<string, string> = { Accept: "application/json", ...wcHeaders(), ...ASK_SITE };
  if (json) h["Content-Type"] = "application/json";
  h["X-JL-Sid"] = await sessionHandle();
  h["X-JL-Surface"] = SURFACE; // the server passes it on only for sign-up, test start and submit (jl_proxy.py)
  return h;
}

let authEpoch = 0, tokenRevision = 0;
export const advanceAuthEpoch = () => { authEpoch++; };
const requireEpoch = (epoch: number) => {
  if (epoch !== authEpoch) throw Object.assign(new Error("An older session request was stopped."), { name: "AbortError" });
};
let refreshing: { epoch: number; promise: Promise<boolean> } | null = null;
// GET /auth/session may rotate the same cookie as POST /auth/refresh. Keep
// those exchanges ordered; ordinary lists/images remain fully concurrent.
let rotationTail: Promise<unknown> = Promise.resolve();
function rotateSession<T>(epoch: number, run: () => Promise<T>): Promise<T> {
  const operation = rotationTail.then(() => { requireEpoch(epoch); return run(); });
  rotationTail = operation.catch(() => {});
  return operation;
}
async function awaitRecovery<T>(operation: Promise<T>, signal?: AbortSignal): Promise<T> {
  // Cancel this waiter, not a renewal shared with another visible screen.
  try { return await requestDeadline(() => operation, 32000, signal); }
  catch (error) {
    if (error instanceof RequestDeadlineError) throw new ApiError("Account verification is taking longer than usual. Please retry.", 503);
    throw error;
  }
}
async function boundedAuthFetch(url: string, options: RequestInit, ms = 32000, message = "Account service is taking longer than usual. Please try again."): Promise<Response> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), ms);
  try { return await fetch(url, { ...options, signal: controller.signal }); }
  catch (error: any) {
    if (controller.signal.aborted) throw new ApiError(message, 503);
    throw error;
  } finally { clearTimeout(timeout); }
}
let onAuthLost: (() => void) | null = null;
export const setAuthLostHandler = (fn: (() => void) | null) => (onAuthLost = fn);

function refresh(): Promise<boolean> {
  const epoch = authEpoch;
  const revision = tokenRevision;
  if (!refreshing || refreshing.epoch !== epoch) {
    const flight = { epoch, promise: Promise.resolve(false) };
    refreshing = flight;
    flight.promise = rotateSession(epoch, async () => {
      try {
        if (revision !== tokenRevision) return true; // queued session check already renewed access
        const h = await headers(true);
        const { r, body } = await requestDeadline(async signal => {
          const r = await fetch(BASE + "/auth/refresh", { method: "POST", credentials: "include", headers: h, body: "{}", signal });
          const body = await r.json().catch(() => null);
          return { r, body };
        }, 32000);
        requireEpoch(epoch);
        if (r.headers.get("content-type")?.includes("text/html")) throw new ApiError("Account verification is temporarily unavailable. Please retry.", 503);
        if (r.ok && body && typeof body === "object" && !Array.isArray(body)) { tokenRevision++; return true; }
        const rejection = body?.error?.message || body?.detail;
        if (r.status === 401 && typeof rejection === "string" && rejection.trim()) return false;
        // Empty/malformed/intermediary401 is not proof that the cookie expired.
        throw new ApiError("Your session could not be renewed right now. Please retry; your saved work is safe.", 503, retryAfter(r));
      } catch (error: any) {
        requireEpoch(epoch);
        if (error instanceof ApiError) throw error;
        throw new ApiError("Connection interrupted while checking your account. Please retry.", 503);
      }
    }).finally(() => { if (refreshing === flight) refreshing = null; });
  }
  return refreshing.promise;
}

const retryAfter = (r: Response) => {
  const hint = r.headers.get("Retry-After");
  if (!hint) return 0;
  const n = Number(hint);
  const ms = Number.isFinite(n) ? n * 1000 : Date.parse(hint) - Date.now();
  return Number.isFinite(ms) ? Math.max(0, ms) : 0;
};

/** Forgot PIN: our server sets the new PIN for this number (no OTP, by the owner's choice). */
export async function resetForgottenPin(phone: string, pin: string, confirm: string) {
  // The session handle tells our server which website a signed-in account is on (backend pin_reset.py, jl_sites.py).
  const handle = await sessionHandle().catch(() => "");
  const res = await boundedAuthFetch(`${BACKEND}/api/account/forgot-pin`, {
    method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json", ...ASK_SITE, ...(handle ? { "X-JL-Sid": handle } : {}) },
    body: JSON.stringify({ phone, new_pin: pin, confirm_pin: confirm }),
  }).catch(error => { throw error instanceof ApiError ? error : offline("Connection interrupted. Please try again."); });
  if (res.ok) return;
  const data = await res.json().catch(() => null);
  throw new ApiError(typeof data?.detail === "string" ? data.detail : "Couldn't set your new PIN. Please try again.", res.status, retryAfter(res));
}

export type DeletionReceipt = { request_id: string; state: string; requested_at: string; due_at: string; completed_at: string | null; rapid_fire_erased: boolean; website_account: "pending" | "deleted" | "kept"; signed_out: boolean };
/** Delete my account: the website checks the number + PIN; when signed in here, the number must be this account's. */
export async function requestAccountDeletion(phone: string, pin: string, userId?: string): Promise<DeletionReceipt> {
  let token = "";
  // Signed in here: the server must be able to check that the number is this account's. Only an account that is
  // already being deleted (403) goes ahead without it, so a retry after a lost answer still gets its receipt.
  if (userId) token = await rapidAccess(userId).catch(error => {
    if (error instanceof ApiError && error.status === 403) return "";
    throw new ApiError("Couldn't confirm the account signed in here. Nothing was deleted. Please try again.", error instanceof ApiError ? error.status : 0);
  });
  // This phone's session handle and the website it asks for: a NeetLive account is checked and deleted on NeetLive.
  const handle = await sessionHandle().catch(() => "");
  const res = await boundedAuthFetch(`${BACKEND}/api/account/delete-request`, {
    method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json", ...ASK_SITE, ...(handle ? { "X-JL-Sid": handle } : {}), ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: JSON.stringify({ phone, pin, confirm: "DELETE" }),
  }, 45000, "Deletion is taking longer than usual. Try again: it is safe, nothing is deleted twice.").catch(error => { throw error instanceof ApiError ? error : offline("Connection interrupted. Nothing was deleted. Please try again."); });
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(typeof data?.detail === "string" ? data.detail : "Couldn't finish. Nothing was deleted. Please try again.", res.status, retryAfter(res));
  return data as DeletionReceipt;
}

export type RawResult<T> = { status: number; data: T; retryAfterMs: number };

/** A student never sees a server's own trouble text (for example the website's Cloudflare "520" page). */
export const WEBSITE_BUSY = "The website is not answering right now. Your saved work is safe. Please try again in a moment.";
const TECHNICAL = /cloudflare|origin (web )?server|malformed|bad gateway|gateway time|upstream|traceback|exception|internal server error|<html/i;
export function plainMessage(status: number, message: string) {
  if (status >= 500 && status !== 503) return WEBSITE_BUSY;
  return TECHNICAL.test(message) ? WEBSITE_BUSY : message;
}

let validation: { epoch: number; promise: Promise<boolean> } | null = null;
async function confirmSessionEnded(epoch: number): Promise<boolean> {
  requireEpoch(epoch);
  if (!validation || validation.epoch !== epoch) {
    const flight = { epoch, promise: Promise.resolve(false) };
    validation = flight;
    flight.promise = apiRaw<{ user: { id: string } | null }>("/auth/session", {}, false, epoch)
      .then(result => result.data.user === null)
      .catch(error => { if (error instanceof ApiError && error.status === 401) return true; throw error; })
      .finally(() => { if (validation === flight) validation = null; });
  }
  const ended = await validation.promise;
  requireEpoch(epoch);
  return ended;
}
async function recoverUnauthorized(epoch: number, revision: number, retry: boolean, signal?: AbortSignal) {
  requireEpoch(epoch);
  if (retry && (revision !== tokenRevision || await awaitRecovery(refresh(), signal))) { requireEpoch(epoch); return true; }
  if (await awaitRecovery(confirmSessionEnded(epoch), signal)) { requireEpoch(epoch); advanceAuthEpoch(); onAuthLost?.(); }
  return false;
}

export async function apiRaw<T = any>(path: string, opts: { method?: string; body?: unknown; signal?: AbortSignal } = {}, retry = true, epoch = authEpoch): Promise<RawResult<T>> {
  requireEpoch(epoch);
  const revision = tokenRevision;
  const method = opts.method || "GET";
  const body = opts.body === undefined ? (method === "GET" ? undefined : "{}") : JSON.stringify(opts.body);
  let res: Response;
  let payload: any = null;
  try {
    // Account-scoped JSON freshness is controlled by our explicit cache, never
    // a browser HTTP cache shared across different X-JL-Sid sessions.
    const options = { method, body, credentials: "include" as const, headers: await headers(body !== undefined), signal: opts.signal,
      ...(WEB ? { cache: "no-store" as const } : {}) };
    // Supplying a cancellation signal must not disable the request deadline.
    // Keep it active through JSON consumption, including slow/chunked bodies.
    const receive = () => requestDeadline(async signal => {
      requireEpoch(epoch);
      const response = await fetch(BASE + path, { ...options, signal });
      const told = response.headers.get("x-jl-site"); // the website this account is on (./accountSite.ts)
      if (told) noteAccountSite(told);
      const data = response.status === 204 ? null : await response.json().catch(() => {
        if (response.ok) throw new ApiError("The server response was incomplete. Please retry.", 503);
        return null;
      });
      const inner = data?.meta?.api_version ? data.data : data;
      if (path === "/auth/session" && response.ok && typeof inner?.user?.id === "string" && inner.user.id) {
        requireEpoch(epoch); tokenRevision++;
      }
      return { response, data };
    }, 32000, opts.signal);
    const received = path === "/auth/session" ? await awaitRecovery(rotateSession(epoch, receive), opts.signal) : await receive();
    res = received.response; payload = received.data;
  } catch (e: any) {
    if (e?.name === "AbortError") throw e;
    if (e instanceof RequestDeadlineError) throw new ApiError("The server is taking longer than usual. Please try again. Your last saved work is safe.", 503);
    if (e instanceof ApiError) throw e;
    throw offline("Connection interrupted. Your last saved work is safe. Please try again.");
  }
  requireEpoch(epoch);
  const data = payload && Object.prototype.hasOwnProperty.call(payload, "data") && payload.meta?.api_version ? payload.data : payload;
  const credentialSubmission = ["/auth/phone", "/auth/phone/signup", "/auth/login", "/auth/pin"].includes(path);
  if (path === "/auth/session") {
    if (res.ok && (!data || !Object.prototype.hasOwnProperty.call(data, "user") || (data.user !== null && (!data.user || typeof data.user.id !== "string" || !data.user.id)))) {
      throw new ApiError("Your session response could not be verified. Please retry.", 503);
    }
    const denial = payload?.error?.message || payload?.detail;
    if (res.status === 401 && (typeof denial !== "string" || !denial.trim())) throw new ApiError("Account verification is temporarily unavailable. Please retry.", 503);
    // /auth/session can return HTTP200 + user:null when only access has expired.
    // Give the canonical refresh cookie one chance before forgetting the account.
    if (retry && (res.status === 401 || (res.ok && data.user === null)) && await awaitRecovery(refresh(), opts.signal)) return apiRaw<T>(path, opts, false, epoch);
  }
  const refreshable = !credentialSubmission && !["/auth/refresh", "/auth/logout", "/auth/session"].includes(path);
  if (res.status === 401 && refreshable) {
    if (await recoverUnauthorized(epoch, revision, retry, opts.signal)) return apiRaw<T>(path, opts, false, epoch);
  }
  if (!res.ok) {
    const d = payload?.error?.message || payload?.detail;
    const msg = typeof d === "string" ? d : Array.isArray(d) ? d.map((x: any) => x.msg).join(". ") : "This request could not finish. Please try again.";
    const refusal = payload?.error && typeof payload.error === "object" && !Array.isArray(payload.error) ? payload.error : undefined;
    throw new ApiError(plainMessage(res.status, msg), res.status, retryAfter(res), payload?.error?.code, refusal);
  }
  return { status: res.status, data, retryAfterMs: retryAfter(res) };
}

export const api = async <T = any>(path: string, opts: { method?: string; body?: unknown; signal?: AbortSignal } = {}) => (await apiRaw<T>(path, opts)).data;
export const post = <T = any>(path: string, body: unknown = {}) => api<T>(path, { method: "POST", body });
export const put = <T = any>(path: string, body: unknown) => api<T>(path, { method: "PUT", body });
export const del = <T = any>(path: string) => api<T>(path, { method: "DELETE", body: {} });

/** A signed-in file made by the website (the analysis report PDF, the scorecard photo). */
export async function apiBytes(path: string, retry = true, epoch = authEpoch): Promise<Uint8Array> {
  requireEpoch(epoch);
  const revision = tokenRevision;
  const h = await headers(false);
  h.Accept = "*/*";
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), 60000);
  try {
    const res = await fetch(BASE + path, { credentials: "include", headers: h, signal: ctl.signal });
    requireEpoch(epoch);
    if (res.status === 401 && await recoverUnauthorized(epoch, revision, retry)) return apiBytes(path, false, epoch);
    if (!res.ok) throw new ApiError("File abhi nahi ban paayi. Thodi der mein dobara try karo.", res.status, retryAfter(res));
    return new Uint8Array(await res.arrayBuffer());
  } catch (e: any) {
    if (e instanceof ApiError || (e?.name === "AbortError" && !ctl.signal.aborted)) throw e;
    throw offline(ctl.signal.aborted ? "Network kamzor hai. Dobara try karo." : "Connection interrupted. Please try again.");
  } finally { clearTimeout(timer); }
}

// Protected original bytes: bounded memory-only cache + priority/dedup queue.
// On web use Blob URLs to avoid base64 conversion/copies; native stays in RAM.
async function fetchPrivateAsset(path: string, signal: AbortSignal, extraHeaders: Record<string, string> = {}, retry = true, epoch = authEpoch): Promise<ImageResponse> {
  requireEpoch(epoch);
  const revision = tokenRevision;
  if (!/^\/attempts\/[^/]+\/questions\/[^/]+\/asset\/(question|solution|piece)\/\d+(\?(score_version=[^&]+(&format=webp)?|format=webp))?$/.test(path)) throw new ApiError("Unsupported private image path.");
  const h = await headers(false);
  h.Accept = "image/png,image/*";
  Object.assign(h, extraHeaders);
  const ctl = new AbortController();
  const stop = () => ctl.abort();
  signal.addEventListener("abort", stop, { once: true });
  if (signal.aborted) ctl.abort();
  const timer = setTimeout(stop, 25000);
  try {
    const res = await fetch(BASE + path, { credentials: "include", headers: h, signal: ctl.signal });
    requireEpoch(epoch);
    if (res.status === 401) {
      if (await recoverUnauthorized(epoch, revision, retry, signal)) return fetchPrivateAsset(path, signal, extraHeaders, false, epoch);
    }
    if (!res.ok && res.status !== 304) throw new ApiError(res.status === 429 ? "Image service is busy. Wait a moment and retry." : "The original image could not load. Retry.", res.status, retryAfter(res));
    const bytes = res.status === 304 ? new Uint8Array() : new Uint8Array(await res.arrayBuffer());
    if (signal.aborted || ctl.signal.aborted) throw Object.assign(new Error("Image loading stopped."), { name: "AbortError" });
    return { status: res.status, headers: res.headers, bytes };
  } catch (e) {
    if (signal.aborted || (e as any)?.name === "AbortError" || e instanceof ApiError) throw e;
    throw new ApiError("Image connection interrupted. Tap retry when online.", 0);
  } finally { clearTimeout(timer); signal.removeEventListener("abort", stop); }
}
export const privateAssets = new PrivateAssetQueue((path, signal) => loadOriginalImage(path, signal, fetchPrivateAsset), 6, 48 * 1024 * 1024, path => !!imageGrant(path));
let assetOwner: string | null = null;
export const getAssetAccount = () => assetOwner;
let assetEpoch = 0;
export const getAssetEpoch = () => assetEpoch;
const scopeListeners = new Set<() => void>();
export const onAssetScopeReset = (listener: () => void) => { scopeListeners.add(listener); return () => { scopeListeners.delete(listener); }; };
function resetImageMemory() { assetEpoch++; privateAssets.pause(); clearImageGrants(); scopeListeners.forEach(fn => fn()); void ExpoImage.clearMemoryCache().catch(() => {}); }
privateAssets.pause();
export const clearAssetCache = (purgeDisk = false) => { assetOwner = null; resources.clear(); resetImageMemory(); if (purgeDisk) purgeImageDisk(); };
// How much of the website's new picture way is used (0 = none; steps 2 to 5, see backend/app_switches.py) is said by
// our own server: the owner's switch, changed without a new app build. Until its answer arrives, and whenever it
// cannot be read, pictures load exactly as they always have.
let pictureStep = 0, switchesAsked = false, switchFlight: Promise<void> = Promise.resolve();
// The whole answer, for a part of the app that has a switch of its own (src/matched/gate.tsx): null until it arrives.
let switches: Record<string, unknown> | null = null;
const switchListeners = new Set<() => void>();
export const appSwitches = () => switches;
export const onAppSwitches = (listener: () => void) => { switchListeners.add(listener); return () => { switchListeners.delete(listener); }; };
/** `again` = ask once more although it was already answered (an app that stayed open for a long time). The promise
 *  settles when the answer has arrived or could not be had (it never rejects). */
export function askSwitches(again = false): Promise<void> {
  if ((switchesAsked && !again) || !BACKEND) return switchFlight;
  switchesAsked = true;
  return switchFlight = fetch(`${BACKEND}/api/app/switches`, { headers: wcHeaders() }).then(r => (r.ok ? r.json() : Promise.reject(r.status)))
    .then(s => {
      const step = Number(s?.pictures); pictureStep = Number.isInteger(step) && step >= 2 ? step : 0;
      if (s && typeof s === "object") { switches = s; switchListeners.forEach(listener => { try { listener(); } catch { /* a listener's trouble is its own */ } }); }
    }, () => { switchesAsked = false; }); // not answered: asked again with the next paper
}
export const setAssetAccount = (uid: string) => {
  if (assetOwner !== uid) { resources.clear(); resetImageMemory(); configureImageDisk(uid, CANONICAL_API); }
  assetOwner = uid; privateAssets.resume(); askSwitches();
};
export const registerAssetManifest = (id: string, rows: any[], solutions: boolean, version = "original", renew = false) => {
  askSwitches();
  if (assetOwner) registerImageGrants(id, rows, solutions, version, path => privateAssets.invalidate(path), renew, pictureStep);
};
export const assetDataUri = (path: string) => privateAssets.get(path, 100);

// Rapid Fire (JEELIVE companion service)
let rfGrant: { token: string; uid: string; until: number } | null = null;
let grantFlight: Promise<string> | null = null;
let rfGeneration = 0;
export function clearRapidAccess() {
  const old = rfGrant;
  rfGrant = null; rfGeneration++;
  if (old) void fetch(RF_BASE + "/access/revoke", { method: "POST", headers: { Authorization: `Bearer ${old.token}` } }).catch(() => {});
}
// Rapid Fire guests (backend/rf_guest.py; the owner, 7 Dec 2026): no account, "Guest N". This device keeps the guest's
// secret (the Keychain on a phone, app storage in a browser; never in a link or a log). The same secret brings back the
// same guest and Guest number, also after a sign-out; a guest the server no longer knows is made anew. Two tabs of one
// browser wait for each other here, so they share one guest.
const GUEST_KEY = "rf_guest_secret";
export type GuestPass = { token: string; user_id: string; expires_at: string; guest: { n: number; name: string } };
let guestFlight: Promise<GuestPass> | null = null;
const keptGuest = async () => (WEB ? null : await storage.secureGet<string | null>(GUEST_KEY, null)) || await storage.getItem<string | null>(GUEST_KEY, null);
async function askGuest(body: { secret?: string }) {
  const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 15000);
  try { return await fetch(RF_BASE + "/guest", { method: "POST", signal: ctl.signal, headers: { "Content-Type": "application/json", ...wcHeaders() }, body: JSON.stringify(body) }); }
  catch { throw new ApiError(ctl.signal.aborted ? "Rapid Fire is taking too long. Check your connection and retry." : "You're offline. Rapid Fire needs a connection to start.", 0); }
  finally { clearTimeout(timer); }
}
const oneTab = <T>(run: () => Promise<T>): Promise<T> => {
  const locks = WEB && typeof navigator !== "undefined" ? (navigator as any).locks : null;
  return locks?.request ? locks.request("jl-rf-guest", run) : run();
};
export function guestPass(): Promise<GuestPass> {
  return guestFlight ??= oneTab(async () => {
    const kept = await keptGuest();
    let res = await askGuest(kept ? { secret: kept } : {});
    if (res.status === 401 && kept) res = await askGuest({});
    const pass = await res.json().catch(() => null);
    if (!res.ok || typeof pass?.token !== "string" || !isGuestId(pass?.user_id)) throw new ApiError(typeof pass?.detail === "string" ? pass.detail : "Quiz abhi shuru nahi ho saka. Retry dabao.", res.status, retryAfter(res));
    if (typeof pass.secret === "string" && (WEB || !await storage.secureSet(GUEST_KEY, pass.secret))) await storage.setItem(GUEST_KEY, pass.secret);
    rfGrant = { token: pass.token, uid: pass.user_id, until: Date.parse(pass.expires_at) };
    return { token: pass.token, user_id: pass.user_id, expires_at: pass.expires_at, guest: pass.guest };
  }).finally(() => { guestFlight = null; });
}
// A guest's play moves to the account at sign-in (backend/wc_guest_move.py): this phone's guest secret, sent once with
// the student's own grant. The server moves a guest once, into one account, within its caps; asking again is harmless.
export type GuestMove = { moved: boolean; why?: string; already?: boolean; gives?: { xp: number; coins: number; coins_kept_with_guest: number; diamonds: Record<string, number>; items: string[]; freezes?: number } };
export const GUEST_MOVED = "wc_guest_moved"; // what came across, for the lobby's one-time note (src/rapid/GuestMoved.tsx)
const movedListeners = new Set<() => void>();
/** Called when a move has just been written for the lobby note (an open lobby reads it at once). */
export function onGuestMoved(cb: () => void): () => void {
  movedListeners.add(cb);
  return () => { movedListeners.delete(cb); };
}
export async function moveGuest(userId: string): Promise<GuestMove | null> {
  if (ARENA || !userId || isGuestId(userId)) return null; // the browser arena is jeelive.ai's own, as before
  const secret = await keptGuest();
  if (!secret) return null;
  const out = await rf<GuestMove>("/guest/move", userId, { method: "POST", body: { secret } });
  if (out?.moved && !out.already && out.gives) {
    await storage.setItem(GUEST_MOVED, JSON.stringify(out.gives));
    movedListeners.forEach((cb) => cb());
  }
  return out;
}
// The browser arena follows the jeelive.ai sign-in (backend/rf_website.py; website contract docs/app_reply_rf_v2). At most
// one top-level visit to the website (a "bounce") per arena load: a signed-in student comes back as themselves, anybody
// else plays as their guest. This page never sees the website's code or link id; only our server does, and the browser
// keeps just an httpOnly cookie naming its session there.
export type WebState = "on" | "link_ended" | "unverified" | "no_link";
export type WebPass = { token: string; user_id: string; expires_at: string; user: { id: string; name: string } };
let webUid: string | null = null;
export const setWebStudent = (uid: string | null) => { webUid = uid; };
let webLost: ((code: string) => void) | null = null;
export const setWebLostHandler = (handler: ((code: string) => void) | null) => { webLost = handler; };
// This load came straight back from a bounce: our server says so with a 60-second note (backend/rf_website.py, read
// and dropped here once), so no second bounce now (contract point 2). A browser that keeps no cookies never bounces
// (it could not hold a sign-in anyway), so it can never go round and round.
export const backFromBounce = (() => {
  if (!ARENA || typeof document === "undefined") return false;
  if (typeof navigator !== "undefined" && navigator.cookieEnabled === false) return true;
  const back = /(?:^|;\s*)jl_rf_back=1(?:;|$)/.test(document.cookie);
  if (back) document.cookie = "jl_rf_back=; Max-Age=0; path=/api/arena; secure; samesite=lax";
  return back;
})();
/** A top-level visit to the website and back (never fetch, iframe or popup: Safari sends the website's cookie only so).
 *  The NEET arena (src/witcircle/arenaExam.ts) follows neetlive.ai's sign-in on doors of its own (backend rf_website.py). */
const WEB_DOORS = ARENA_NEET ? "/nlweb" : "/web";
export function websiteSignIn(prompt: "none" | "login" | "signup", next = window.location.pathname) {
  window.location.assign(`${BACKEND}/api/arena/${ARENA_NEET ? "neetlive" : "website"}-connect?${new URLSearchParams({ prompt, next }).toString()}`);
}
async function webFetch(path: string, method = "GET") {
  const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 10000);
  try { return await fetch(RF_BASE + path, { method, credentials: "include", cache: "no-store", signal: ctl.signal }); }
  catch { throw new ApiError(ctl.signal.aborted ? "Rapid Fire is taking too long. Check your connection and retry." : "You're offline. Rapid Fire needs a connection to start.", 0); }
  finally { clearTimeout(timer); }
}
/** The browser's jeelive.ai student and a Rapid Fire grant, or an ApiError whose code says why not. */
export async function webSession(): Promise<WebPass> {
  const res = await webFetch(`${WEB_DOORS}/session`);
  const data = await res.json().catch(() => null);
  if (!res.ok || typeof data?.token !== "string" || typeof data?.user_id !== "string") {
    if (res.status === 401 && webUid) webLost?.(data?.code || "link_ended");
    throw new ApiError(typeof data?.detail === "string" ? data.detail : `Rapid Fire could not check your ${ARENA_NEET ? "neetlive.ai" : "jeelive.ai"} sign-in.`, res.status, retryAfter(res), data?.code);
  }
  rfGrant = { token: data.token, uid: data.user_id, until: Date.parse(data.expires_at) };
  return data as WebPass;
}
/** The tab's own look, at least every 25 s (null: our server could not be asked this time). */
export async function webStatus(): Promise<WebState | null> {
  try { const res = await webFetch(`${WEB_DOORS}/status`); const data = await res.json(); return res.ok ? data.state : null; } catch { return null; }
}
export const webSignOut = () => webFetch(`${WEB_DOORS}/signout`, "POST").then(() => {}, () => {});
export async function rapidAccess(userId: string): Promise<string> {
  if (!userId) throw new ApiError("Signing you in…", 0); // the account is still loading: nothing to exchange yet
  if (rfGrant?.uid === userId && rfGrant.until > Date.now() + 30000) return rfGrant.token;
  if (grantFlight) { await grantFlight.catch(() => {}); if (rfGrant?.uid === userId && rfGrant.until > Date.now() + 30000) return rfGrant.token; }
  const generation = rfGeneration;
  grantFlight = (async () => {
    if (isGuestId(userId)) { // a guest: its own pass from the secret this device keeps (no website session to refresh)
      const pass = await guestPass();
      if (generation !== rfGeneration) return "";
      if (pass.user_id !== userId) throw new ApiError("Is device par ab doosra guest khel raha hai. Rapid Fire dobara kholo.", 401);
      return pass.token;
    }
    if (ARENA && webUid === userId) { // the browser's jeelive.ai student: a grant while that website sign-in is on
      const pass = await webSession();
      if (generation !== rfGeneration) return "";
      if (pass.user_id !== userId) { webLost?.("link_ended"); throw new ApiError("Is browser mein ab koi aur student hai. Rapid Fire dobara kholo.", 401); }
      return pass.token;
    }
    const h: Record<string, string> = { "Content-Type": "application/json", "X-JL-Sid": await sessionHandle(), ...wcHeaders() };
    const exchange = () => boundedAuthFetch(RF_BASE + "/access", { method: "POST", headers: h, body: "{}" });
    let res = await exchange();
    if (res.status === 401 && await refresh()) res = await exchange();
    const result = await res.json().catch(() => null);
    if (generation !== rfGeneration) return ""; // the session changed while this was in flight: ask again for the new one
    if (!res.ok || result?.user_id !== userId) throw new ApiError(result?.detail || "Your Rapid Fire session could not be verified. Please sign in again.", res.status);
    rfGrant = { token: result.token, uid: result.user_id, until: Date.parse(result.expires_at) };
    return result.token as string;
  })().finally(() => { grantFlight = null; });
  return (await grantFlight) || rapidAccess(userId);
}
export async function rf<T = any>(path: string, userId: string, opts: { method?: string; body?: unknown } = {}, retry = true): Promise<T> {
  let res: Response;
  const publicPath = /^\/(catalog|cards)(\?|$)/.test(path);
  const token = publicPath ? null : await rapidAccess(userId);
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), 15000);
  try {
    res = await fetch(RF_BASE + path, {
      signal: ctl.signal,
      method: opts.method || "GET",
      headers: { "Content-Type": "application/json", ...wcHeaders(), ...(token ? { Authorization: `Bearer ${token}` } : {}) },
      body: opts.body === undefined ? undefined : JSON.stringify(opts.body),
    });
  } catch {
    clearTimeout(timer);
    throw new ApiError(ctl.signal.aborted ? "Rapid Fire is taking too long. Check your connection and retry." : "You're offline. Rapid Fire needs a connection to load cards.", 0);
  }
  clearTimeout(timer);
  if (res.status === 401 && retry) { rfGrant = null; return rf<T>(path, userId, opts, false); }
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(typeof data?.detail === "string" ? data.detail : "Rapid Fire is unavailable right now. Retry.", res.status, retryAfter(res), data?.code);
  if (opts.method && opts.method !== "GET") resources.invalidate(`u.${userId}.rf`);
  return data as T;
}
