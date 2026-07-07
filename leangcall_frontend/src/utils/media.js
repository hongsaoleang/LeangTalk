// Shared helpers for getUserMedia / getDisplayMedia secure-context handling.
//
// Why this exists:
// navigator.mediaDevices is only available in a "secure context" — i.e. an
// https:// page, or http://localhost / http://127.0.0.1. On any other origin
// (a LAN IP over http://, or an https:// page whose self-signed certificate the
// browser refuses to trust), navigator.mediaDevices is `undefined`, so calling
// navigator.mediaDevices.getUserMedia throws a raw TypeError such as:
//   "undefined is not an object (evaluating 'navigator.mediaDevices.getUserMedia')"
// This helper lets every call site produce one clear, actionable message.

export function mediaSupported() {
  return (
    typeof navigator !== "undefined" &&
    !!navigator.mediaDevices &&
    typeof navigator.mediaDevices.getUserMedia === "function"
  );
}

// A human-readable reason for why media is unavailable, or "" if it is fine.
export function mediaContextError(action = "Camera/microphone") {
  const host = window.location.hostname;
  const isLocal = host === "localhost" || host === "127.0.0.1" || host === "[::1]";
  if (window.location.protocol === "https:" || isLocal) {
    // Secure context, but the browser still denies the mediaDevices API.
    // Usually the user dismissed/kept blocked the permission, or a browser
    // flag disabled it. Tell them how to re-enable it.
    return `${action} access is blocked by this browser. Tap the lock icon in the address bar, allow camera/microphone for this site, then reload the page.`;
  }
  // Plain http:// from a LAN/remote device, or an https page whose self-signed
  // cert was not trusted (so the browser treats the page as not secure).
  return (
    `${action} access requires a secure (HTTPS) page or localhost. ` +
    `Open https://localhost:5173 on this PC, or on your phone trust the LeangTalk ` +
    `self-signed certificate (Settings > Installed Profiles > enable as root), ` +
    `then open https://${host || "this-pc-ip"}:5173.`
  );
}

// Convenience: returns true only if it is safe to *call* getUserMedia right now.
export function canUseMedia() {
  return mediaSupported() && (
    window.location.protocol === "https:" ||
    window.location.hostname === "localhost" ||
    window.location.hostname === "127.0.0.1"
  );
}
