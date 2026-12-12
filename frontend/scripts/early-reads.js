/* Speed plan Phase 2 (8 Dec 2026): one small inline <head> script starts a page's first reads (the session check on every page, and the
 * main read of a few pages) while main.js is still downloading, so their answers are ready when the app asks. src/lib/api.js takes each
 * one once, within 15 s of the page opening. Only timing: a wrong, missing or failed row means the app simply asks itself, as before.
 * Same origin only, GET only, credentials as the app's own reads; nothing personal in the script. Plain Node, no browser. */
const READS = [
  ['^/guides$', ['/guides']],
  ['^/series/all-india-jee$', ['/series/all-india-jee']],
  ['^/series/all-india-neet$', ['/series/all-india-neet']],   // NeetLive Phase 92: its own series page reads early too (timing only)
];

function earlyScript(api) {
  return `<script>(function(){try{var a=${JSON.stringify(api + '/api')},r=${JSON.stringify(READS)},p=location.pathname.replace(/\\/+$/,'')||'/';`
    + `if(!window.fetch||a.indexOf(location.origin+'/')!==0)return;var e=window.__jlEarly={};`
    + `var g=function(u){e[u]=fetch(a+u,{credentials:'include'});e[u].catch(function(){});};g('/auth/session');`
    // Phase 92 (CLS): the session answer, once it is in, is kept for the app's first render (a copy; the app still reads its own)
    + `e['/auth/session'].then(function(s){if(s.ok)return s.clone().json().then(function(b){window.__jlSession=b&&b.meta&&b.meta.api_version&&Object.prototype.hasOwnProperty.call(b,'data')?b.data:b;});}).catch(function(){});`
    + `for(var i=0;i<r.length;i++)if(new RegExp(r[i][0]).test(p)){r[i][1].forEach(g);break;}}catch(x){}})();</script>`;
}

function withEarlyReads(html) {
  const api = (process.env.REACT_APP_BACKEND_URL || '').replace(/\/+$/, '');
  if (!/^https?:\/\/[^/]+$/.test(api)) {
    console.warn('early reads skipped (pages still work, the app asks itself): REACT_APP_BACKEND_URL is not a plain origin');
    return html;
  }
  const tag = earlyScript(api), at = html.indexOf('<link href="/static/css/main.');
  return at < 0 ? html.replace('</head>', () => tag + '</head>') : html.slice(0, at) + tag + html.slice(at);
}

module.exports = {withEarlyReads, earlyScript, READS};
