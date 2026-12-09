// The phone's own contacts (Android and iPhone): permission and reading. The web has device.web.ts.
// SDK 58: the function API lives at "expo-contacts/legacy" (the root import is the class API; its old functions throw).
import * as Contacts from "expo-contacts/legacy";

export type Access = { granted: boolean; status: string; canAskAgain: boolean };
export type Raw = { name: string; numbers: string[] };

export const SUPPORTED = true;
export const getAccess = (): Promise<Access> => Contacts.getPermissionsAsync();
export const requestAccess = (): Promise<Access> => Contacts.requestPermissionsAsync();

/** Every contact with at least one phone number, read in pages so a big address book never stalls the screen. */
export async function readAll(): Promise<Raw[]> {
  const out: Raw[] = [];
  for (let offset = 0; ;) {
    const page = await Contacts.getContactsAsync({ fields: [Contacts.Fields.Name, Contacts.Fields.PhoneNumbers], pageSize: 500, pageOffset: offset });
    for (const c of page.data) {
      const numbers = (c.phoneNumbers || []).map((p) => p.number || p.digits || "").filter(Boolean);
      if (numbers.length) out.push({ name: c.name || "", numbers });
    }
    if (!page.hasNextPage || !page.data.length) return out;
    offset += page.data.length;
  }
}
