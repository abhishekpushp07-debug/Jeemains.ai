// Phase 106 part 2: register public/sw.js, but only in an exported build, where the page loads content-hashed bundles. The
// preview's dev server serves one unhashed bundle, so it registers nothing there. Registered a few seconds after
// launch, so it never competes with the cold start.
export function registerStaticCache() {
  if (typeof navigator === "undefined" || !("serviceWorker" in navigator)) return;
  if (!document.querySelector('script[src*="/_expo/static/js/web/"]')) return;
  setTimeout(() => { void navigator.serviceWorker.register("/sw.js").catch(() => undefined); }, 3000);
}
