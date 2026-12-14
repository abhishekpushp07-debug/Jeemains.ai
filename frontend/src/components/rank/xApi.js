// JEE Advanced and WBJEE: every number comes from the JEELIVE.AI app server (/api/rank/x/{adv|wb}/..., through our connector).
// One saved set of details per exam (category, PwD, gender / West Bengal domicile, TFW, score), shared by every X tool.
import { useEffect, useState } from 'react';
import { api } from '../../lib/api';

export const X_EXAMS = [{ key: 'adv', label: 'JEE Adv' }, { key: 'wb', label: 'WBJEE' }];
const NETWORK = 'Network kamzor hai. Retry dabao.';

function call(path, body) {
  const c = new AbortController();
  const t = setTimeout(() => c.abort(), 15000);
  return api('/rank/x/' + path, body ? { method: 'POST', body: JSON.stringify(body), signal: c.signal } : { signal: c.signal })
    .catch(e => { throw e.name === 'AbortError' || !e.status ? new Error(NETWORK) : e; })
    .finally(() => clearTimeout(t));
}

const metas = {};
export const xMeta = e => (metas[e] ||= call(e + '/meta').catch(err => { delete metas[e]; throw err; }));
export const xApi = {
  estimate: (e, b) => call(e + '/estimate', b), predict: (e, b) => call(e + '/predict', b), college: (e, b) => call(e + '/college', b),
  branch: (e, b) => call(e + '/branch', b), compare: (e, b) => call(e + '/compare', b),
};

/** The exams the app server answers for right now: their tile shows only then. */
export function useXExams() {
  const [ok, setOk] = useState(null);
  useEffect(() => {
    let live = true;
    Promise.all(X_EXAMS.map(x => xMeta(x.key).then(m => (m && m.colleges ? x.key : null)).catch(() => null))).then(r => { if (live) setOk(r.filter(Boolean)); });
    return () => { live = false; };
  }, []);
  return ok;
}

const BLANK = { category: 'GEN', female: false, pwd: false, home: true, tfw: false, marks: '', rank: '', catRank: '', pwdRank: '', jeeRank: '' };
const store = {}, subs = new Set();
const KEY = e => `rank.x.${e}.v1`;
function read(e) {
  if (!store[e]) { try { store[e] = { ...BLANK, ...JSON.parse(localStorage.getItem(KEY(e)) || '{}') }; } catch { store[e] = { ...BLANK }; } }
  return store[e];
}
export function useXProfile(e) {
  const [, tick] = useState(0);
  useEffect(() => { const f = () => tick(n => n + 1); subs.add(f); return () => { subs.delete(f); }; }, []);
  const set = p => { store[e] = { ...read(e), ...p }; try { localStorage.setItem(KEY(e), JSON.stringify(store[e])); } catch {} subs.forEach(f => f()); };
  return [read(e), set];
}

const whole = s => (String(s).trim() === '' ? undefined : Number(String(s).trim()));
/** Typed details -> request, or the line that says what to fix. A rank from the rank card wins over marks. */
export function toXBody(m, p, needScore) {
  const f = m.fields || {};
  const body = { category: p.category, female: !!f.female && p.female, pwd: p.pwd, home: !f.home || p.home, tfw: !!f.tfw && p.home && p.tfw };
  const marks = whole(p.marks), rank = whole(p.rank);
  const cat = f.cat_rank && p.category !== 'GEN' ? whole(p.catRank) : undefined;
  const pwd = f.pwd_rank && p.pwd ? whole(p.pwdRank) : undefined;
  const jee = f.jee_rank ? whole(p.jeeRank) : undefined;
  for (const [n, label] of [[rank, m.score?.rank || 'Rank'], [cat, 'Category rank'], [pwd, 'PwD rank'], [jee, 'JEE Main rank']])
    if (n !== undefined && !(Number.isInteger(n) && n >= 1 && n <= 2000000)) return `${label}: 1 se upar poora ank daalo.`;
  if (rank !== undefined) body.rank = rank;
  else if (marks !== undefined) {
    const lo = m.score?.marks_min ?? 0;
    if (!Number.isInteger(marks) || marks < lo || marks > m.max_marks) return `Marks ${lo} se ${m.max_marks} ke beech poore ank mein daalo.`;
    body.marks = marks;
  }
  if (cat !== undefined) body.cat_rank = cat;
  if (pwd !== undefined) body.pwd_rank = pwd;
  if (jee !== undefined) body.jee_rank = jee;
  if (needScore && body.marks === undefined && body.rank === undefined && body.cat_rank === undefined && body.jee_rank === undefined) return 'Marks ya rank mein se koi ek daalo.';
  return body;
}

/** The answer for a request; a newer request always wins over an older one still on the way. */
export function useXCall(q, fn) {
  const key = q ? JSON.stringify(q) : null;
  const [data, setData] = useState(null), [busy, setBusy] = useState(false), [error, setError] = useState(''), [tries, setTries] = useState(0);
  useEffect(() => {
    if (!key) return undefined;
    let live = true;
    setBusy(true); setError('');
    fn(JSON.parse(key)).then(d => { if (live) setData(d); }).catch(e => { if (live) setError(e.message); }).finally(() => { if (live) setBusy(false); });
    return () => { live = false; };
  }, [key, tries]); // eslint-disable-line react-hooks/exhaustive-deps
  return { data: key ? data : null, busy, error, retry: () => setTries(n => n + 1) };
}
