// Accounts network (pockets d–j). Only Wit Cards' own server. Never throws: every answer is ok/data or a
// status + the server's own words (or a plain fallback). PINs and codes are sent in the body, never in a URL.
import { isOwnServer } from "@/src/net/api";

const BASE = process.env.EXPO_PUBLIC_BACKEND_URL ?? "";

export type AccountInfo = { name: string; phone_masked: string; exam: "JEE" | "NEET" | null; created_at: string; pin_reset_notice?: boolean };
export type ApiResult<T> = { ok: true; data: T } | { ok: false; status: number; detail: string; retryAfter: number };

export const OFFLINE_TEXT = "Internet nahi mil raha. Net check karke dobara try karo — aapka account safe hai.";
const BUSY_TEXT = "Server abhi busy hai. Aapka account safe hai, kuch second baad dobara try karo.";

export async function call<T>(method: "GET" | "POST" | "PUT", path: string, body?: object, token?: string | null): Promise<ApiResult<T>> {
  const url = `${BASE}/api${path}`;
  if (!isOwnServer(url)) return { ok: false, status: 0, detail: OFFLINE_TEXT, retryAfter: 0 };
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), 8000); // Phase 102 (REQ-10203): never wait without end - 8 s, then the screen's retry
  try {
    const res = await fetch(url, {
      method,
      signal: ctrl.signal,
      headers: { Accept: "application/json", ...(body ? { "Content-Type": "application/json" } : {}), ...(token ? { Authorization: `Bearer ${token}` } : {}) },
      body: body ? JSON.stringify(body) : undefined,
    });
    const json = (await res.json().catch(() => null)) as { detail?: unknown } | null;
    if (res.ok) return { ok: true, data: json as T };
    const detail = typeof json?.detail === "string" ? json.detail : res.status >= 500 ? BUSY_TEXT : "Couldn't finish. Please try again.";
    return { ok: false, status: res.status, detail, retryAfter: Number(res.headers.get("Retry-After") ?? 0) || 0 };
  } catch {
    return { ok: false, status: 0, detail: OFFLINE_TEXT, retryAfter: 0 };
  } finally {
    clearTimeout(timer);
  }
}

// Same rules as the server (REQ-144..147), checked before sending so the form keeps its values.
export const cleanPhone = (raw: string) => raw.replace(/[\s()-]/g, "").replace(/^\+91(?=\d{10}$)/, "");
export const validPhone = (raw: string) => /^[6-9][0-9]{9}$/.test(cleanPhone(raw));
export const validPin = (pin: string) => /^[0-9]{4}$/.test(pin);
export const validName = (name: string) => /^[A-Za-z][A-Za-z .'-]{0,28}[A-Za-z.]$/.test(name.trim()) && (name.match(/[A-Za-z]/g) ?? []).length >= 2;

export function formError(f: { name?: string; phone?: string; pin?: string; pin2?: string }): string {
  if (f.name !== undefined && !validName(f.name)) return "Enter your name: 2–30 letters (spaces . ' - allowed)";
  if (f.phone !== undefined && !validPhone(f.phone)) return "Enter a valid 10-digit mobile number";
  if (f.pin2 !== undefined && f.pin !== f.pin2 && validPin(f.pin ?? "") && validPin(f.pin2)) return "PINs don't match";
  if (f.pin !== undefined && !validPin(f.pin)) return "PIN must be 4 digits";
  if (f.pin2 !== undefined && !validPin(f.pin2)) return "PIN must be 4 digits";
  return "";
}
