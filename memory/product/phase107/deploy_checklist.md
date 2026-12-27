# Deploy checklist (owner ke liye, 1 screen)

1. **Publish** dabao (upar right). Build complete hone tak ruko.
2. Browser me kholo: `https://<prod-host>/api/health/deep` → `"ok": true` aur `"mode": "production"` dikhna chahiye.
3. `https://<prod-host>/api/openapi.json` → page khulna chahiye (200).
4. Deployment panel ke Expo Go QR se app kholo → Home, Colleges, Match, Quiz, Rank, sab ek baar tap karo. Koi blank screen nahi honi chahiye.
5. Colleges me sirf **naam** dikhne chahiye. Koi photo ya box nahi.
6. App me `/owner-speed` kholo → admin token daalo (Deployment → Secrets → `OWNER_ADMIN_TOKEN`) → Speed Score aur Errors dikhenge.
7. `/perf-lab` kholo → Home pe wapas aa jana chahiye (production me lab band hai).
8. Kuch galat lage → Emergent chat me **Rollback** → pichla checkpoint → phir Publish.
9. 1 din baad `/owner-speed` pe Errors dekho. Count badh raha ho to team ko batao.
