// The browser copy of src/push/push.ts: browsers get no JEELIVE notifications, so nothing here asks or sends anything,
// and the Home card and the Account row do not show (expo-notifications is never loaded on the web).
import { ApiError } from "@/src/api/client";

export type PushState = "unknown" | "on" | "off" | "denied" | "blocked" | "unavailable";
export const PUSH_SUPPORTED = false;
export const usePushState = (): PushState => "unavailable";
export const refreshPushState = async (_uid: string) => {};
export const turnOnPush = async (_uid: string): Promise<PushState> => "unavailable";
export const turnOffPush = async (_uid: string) => {};
export const syncPush = async (_uid: string) => {};
export const unlinkPush = async (_uid: string) => {};
export const watchAddress = (_uid: string) => () => {};
export const routeOf = (_data: any) => "/(tabs)";
export const onPushOpen = (_open: (route: string) => void) => () => {};
export const cardDismissed = async (_uid: string) => true;
export const dismissCard = async (_uid: string) => true;
export { ApiError };
