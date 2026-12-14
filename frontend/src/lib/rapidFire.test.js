// TEST-ONLY NeetLive Phase 6: with no Rapid Fire arena / Play Store address configured, no link points at a JeeLive host.
jest.mock('react-router-dom', () => ({Link: () => null, useLocation: () => ({pathname: '/'})}), {virtual: true});
import {ARENA, PLAY_STORE, rapidLink} from './rapidFire';
import {SITE} from '../components/mission/missionApi';

test('outside app doors are off while empty', () => {
  expect(ARENA).toBe(process.env.REACT_APP_RAPID_FIRE_ARENA_URL || '');
  expect(PLAY_STORE).toBe(process.env.REACT_APP_PLAY_STORE_URL || '');
  expect(JSON.stringify(rapidLink())).not.toMatch(/jeelive/);
  expect(SITE).toBe(window.location.host);
});

test('no Play badge and no JeeLive app id while the Play Store address is empty', () => {
  const {PLAY_BADGE_URL} = require('../components/PlayBadge');
  const hubs = require('../seo/hubs.json');
  expect(PLAY_BADGE_URL).toBe(process.env.REACT_APP_PLAY_STORE_URL ? expect.any(String) : '');
  expect(JSON.stringify(hubs)).not.toMatch(/jeelivemobile/);
});

test('QUIZ / Rapid Fire marks are hidden while the address is empty (Phase 7)', () => {
  const {RAPID_ON} = require('./rapidFire');
  const {RapidFireMark} = require('../components/BottomTabs');
  expect(RAPID_ON).toBe(false);
  expect(RapidFireMark({})).toBeNull();
});

test('Mission words carry no Rapid Fire tile while Off (Phase 7)', () => {
  const {SEGMENTS, POINTS} = require('../components/mission/missionApi');
  expect([...SEGMENTS, ...POINTS].some(r => r[0] === 'zap')).toBe(false);
});
