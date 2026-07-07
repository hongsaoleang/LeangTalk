// API & WebSocket base URLs.
//
// DEV (local):  Vite proxies /api and /ws to localhost:8000, so both are
//               same-origin (empty string) — no CORS, no mixed content.
//
// PROD (split): Set VITE_API_BASE and VITE_WS_BASE env vars when building
//               so the frontend talks to the backend on a different domain.
//               Example:
//                 VITE_API_BASE=https://leangtalk-api.onrender.com
//                 VITE_WS_BASE=wss://leangtalk-api.onrender.com

export const API_BASE = import.meta.env.VITE_API_BASE || "";
export const WS_BASE = import.meta.env.VITE_WS_BASE ||
  (typeof window !== "undefined" && window.location
    ? `wss://${window.location.host}`
    : "wss://localhost:5173");