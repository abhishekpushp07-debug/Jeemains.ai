# Dependency audit (Phase 103e I, 14 Dec 2026) [measured]
Tools: `pip-audit -l` (backend venv) and `yarn audit --groups dependencies` (frontend). **No package was upgraded.** None of the findings is both critical for the running app and proven behaviour-safe to upgrade (REQ-603).

## Backend (pip-audit: 126 advisories in 11 packages)
| Package (version) | Advisories | Fixed in | Reached by the app? | Decision |
|---|---|---|---|---|
| pillow 12.3.0 | 42 (decoder DoS / memory in BMP, tile, PDF append …) | 13.0.0 | Yes: owner-uploaded pictures / PDF crops (owner only, no student upload) | Recorded. A major upgrade can change PNG bytes (byte-identical crops are a rule); needs its own pocket with the picture suites |
| filelock 3.24.3 | 36 (mostly Windows / shared-directory lock races) | 4.3.0 | Indirect (tooling), single-user pod | Recorded |
| litellm 1.80.0 | 34 (proxy-server features) | 1.96.2 | No: the proxy is not run; used as a client library via emergentintegrations | Recorded |
| pyasn1 0.6.4 | 4 (decoder DoS) | 0.6.5 | Indirect (google auth libs), no attacker-controlled ASN.1 | Recorded |
| dnspython 2.8.0 | 2 (crafted DNS / zone file) | 2.9.2 | Indirect (MongoDB SRV lookup), trusted resolver | Recorded |
| certifi 2026.2.25 | 2 (one distrusted root CA) | 2026.10.18 | TLS trust store | Recorded; low (refresh with the next dependency pocket) |
| ecdsa 0.19.2 | 2 (Minerva timing) | none | No: JWT is HS256 via PyJWT | Recorded |
| python-jose 3.5.0 | 1 | none | No: not imported (PyJWT is used) | Recorded |
| oauthlib 4.0.0, opentelemetry-api 1.45.1, soupsieve 3.0.3 | 1 each | 4.0.1 / 1.45.2 / 4.0.0 | Not on a student path | Recorded |

## Frontend (yarn audit: 1 critical, 16 high, 30 moderate, 5 low; 1,395 dependencies)
Every advisory comes through `react-scripts`, i.e. build-time or dev-server tooling:
- critical / high: websocket-driver (webpack-dev-server's socket), webpack-dev-middleware, nth-check, svgo, postcss, serialize-javascript, underscore;
- moderate / low: webpack-dev-server, css-what, glob, uuid, @tootallnate/once.

None of them is shipped as code in the production static build that students load. The dev server is not used in production (the platform serves `build/`). **Decision: recorded, no upgrade.** Replacing react-scripts is a build-system change with no proven behaviour safety.

Re-run: `cd /app/backend && pip-audit -l` · `cd /app/frontend && yarn audit --groups dependencies`
