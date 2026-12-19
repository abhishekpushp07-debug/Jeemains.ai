// Owner screenshot 19 Dec: an app key made "just now" showed "Bani: 22/1/1970" (epoch seconds read as ms).
import { toDate, when } from './when';
import fs from 'fs';
import path from 'path';

const SECS = 1766130000; // 19 Dec 2025 07:40 UTC, as the backend's now() stores it

test('epoch seconds, epoch ms and ISO strings all give the same moment', () => {
  expect(toDate(SECS).getTime()).toBe(SECS * 1000);
  expect(toDate(SECS * 1000).getTime()).toBe(SECS * 1000);
  expect(toDate(new Date(SECS * 1000).toISOString()).getTime()).toBe(SECS * 1000);
  expect(toDate(SECS + 0.123).getUTCFullYear()).toBe(2025);
});

test('a key made now never shows 1970; empty shows the fallback words', () => {
  expect(when(Date.now() / 1000)).not.toMatch(/1970/);
  expect(when(null)).toBe('abhi tak nahi');
  expect(when(0, 'Abhi tak koi pull nahi')).toBe('Abhi tak koi pull nahi');
});

test('the App connection and Rapid Fire key cards use the shared helper, no local ms-only date', () => {
  for (const f of ['features/admin/AdminAppConnection.js', 'components/admin/RapidFireKeys.js']) {
    const src = fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
    expect(src).toMatch(/from '\.\.\/\.\.\/lib\/when'/);
    expect(src).not.toMatch(/new Date\(t\)/);
  }
});
