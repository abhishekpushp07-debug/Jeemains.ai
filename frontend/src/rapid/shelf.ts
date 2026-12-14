// Big text kept on the phone (the Rapid Fire card bank, a few MB): plain files, because key-value storage is for small
// values. Every call answers quietly (null / false) when the phone refuses; the app then works without a kept copy.
import { Directory, File, Paths } from "expo-file-system";

const root = () => new Directory(Paths.document, "witcards-kept-v1");
const valid = (name: string) => /^[a-z0-9][a-z0-9._-]{0,79}$/i.test(name);

export const shelf = {
  async read(name: string): Promise<string | null> {
    try {
      if (!valid(name)) return null;
      const file = new File(root(), name);
      return file.exists ? await file.text() : null;
    } catch { return null; }
  },
  /** Written beside the old copy first and moved over it, so a half-written file is never read. */
  async write(name: string, text: string): Promise<boolean> {
    try {
      if (!valid(name)) return false;
      root().create({ intermediates: true, idempotent: true });
      const temp = new File(root(), `${name}.tmp`);
      temp.write(text);
      temp.move(new File(root(), name));
      return true;
    } catch { return false; }
  },
};
