// TEST-ONLY NeetLive Phase 6: SEO links and outside app doors come from configuration, never a fixed JeeLive host.
import {SITE_ORIGIN} from './origin';
import {ORIGIN} from './pyqMarkup';
import pages from './pages.json';

test('SEO origin is this build\'s own site', () => {
  expect(SITE_ORIGIN).toBe(new URL(process.env.REACT_APP_BACKEND_URL).origin);
  expect(ORIGIN).toBe(SITE_ORIGIN);
  expect(JSON.stringify(pages)).not.toMatch(/jeelive\.ai/);
});
