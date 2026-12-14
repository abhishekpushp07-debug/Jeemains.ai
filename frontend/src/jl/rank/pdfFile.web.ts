// The web downloads PDFs straight from memory (pdf.ts), so it never needs a cache file or the file system module.
export function cacheFile(_: { name: string; bytes: Uint8Array }): { uri: string } {
  throw new Error("PDF file share is phone-only.");
}
