// P133a: which root layout does expo-router pick per platform? (fake require.context over the real app/ file list)
const fs = require('fs'), path = require('path');
const { getRoutes } = require('expo-router/build/getRoutes');
const root = '/app/frontend/app';
const files = [];
(function walk(d) { for (const f of fs.readdirSync(d)) { const p = path.join(d, f); if (fs.statSync(p).isDirectory()) walk(p); else if (/\.(tsx|ts|js)$/.test(f)) files.push('./' + path.relative(root, p)); } })(root);
const ctx = Object.assign((k) => ({ default: () => null, __file: k }), { keys: () => files, resolve: (k) => k, id: 'x' });
for (const platform of ['android', 'ios', 'web']) {
  const r = getRoutes(ctx, { platform, internal_stripLoadRoute: false, ignoreEntryPoints: true });
  console.log(platform, r.contextKey, JSON.stringify(r.loadRoute ? r.loadRoute().__file : null));
}
