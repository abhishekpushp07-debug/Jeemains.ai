export const API = `${process.env.REACT_APP_BACKEND_URL}/api`;
let refreshing;
let refreshVersion = 0;
let studioActive = 0;
const studioWaiters = [];
async function fetchStudioRead(url, options) {
  if (studioActive >= 3) await new Promise(resolve => studioWaiters.push(resolve));
  else studioActive += 1;
  try {
    return await fetch(url, options);
  } finally {
    if (studioWaiters.length) studioWaiters.shift()();
    else studioActive -= 1;
  }
}
export function refreshSession() {
  if (!refreshing) refreshing = fetch(API + '/auth/refresh', {method:'POST', credentials:'include'}).then(response => { if(response.ok)refreshVersion+=1;return response; }).finally(() => { refreshing = null; });
  return refreshing;
}
// Speed plan Phase 2: a read the HTML already started (scripts/early-reads.js), taken once, GET only, within 15 s of the page opening.
function earlyRead(path, options) {
  const e = typeof window !== 'undefined' && window.__jlEarly;
  if (!e || !e[path] || (options.method && options.method !== 'GET') || options.body || performance.now() > 15000) return null;
  const p = e[path]; delete e[path];
  const late = new Promise(resolve => setTimeout(resolve, Math.max(0, 15000 - performance.now()), null));  // never waits past 15 s
  return Promise.race([p.catch(() => null), late]);
}
export async function fetchWithSession(path, options = {}, retry = true) {
  const request = path.startsWith('/studio/') && (!options.method || options.method === 'GET') ? fetchStudioRead : fetch;
  const initialRefresh = refreshVersion;
  const early = earlyRead(path, options);
  let response = early && await early;
  if (response && options.signal?.aborted) throw new DOMException('Aborted', 'AbortError');
  if (!response) response = await request(API + path, {...options, credentials:'include'});
  if (response.status === 401 && retry && !path.startsWith('/auth/')) {
    const refreshed = initialRefresh === refreshVersion ? await refreshSession() : {ok:true};
    if (refreshed.ok) response = await request(API + path, {...options, credentials:'include'});
  }
  if (response.status === 401 && !path.startsWith('/auth/')) window.dispatchEvent(new Event('tejas-session-lost'));
  return response;
}
// App-first glimpse (signed-out Android, owner's switch On): these page reads go to their public names-and-counts copy.
let glimpse = false;
export const setGlimpse = on => { glimpse = !!on; };
export const isGlimpse = () => glimpse;
const GLIMPSE_READS = /^\/(pyq\/jee-main|score200\/home|attempt-papers\/[a-z0-9-]+|choice\/home|catalog\/exams(\/[a-z0-9-]+)?)$/;
export async function api(path, options = {}, retry = true) {
  if (glimpse && (!options.method || options.method === 'GET') && GLIMPSE_READS.test(path)) path = '/glimpse' + path;
  const headers =
    options.body instanceof FormData
      ? {}
      : { "Content-Type": "application/json" };
  let res;
  try {
    res = await fetchWithSession(path, {
      ...options,
      headers: { ...headers, ...options.headers },
    }, retry);
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new Error(
      "Connection interrupted. Your last saved work is safe. Please try again.",
    );
  }
  if (!res.ok) {
    let data;
    try {
      data = await res.json();
    } catch {}
    if (res.status === 413 && options.body instanceof FormData)
      throw new Error(
        "Yeh file bahut badi hai. PDF 100 MB tak rakhiye; badi file ko hisson me baant kar dobara bhejiye.",
      );
    const d = data?.error?.message || data?.detail;
    const err = new Error(
      typeof d === "string"
        ? d
        : Array.isArray(d)
          ? d.map((x) => x.msg).join(". ")
          : "This request could not finish. Please try again.",
    );
    err.status = res.status;
    err.code = data?.error?.code;
    err.info = data?.error;
    err.data = data;
    const hint = res.headers.get('Retry-After');
    const seconds = Number(hint);
    err.retryAfterMs = hint ? (Number.isFinite(seconds) ? seconds * 1000 : Math.max(0, Date.parse(hint) - Date.now())) : 0;
    throw err;
  }
  const body = await res.json();
  return body &&
    Object.prototype.hasOwnProperty.call(body, "data") &&
    body.meta?.api_version
    ? body.data
    : body;
}
export const post = (path, data = {}, options = {}) =>
  api(path, { ...options, method: "POST", body: JSON.stringify(data) });
// For requests that are safe to repeat (sign-in, start with a start key): a busy server is retried quietly a few times.
export async function postWhenFree(path, data = {}, tries = 4, options = {}) {
  for (let i = 1; ; i++) {
    try {
      return await post(path, data, options);
    } catch (e) {
      if (e.status !== 503 || i >= tries) throw e;
      await new Promise(resolve => setTimeout(resolve, Math.min(8000, (e.retryAfterMs || 2000) * i) + Math.random() * 1000));
    }
  }
}
export const put = (path, data) =>
  api(path, { method: "PUT", body: JSON.stringify(data) });
export const del = path => api(path, { method: 'DELETE' });
export const patch = (path, data) =>
  api(path, { method: "PATCH", body: JSON.stringify(data) });
export async function downloadFile(path, filename) {
  const res = await fetchWithSession(path);
  if (!res.ok)
    throw new Error(
      "The file is unavailable. Retry generation, or sign in again.",
    );
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}
