// The site's own address (NeetLive Phase 6): from the build's REACT_APP_BACKEND_URL (site and API share one host), never a fixed host.
let SITE_ORIGIN = '';
try { SITE_ORIGIN = new URL(process.env.REACT_APP_BACKEND_URL || '').origin; } catch (e) { SITE_ORIGIN = ''; }
module.exports = {SITE_ORIGIN};
