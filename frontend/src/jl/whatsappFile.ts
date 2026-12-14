// Phase 24: sending a file straight into WhatsApp needs a native share module Wit Cards does not ship. It always
// answers false, so the share card falls back to the phone's own share sheet (with the WhatsApp link beside it).
export async function sendFileToWhatsApp(_o: { url?: string; type?: string; filename?: string; urls?: string[]; filenames?: string[]; message: string }): Promise<boolean> {
  return false;
}
