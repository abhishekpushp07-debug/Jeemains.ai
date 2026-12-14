// craco.config.js
const path = require("path");
require("dotenv").config();

// Check if we're in development/preview mode (not production build)
// Craco sets NODE_ENV=development for start, NODE_ENV=production for build
const isDevServer = process.env.NODE_ENV !== "production";

// Environment variable overrides
const config = {
  enableHealthCheck: process.env.ENABLE_HEALTH_CHECK === "true",
  enableVisualEdits: isDevServer, // Only enable during dev server
};

// Conditionally load visual edits modules only in dev mode
let setupDevServer;
let babelMetadataPlugin;

if (config.enableVisualEdits) {
  setupDevServer = require("./plugins/visual-edits/dev-server-setup");
  babelMetadataPlugin = require("./plugins/visual-edits/babel-metadata-plugin");
}

// Conditionally load health check modules only if enabled
let WebpackHealthPlugin;
let setupHealthEndpoints;
let healthPluginInstance;

if (config.enableHealthCheck) {
  WebpackHealthPlugin = require("./plugins/health-check/webpack-health-plugin");
  setupHealthEndpoints = require("./plugins/health-check/health-endpoints");
  healthPluginInstance = new WebpackHealthPlugin();
}

const webpackConfig = {
  eslint: {
    configure: {
      extends: ["plugin:react-hooks/recommended"],
      rules: {
        "react-hooks/rules-of-hooks": "error",
        "react-hooks/exhaustive-deps": "warn",
      },
    },
  },
  webpack: {
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
    configure: (webpackConfig) => {

      // Add ignored patterns to reduce watched directories
        webpackConfig.watchOptions = {
          ...webpackConfig.watchOptions,
          ignored: [
            '**/node_modules/**',
            '**/.git/**',
            '**/build/**',
            '**/dist/**',
            '**/coverage/**',
            '**/public/**',
        ],
      };

      // Add health check plugin to webpack if enabled
      if (config.enableHealthCheck && healthPluginInstance) {
        webpackConfig.plugins.push(healthPluginInstance);
      }
      if (!isDevServer) {
        const HtmlWebpackPlugin = require('html-webpack-plugin');
        webpackConfig.plugins.push({apply(compiler) {
          compiler.hooks.compilation.tap('CriticalFontPreload', compilation => {
            HtmlWebpackPlugin.getHooks(compilation).beforeEmit.tap('CriticalFontPreload', data => {
              const prefix = compilation.outputOptions.publicPath === 'auto' ? '/' : compilation.outputOptions.publicPath;
              const fonts = Object.keys(compilation.assets).filter(name => /figtree-latin-(400|700)-normal.*\.woff2$/.test(name));
              data.html = data.html.replace('</head>', fonts.map(name => `<link rel="preload" as="font" type="font/woff2" crossorigin href="${prefix}${name}">`).join('') + '</head>');
              return data;
            });
          });
        }});
        // speed plan (5 Dec): the final JS/CSS files of every lazy screen in src/App.js -> build/route-chunks.json,
        // read (and removed) by scripts/route-preload.js to preload the current address's screen alongside main.js
        webpackConfig.plugins.push({apply(compiler) {
          compiler.hooks.done.tap('RouteChunkMap', stats => {
            const map = {};
            for (const group of stats.compilation.chunkGroups) {
              for (const o of group.origins || []) {
                if (!o.request || !o.module || !/[\\/]src[\\/]App\.js$/.test(o.module.resource || '')) continue;
                map[o.request] = [...new Set(group.chunks.flatMap(c => [...c.files]).filter(f => /\.(js|css)$/.test(f)))];
              }
            }
            require('fs').writeFileSync(path.join(compiler.outputPath, 'route-chunks.json'), JSON.stringify(map));
          });
        }});
      }
      return webpackConfig;
    },
  },
};

// Only add babel metadata plugin during dev server
if (config.enableVisualEdits && babelMetadataPlugin) {
  webpackConfig.babel = {
    plugins: [babelMetadataPlugin],
  };
}

webpackConfig.devServer = (devServerConfig) => {
  // Apply visual edits dev server setup only if enabled
  if (config.enableVisualEdits && setupDevServer) {
    devServerConfig = setupDevServer(devServerConfig);
  }

  // Add health check endpoints if enabled
  if (config.enableHealthCheck && setupHealthEndpoints && healthPluginInstance) {
    const originalSetupMiddlewares = devServerConfig.setupMiddlewares;

    devServerConfig.setupMiddlewares = (middlewares, devServer) => {
      // Call original setup if exists
      if (originalSetupMiddlewares) {
        middlewares = originalSetupMiddlewares(middlewares, devServer);
      }

      // Setup health endpoints
      setupHealthEndpoints(devServer, healthPluginInstance);

      return middlewares;
    };
  }

  // NeetLive Phase 6: the JeeLive app packets moved to docs/jeelive_archive/; their old addresses answer 404, not the app shell
  const beforeGone = devServerConfig.setupMiddlewares;
  devServerConfig.setupMiddlewares = (middlewares, devServer) => {
    if (beforeGone) middlewares = beforeGone(middlewares, devServer);
    middlewares.unshift({name: 'gone-downloads', path: '/downloads', middleware: (req, res) => { res.statusCode = 404; res.end('Not found'); }});
    // NeetLive Phase 9: JeeLive's IndexNow key file moved to docs/jeelive_archive/; its address answers 404
    middlewares.unshift({name: 'gone-jeelive-indexnow-key', path: '/a32d1aaef965f4a45233cd0c11928cf1.txt', middleware: (req, res) => { res.statusCode = 404; res.end('Not found'); }});
    // NeetLive Phase 89: the IndexNow key file as the build writes it: /<INDEXNOW_KEY>.txt only while the key is set (asked of the backend), else 404
    middlewares.unshift({name: 'indexnow-key-file', middleware: (req, res, next) => {
      const m = /^\/([A-Za-z0-9-]{8,128})\.txt$/.exec(req.path || '');
      if (!m || m[1] === 'robots') return next();
      fetch((process.env.REACT_APP_BACKEND_URL || '').replace(/\/+$/, '') + '/api/public/indexnow-key', {signal: AbortSignal.timeout(10000)})
        .then(r => (r.ok ? r.json() : null)).then(j => { const k = j && (j.data || j).key;
          if (k && k === m[1]) { res.setHeader('Content-Type', 'text/plain; charset=utf-8'); res.end(k); } else { res.statusCode = 404; res.end('Not found'); } })
        .catch(() => { res.statusCode = 404; res.end('Not found'); });
    }});
    return middlewares;
  };

  return devServerConfig;
};

module.exports = webpackConfig;
