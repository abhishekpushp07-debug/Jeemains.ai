// TEST-ONLY NeetLive Phase 6: with no Rapid Fire arena / Play Store address configured, no link points at a JeeLive host.
jest.mock('react-router-dom', () => ({Link: () => null, useLocation: () => ({pathname: '/'})}), {virtual: true});
// The 'while empty' cases mock both addresses empty, so they pass whether or not the jest env sets them (iteration_37).
const empty = (...mods) => {
  let out;
  jest.isolateModules(() => {
    jest.doMock('./appLinks', () => ({ARENA: '', PLAY_STORE: ''}));
    out = mods.map(m => require(m));
  });
  return out;
};

test('outside app doors are off while empty', () => {
  const [{ARENA, PLAY_STORE, rapidLink}, {SITE}] = empty('./rapidFire', '../components/mission/missionApi');
  expect(ARENA).toBe('');
  expect(PLAY_STORE).toBe('');
  expect(JSON.stringify(rapidLink())).not.toMatch(/jeelive/);
  expect(SITE).toBe(window.location.host);
});

test('no Play badge and no JeeLive app id while the Play Store address is empty', () => {
  const [{PLAY_BADGE_URL}] = empty('../components/PlayBadge');
  const hubs = require('../seo/hubs.json');
  expect(PLAY_BADGE_URL).toBe('');
  expect(JSON.stringify(hubs)).not.toMatch(/jeelivemobile/);
});

test('QUIZ / Rapid Fire marks are hidden while the address is empty (Phase 7)', () => {
  const [{RAPID_ON}, {RapidFireMark}] = empty('./rapidFire', '../components/BottomTabs');
  expect(RAPID_ON).toBe(false);
  expect(RapidFireMark({})).toBeNull();
});

test('Mission words carry no Rapid Fire tile while Off (Phase 7)', () => {
  const [{SEGMENTS, POINTS}] = empty('../components/mission/missionApi');
  expect([...SEGMENTS, ...POINTS].some(r => r[0] === 'zap')).toBe(false);
});

// Phase 112 (REQ-748–751, JRN-618): the NEET arena link carries the class; Android falls back to the browser arena; never an App Store button.
const load = ({key = 'NEET UG', android = false, arena = 'https://wc-arena.test/api/arena?exam=neet&src=nl', play = ''} = {}) => {
  let m;
  jest.isolateModules(() => {
    jest.doMock('./appLinks', () => ({ARENA: arena, PLAY_STORE: play}));
    jest.doMock('./appFirst', () => ({ANDROID: android, APPLE: false}));
    jest.doMock('./examProfile', () => ({PROFILE: {key}}));
    m = require('./rapidFire');
  });
  return m;
};

test.each([[11, '11'], ['11', '11'], [12, '12'], ['dropper', 'dropper'], [null, '12'], [undefined, '12'], ['13', '12']])(
  'NeetLive: class_level %p → class=%s, other query parts kept, no session data', (lvl, want) => {
    const m = load();
    m.setRapidClass(lvl);
    const u = new URL(m.rapidLink().href);
    expect(u.searchParams.get('class')).toBe(want);
    expect(u.searchParams.get('exam')).toBe('neet');
    expect(u.searchParams.get('src')).toBe('nl');
    expect([...u.searchParams.keys()].sort()).toEqual(['class', 'exam', 'src']);
  });

test('NeetLive Android with no Play Store link but an arena: opens the browser arena (with the class)', () => {
  const m = load({android: true});
  m.setRapidClass('dropper');
  expect(m.IN_BROWSER).toBe(true);
  expect(m.RAPID_ON).toBe(true);
  expect(m.rapidLink().href).toMatch(/class=dropper/);
  expect(m.rapidLink().target).toBeUndefined();
});

test('NeetLive Android with a Play Store link: Google Play as before', () => {
  const m = load({android: true, play: 'https://play.google.com/store/apps/details?id=x'});
  expect(m.IN_BROWSER).toBe(false);
  expect(m.rapidLink().href).toBe('https://play.google.com/store/apps/details?id=x');
});

test('NeetLive with no arena: the button stays hidden (Off), on Android too', () => {
  expect(load({arena: ''}).RAPID_ON).toBe(false);
  expect(load({arena: '', android: true}).RAPID_ON).toBe(false);
});

test('JeeLive is unchanged: no class added, Android without Play stays Off', () => {
  const m = load({key: 'JEE Main', arena: 'https://wc-arena.test/api/arena?exam=jee'});
  m.setRapidClass(11);
  expect(m.rapidLink().href).toBe('https://wc-arena.test/api/arena?exam=jee');
  const a = load({key: 'JEE Main', android: true, arena: 'https://wc-arena.test/api/arena?exam=jee'});
  expect(a.IN_BROWSER).toBe(false);
  expect(a.RAPID_ON).toBe(false);
});

test('never an App Store button: no apps.apple.com link in any student component', () => {
  const fs = require('fs'), path = require('path');
  const walk = d => fs.readdirSync(d, {withFileTypes: true}).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
  const hits = walk(path.join(__dirname, '..')).filter(f => /\.js$/.test(f) && !/\.test\.js$/.test(f)).filter(f => /apps\.apple\.com|itunes\.apple\.com/.test(fs.readFileSync(f, 'utf8')));
  expect(hits).toEqual([]);
});

test('iteration_37: the signed-out Home card and the Results shortcut use the class link (no raw arena href)', () => {
  const fs = require('fs'), path = require('path');
  const src = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
  for (const f of ['components/home/RapidFireCard.js', 'features/Results.js']) {
    expect(src(f)).toMatch(/href=\{arenaHref\(\)\}/);
    expect(src(f)).not.toMatch(/href=\{ARENA\}/);
  }
  const m = load();
  m.setRapidClass(null);
  expect(m.arenaHref()).toMatch(/[?&]class=12(&|$)/);
});

// Phase 112b (REQ-752/753): NeetLive's built-in arena address; a non-empty env address wins; JeeLive has none.
const NEET_ARENA = 'https://jeelive-mobile.emergent.host/api/arena?exam=neet';
const withSite = ({key = 'NEET UG', site = NEET_ARENA, env = '', android = false} = {}) => {
  const keep = [process.env.REACT_APP_RAPID_FIRE_ARENA_URL, process.env.REACT_APP_PLAY_STORE_URL];
  process.env.REACT_APP_RAPID_FIRE_ARENA_URL = env;
  process.env.REACT_APP_PLAY_STORE_URL = '';
  let m;
  try {
    jest.isolateModules(() => {
      jest.dontMock('./appLinks');
      jest.doMock('../exam-site.json', () => ({profile: {key}, ...(site ? {rapid_fire_arena: site} : {})}));
      jest.doMock('./appFirst', () => ({ANDROID: android, APPLE: false}));
      jest.doMock('./examProfile', () => ({PROFILE: {key}}));
      m = require('./rapidFire');
    });
  } finally {
    [process.env.REACT_APP_RAPID_FIRE_ARENA_URL, process.env.REACT_APP_PLAY_STORE_URL] = keep.map(v => v ?? '');
  }
  return m;
};

test('112b NeetLive, env empty: built-in arena, visible, exam=neet&class=12 (class from the student)', () => {
  const m = withSite();
  expect(m.ARENA).toBe(NEET_ARENA);
  expect(m.RAPID_ON).toBe(true);
  m.setRapidClass(null);
  expect(m.rapidLink().href).toBe(NEET_ARENA + '&class=12');
  m.setRapidClass(11);
  expect(m.rapidLink().href).toBe(NEET_ARENA + '&class=11');
  m.setRapidClass('dropper');
  expect(m.rapidLink().href).toBe(NEET_ARENA + '&class=dropper');
});

test('112b NeetLive Android, env empty, no Play Store: browser arena with class, no App Store', () => {
  const m = withSite({android: true});
  expect(m.IN_BROWSER).toBe(true);
  expect(m.RAPID_ON).toBe(true);
  expect(m.rapidLink().href).toBe(NEET_ARENA + '&class=12');
  expect(JSON.stringify(m.rapidLink())).not.toMatch(/apple/);
});

test('112b NeetLive, env set: the env address wins', () => {
  const m = withSite({env: 'https://wc-arena.test/api/arena?exam=neet&src=nl'});
  expect(m.ARENA).toBe('https://wc-arena.test/api/arena?exam=neet&src=nl');
  expect(m.rapidLink().href).toBe('https://wc-arena.test/api/arena?exam=neet&src=nl&class=12');
});

test('112b JeeLive, env empty: no built-in address, hidden as before (even if the key were present)', () => {
  for (const site of ['', NEET_ARENA]) {
    const m = withSite({key: 'JEE Main', site});
    expect(m.ARENA).toBe('');
    expect(m.RAPID_ON).toBe(false);
  }
});
