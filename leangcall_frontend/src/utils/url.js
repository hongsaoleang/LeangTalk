// Normalize backend media/attachment URLs to same-origin relative paths so they
// route through the Vite proxy instead of loading http://...:8000 (which would be
// blocked as mixed content from the HTTPS frontend).
export function toRelativeMedia(url) {
  if (!url) return null;
  if (url.startsWith("http://") || url.startsWith("https://")) {
    try {
      const u = new URL(url);
      // Only rewrite URLs pointing at the backend (port 8000); leave other
      // absolute URLs (e.g. external https images) untouched.
      if (u.port === "8000") return `${u.pathname}${u.search}${u.hash}`;
      return url;
    } catch {
      return url;
    }
  }
  return url;
}