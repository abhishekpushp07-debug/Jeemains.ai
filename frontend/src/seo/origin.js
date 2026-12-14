// The site's public identity (root decision A): the LOCAL site_url in exam-site.json (NeetLive https://neetlive.ai), else — the MACHINE
// default — the origin of the build's REACT_APP_BACKEND_URL. Canonical / og / JSON-LD / sitemap / robots only; API calls never use it.
const LOCAL = require('../exam-site.json');
let SITE_ORIGIN = '';
try { SITE_ORIGIN = new URL(LOCAL.site_url || process.env.REACT_APP_BACKEND_URL || '').origin; } catch (e) { SITE_ORIGIN = ''; }
module.exports = {SITE_ORIGIN};
