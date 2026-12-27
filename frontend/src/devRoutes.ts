// Pre-deploy (root): the one dev/lab gate. EXPO_PUBLIC_DEV_ROUTES is a shared key (the deployed app gets the preview's "1"),
// so it counts only in a dev bundle (__DEV__) that talks to the preview or a local backend, never to the deployed one.
export const PREVIEW_BACKEND = /\.preview\.emergentagent\.com|\/\/localhost[:/]|\/\/127\.0\.0\.1[:/]/.test(`${process.env.EXPO_PUBLIC_BACKEND_URL ?? ""}/`);
export const DEV_ROUTES = __DEV__ && process.env.EXPO_PUBLIC_DEV_ROUTES === "1" && PREVIEW_BACKEND;
