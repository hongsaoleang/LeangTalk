<template>
  <AppShell eyebrow="Home" title="LeangTalk">
    <section class="card welcome-card">
      <div class="welcome-block">
        <h2>Welcome back, {{ authStore.user?.username || "friend" }}!</h2>
        <p class="muted">
          Jump into a room, message someone, or update your profile colors.
        </p>
      </div>
    </section>

    <section class="home-grid">
      <router-link to="/rooms" class="home-tile">
        <span class="tile-art" style="background: linear-gradient(135deg, #2f7bff, #38bdf8)">
          <svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5h9v8H7l-3 3z"/><path d="M9 17h8l3 3v-9a2 2 0 0 0-2-2h-3"/></svg>
        </span>
        <span class="tile-text"><strong>Rooms</strong><span>Group & text chat</span></span>
      </router-link>

      <router-link to="/messages" class="home-tile">
        <span class="tile-art" style="background: linear-gradient(135deg, #ec4899, #fb7185)">
          <svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>
        </span>
        <span class="tile-text"><strong>Messages</strong><span>Direct conversations</span></span>
      </router-link>

      <router-link to="/friends" class="home-tile">
        <span class="tile-art" style="background: linear-gradient(135deg, #10b981, #34d399)">
          <svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M16 5a3 3 0 0 1 0 6"/><path d="M18 20a6 6 0 0 0-3-5"/></svg>
        </span>
        <span class="tile-text"><strong>Friends</strong><span>Call & message</span></span>
      </router-link>

      <router-link to="/search" class="home-tile">
        <span class="tile-art" style="background: linear-gradient(135deg, #f59e0b, #fbbf24)">
          <svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>
        </span>
        <span class="tile-text"><strong>Search</strong><span>People & messages</span></span>
      </router-link>

      <router-link to="/friend-requests" class="home-tile">
        <span class="tile-art" style="background: linear-gradient(135deg, #8b5cf6, #a78bfa)">
          <svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8a6 6 0 1 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/></svg>
        </span>
        <span class="tile-text"><strong>Requests</strong><span>Review invites</span></span>
      </router-link>

      <router-link to="/my-qr" class="home-tile">
        <span class="tile-art" style="background: linear-gradient(135deg, #06b6d4, #22d3ee)">
          <svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 14h3v3M21 14v7M17 21h4M14 17v4"/></svg>
        </span>
        <span class="tile-text"><strong>My QR</strong><span>Share to add</span></span>
      </router-link>

      <router-link to="/add-by-qr" class="home-tile">
        <span class="tile-art" style="background: linear-gradient(135deg, #6366f1, #818cf8)">
          <svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7V5a1 1 0 0 1 1-1h2M17 4h2a1 1 0 0 1 1 1v2M20 17v2a1 1 0 0 1-1 1h-2M7 20H5a1 1 0 0 1-1-1v-2"/><rect x="8" y="8" width="8" height="8" rx="1"/><path d="M3 12h18" stroke-dasharray="2 3"/></svg>
        </span>
        <span class="tile-text"><strong>Add by QR</strong><span>Scan to connect</span></span>
      </router-link>

      <router-link to="/call-history" class="home-tile">
        <span class="tile-art" style="background: linear-gradient(135deg, #ef4444, #fb7185)">
          <svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
        </span>
        <span class="tile-text"><strong>Calls</strong><span>Call history</span></span>
      </router-link>

      <router-link to="/profile" class="home-tile">
        <span class="tile-art" style="background: linear-gradient(135deg, #38bdf8, #2f7bff)">
          <svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg>
        </span>
        <span class="tile-text"><strong>Profile</strong><span>Avatar & background color</span></span>
      </router-link>
    </section>
  </AppShell>
</template>

<script setup>
import AppShell from "@/components/AppShell.vue";
import { useAuthStore } from "@/stores/auth";

const authStore = useAuthStore();
</script>

<style scoped>
/* Welcome card spans the full content width (overrides .compact-card max-width). */
.welcome-card {
  max-width: none;
  margin-bottom: 18px;
  background:
    linear-gradient(135deg, rgba(47, 123, 255, 0.18), rgba(56, 189, 248, 0.06)),
    var(--panel);
}
.welcome-block { padding: 10px 6px; }
.welcome-block h2 { margin: 0; font-size: clamp(1.5rem, 2.4vw, 2.1rem); color: var(--ink); }
.welcome-block .muted { margin: 10px 0 0; max-width: 620px; }

.home-grid { margin-top: 4px; }
/* Feature tiles: image on top, label at the bottom. */
.home-tile {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 16px;
  min-height: 150px;
}
.tile-art {
  width: 54px;
  height: 54px;
  border-radius: 15px;
  display: grid;
  place-items: center;
  box-shadow: 0 12px 26px rgba(2, 8, 23, 0.45);
  transition: transform 0.18s ease;
}
.tile-art svg { width: 27px; height: 27px; }
.home-tile:hover .tile-art { transform: scale(1.08) rotate(-2deg); }
.tile-text { display: grid; gap: 3px; }
.home-tile strong { font-size: 1.2rem; }

@media (max-width: 640px) {
  .home-tile { min-height: 120px; }
  .tile-art { width: 46px; height: 46px; }
  .home-tile strong { font-size: 1.1rem; }
}
</style>
