// TEST-ONLY NeetLive Phase 5: with no share link from the app server, the share text points at this site, never at JeeLive.
import {linkOf} from './missionApi';

test('share link falls back to this site, not jeelive.ai', () => {
  expect(linkOf(null)).toBe(window.location.origin);
  expect(linkOf({})).not.toMatch(/jeelive/);
  expect(linkOf({link: 'https://example.test/?ref=ABCD'})).toBe('https://example.test/?ref=ABCD');
});
