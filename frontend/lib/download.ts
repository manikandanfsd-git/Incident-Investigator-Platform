/**
 * Shared client-side download mechanism. Every export in this app (the whole
 * investigation, a single communication draft) ends up here — one Blob+anchor
 * implementation rather than one per export type.
 */

export function triggerDownload(filename: string, content: string, mimeType: string): void {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);

  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  document.body.removeChild(anchor);

  // Deferred so the click has time to start the download before the URL dies.
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

/** Turns free text into a filesystem-safe, lowercase-hyphenated slug for filenames. */
export function slugify(text: string): string {
  return (
    text
      .toLowerCase()
      .trim()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "") || "untitled"
  );
}
