import { loadPack, withPack } from './pack';
import { api } from './api';

jest.mock('./api', () => ({ api: jest.fn() }));
const Q = { questions: [{ id: 'q1' }] };

beforeEach(() => { api.mockReset(); global.fetch = jest.fn(); });

test('no cdn (MEDIA_CDN_URL unset): the API serves the pack, as today', async () => {
  api.mockResolvedValue(Q);
  expect(await loadPack({ id: 'a1', url: '/packs/a1' })).toEqual(Q);
  expect(global.fetch).not.toHaveBeenCalled();
  expect(api).toHaveBeenCalledWith('/packs/a1');
});

test('fake CDN up: the CDN copy is used, without cookies', async () => {
  global.fetch.mockResolvedValue({ ok: true, json: async () => Q });
  expect(await loadPack({ id: 'b1', url: '/packs/b1', cdn: 'https://cdn.test/api/packs/b1' })).toEqual(Q);
  expect(global.fetch).toHaveBeenCalledWith('https://cdn.test/api/packs/b1', { credentials: 'omit' });
  expect(api).not.toHaveBeenCalled();
});

test('fake CDN down (network error or 5xx): the API serves it, the student does nothing', async () => {
  global.fetch.mockRejectedValueOnce(new Error('down'));
  api.mockResolvedValue(Q);
  expect(await loadPack({ id: 'c1', url: '/packs/c1', cdn: 'https://cdn.test/api/packs/c1' })).toEqual(Q);
  global.fetch.mockResolvedValueOnce({ ok: false, status: 502 });
  expect(await loadPack({ id: 'c2', url: '/packs/c2', cdn: 'https://cdn.test/api/packs/c2' })).toEqual(Q);
  expect(api).toHaveBeenCalledTimes(2);
});

test('pack unavailable everywhere: the attempt is read again in full, as before', async () => {
  const full = { id: 'att1', questions: [{ id: 'q1' }], server_now: 5 };
  api.mockImplementation(p => (p.startsWith('/packs/') ? Promise.reject(new Error('500')) : Promise.resolve(full)));
  expect(await withPack({ id: 'att1', pack: { id: 'd1', url: '/packs/d1' }, server_now: 1 })).toEqual(full);
  expect(api).toHaveBeenCalledWith('/attempts/att1');
});

test('a response that already carries questions is untouched', async () => {
  const a = { id: 'x', questions: [] };
  expect(await withPack(a)).toBe(a);
});
