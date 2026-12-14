import { api } from './api';

// Phase 93: a start / attempt read may name its questions by an immutable shared pack ({pack:{id,url}}) instead of carrying them.
// The server sends that only when its site asks for it (NeetLive) and the client sends this header; otherwise the response is as before.
export const PACK_HEADERS = { 'X-NL-Pack': '1' };
const got = new Map();

// The CDN copy first when the server names one (no cookies), then the API, as before.
async function fetchPack(pack) {
  if (pack.cdn) {
    try {
      const res = await fetch(pack.cdn, { credentials: 'omit' });
      if (res.ok) {
        const body = await res.json();
        if (Array.isArray(body?.questions)) return body;
      }
    } catch (e) { /* the CDN is down: the API serves it */ }
  }
  return api(pack.url);
}

export function loadPack(pack) {
  let p = got.get(pack.id);
  if (!p) {
    p = fetchPack(pack);
    got.set(pack.id, p);
    p.catch(() => got.delete(pack.id));
  }
  return p;
}

// The attempt with its questions in place, exactly as the full response had them; server_now moves on by the time the pack took (as before: one response).
// If the pack can't be had at all, the attempt is read once more without the header: the full response, as before.
export async function withPack(a) {
  if (!a || !a.pack || a.questions) return a;
  const t0 = performance.now();
  let body;
  try { body = await loadPack(a.pack); } catch (e) { return api(`/attempts/${a.id}`); }
  return { ...a, questions: body.questions, server_now: a.server_now + (performance.now() - t0) / 1000 };
}
