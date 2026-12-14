// The PDF as a file in the phone's cache, for the share sheet (native only; pdfFile.web.ts stands in on the web).
import { File, Paths } from "expo-file-system";

export function cacheFile({ name, bytes }: { name: string; bytes: Uint8Array }) {
  const file = new File(Paths.cache, name);
  if (file.exists) file.delete();
  file.write(bytes);
  return file;
}
