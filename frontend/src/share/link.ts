// Phase 144 (REQ-14401): the one link at the end of every share caption. EXPO_PUBLIC_SHARE_URL when it is a real
// (non-preview) https host, otherwise the Play listing. Never a placeholder.
export const PLAY_URL = "https://play.google.com/store/apps/details?id=com.witcards.app";

export function shareLinkFrom(raw: string | undefined | null): string {
  const u = (raw || "").trim();
  if (!/^https:\/\/[a-z0-9.-]+\.[a-z]{2,}(\/|$)/i.test(u)) return PLAY_URL;
  if (/preview\.emergentagent\.com|localhost|127\.0\.0\.1|ngrok|\.local(\/|$)/i.test(u)) return PLAY_URL;
  return u;
}

export const shareLink = (): string => shareLinkFrom(process.env.EXPO_PUBLIC_SHARE_URL);
