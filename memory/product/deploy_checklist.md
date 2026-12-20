# Deploy checklist (owner / root) — confirm on the production deployment

1. **X-Real-IP / X-Forwarded-For (Phase 71).** `features/accounts/router.py::client_ip()` trusts `X-Real-IP` first, then reads
   X-Forwarded-For from the right (drops the load balancer hop, skips Cloudflare / Google LB / private hops).
   In the preview the edge overwrites any client-sent X-Real-IP and XFF ends `<client>, <cloudflare>, <google-lb>`.
   On production, confirm with one request carrying a fake `X-Real-IP: 9.9.9.9` and `X-Forwarded-For: 1.2.3.4`:
   the backend must log the real client address, not 9.9.9.9 / 1.2.3.4 / the load balancer. If production's edge passes
   X-Real-IP through unchanged, drop the X-Real-IP branch before launch (every per-IP limit depends on this).
2. **Request size.** The 1 MB cap checks Content-Length only (chunked bodies not capped) — accepted for now.
3. **Legal text.** Terms / Privacy are "Draft — review before launch": entity name, grievance officer, contact email,
   parental consent wording for under-18s (DPDP Act 2023).
4. **Dev routes.** `EXPO_PUBLIC_DEV_ROUTES` must not matter in production (`/design-lab` also requires `__DEV__`).
