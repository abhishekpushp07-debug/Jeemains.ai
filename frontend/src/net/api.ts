// Network (pocket w + y). Only Wit Cards' own server is ever called: any other host is refused before a request
// is made (the no-other-server guard). Short timeout, never throws: a miss returns null and the caller keeps
// its built-in copy.
const BASE = process.env.EXPO_PUBLIC_BACKEND_URL ?? "";

const host = (url: string) => {
  const m = /^https?:\/\/([^/:?#]+)/i.exec(url);
  return m ? m[1].toLowerCase() : "";
};
const OWN_HOST = host(BASE);

export function isOwnServer(url: string) {
  return OWN_HOST !== "" && host(url) === OWN_HOST;
}

export async function getJson(path: string, timeoutMs = 4000): Promise<unknown | null> {
  const url = `${BASE}/api${path}`;
  if (!isOwnServer(url)) return null;
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(url, { signal: ctrl.signal, headers: { Accept: "application/json" } });
    if (!res.ok) return null;
    return await res.json();
  } catch {
    return null;
  } finally {
    clearTimeout(timer);
  }
}
