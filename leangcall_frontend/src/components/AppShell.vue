<template>
  <div class="workspace">
    <aside class="sidebar" :class="{ open: mobileNav }">
      <router-link to="/" class="app-brand" aria-label="LeangTalk dashboard">
        <span class="brand-mark"><AppLogo /></span>
        <span>LeangTalk</span>
      </router-link>

      <nav class="nav-links" aria-label="Workspace navigation" @click="mobileNav = false">
        <router-link to="/" class="nav-link" title="Dashboard">Dashboard</router-link>
        <router-link to="/rooms" class="nav-link" title="Rooms">Rooms</router-link>
        <router-link to="/messages" class="nav-link" title="Direct Messages">Messages</router-link>
        <router-link to="/friends" class="nav-link" title="Friends">Friends</router-link>
        <router-link to="/search" class="nav-link" title="Global search">Search</router-link>
        <router-link to="/search-users" class="nav-link" title="Find users">Find People</router-link>
        <router-link to="/friend-requests" class="nav-link" title="Requests">
          Requests
          <span v-if="requestsCount > 0" class="badge">{{ requestsCount }}</span>
        </router-link>
        <router-link to="/my-qr" class="nav-link" title="My QR">My QR</router-link>
        <router-link to="/add-by-qr" class="nav-link" title="Add by QR">Add by QR</router-link>
        <router-link to="/call-history" class="nav-link" title="Call History">Calls</router-link>
        <router-link v-if="authStore.user?.is_staff" to="/admin" class="nav-link admin-link" title="Admin dashboard">Admin</router-link>
        <router-link v-if="authStore.user?.is_staff" to="/manage-users" class="nav-link admin-link" title="Manage users">Users</router-link>
        <router-link to="/profile" class="nav-link" title="Profile">Profile</router-link>
      </nav>

      <div class="sidebar-footer">
        <div class="mini-user">
          <span class="avatar small">
            <img v-if="myAvatar" :src="myAvatar" alt="" />
            <span v-else class="avatar-letter">{{ userInitial }}</span>
          </span>
          <div class="truncate">
            <strong>{{ authStore.user?.username || "Guest" }}</strong>
            <span class="status-pill neutral">{{ authStore.user?.status || "offline" }}</span>
          </div>
        </div>
        <button class="ghost-button" @click="logout">Logout</button>
      </div>
    </aside>

    <div v-if="mobileNav" class="nav-backdrop" @click="mobileNav = false"></div>
    <main class="content-shell">
      <header class="topbar">
        <div class="page-title">
          <p v-if="eyebrow" class="eyebrow">{{ eyebrow }}</p>
          <h1>{{ title }}</h1>
        </div>
        <div class="topbar-actions">
          <button class="hamburger" @click="mobileNav = !mobileNav" aria-label="Menu">&#9776;</button>
          <div class="notif-wrapper">
            <button class="icon-button" @click="toggleNotifications" aria-label="Notifications">
              <span class="icon-bell">&#128276;</span>
              <span v-if="notifStore.unreadCount > 0" class="badge accent">{{ notifStore.unreadCount }}</span>
            </button>
            <div v-if="showNotifications" class="notif-dropdown">
              <div class="notif-header">
                <strong>Notifications</strong>
                <button class="ghost-button small" @click="notifStore.markAllRead()">Mark all read</button>
              </div>
              <div class="notif-list">
                <div v-if="notifStore.items.length === 0" class="notif-empty">No notifications yet.</div>
                <article
                  v-for="n in notifStore.items"
                  :key="n.id"
                  class="notif-item"
                  :class="{ unread: !n.is_read }"
                  @click="handleNotifClick(n)"
                >
                  <span class="avatar small">{{ n.sender?.username?.charAt(0).toUpperCase() || "\u00B7" }}</span>
                  <div class="notif-body">
                    <strong>{{ n.title }}</strong>
                    <span class="muted">{{ n.body }}</span>
                    <span class="notif-time">{{ formatTime(n.created_at) }}</span>
                  </div>
                </article>
              </div>
            </div>
          </div>

                    <div class="topbar-user">
            <span class="avatar small topbar-avatar">
              <img v-if="myAvatar" :src="myAvatar" alt="" />
              <span v-else class="avatar-letter">{{ userInitial }}</span>
            </span>
            <button class="logout-btn" @click="logout" title="Logout" aria-label="Logout">&#9211;</button>
          </div>
          <slot name="action" />
        </div>
      </header>

      <slot />
    </main>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from "vue";
import { useRouter, useRoute } from "vue-router";
import AppShell from "@/components/AppShell.vue";
import AppLogo from "@/components/AppLogo.vue";
import { useAuthStore } from "@/stores/auth";
import { useNotificationsStore } from "@/stores/notifications";
import { useCallsStore } from "@/stores/calls";
import { useChatStore } from "@/stores/chat";
import { openNotificationSocket } from "@/services/websocket";
import { usePresence } from "@/composables/usePresence";
import { playNotification } from "@/services/sound";
import { avatarUrl } from "@/utils/avatar";

const props = defineProps({
  eyebrow: { type: String, default: "" },
  title: { type: String, required: true },
});

const router = useRouter();
const route = useRoute();
const authStore = useAuthStore();
const notifStore = useNotificationsStore();
const callsStore = useCallsStore();
const chatStore = useChatStore();
usePresence();

const showNotifications = ref(false);
const mobileNav = ref(false);
const requestsCount = ref(0);
const roomUnread = computed(() => chatStore.totalUnread);
const dmUnread = computed(() => chatStore.totalUnread);
const isDark = ref(localStorage.getItem("leangtalk_theme") === "dark");
let notifSocket = null;

const userInitial = computed(() => authStore.user?.username?.charAt(0).toUpperCase() || "L");
const myAvatar = computed(() => avatarUrl(authStore.user));


function toggleNotifications() {
  showNotifications.value = !showNotifications.value;
  if (showNotifications.value && notifStore.items.length === 0) {
    notifStore.fetchNotifications();
  }
}

function handleNotifClick(n) {
  notifStore.markRead(n.id);
  if (n.notification_type === "friend_request") router.push("/friend-requests");
  else if (n.notification_type === "room_invite" || n.notification_type === "message") router.push("/rooms");
  else if (n.notification_type === "call") router.push("/call-history");
  showNotifications.value = false;
}

function formatTime(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  return d.toLocaleString();
}

async function loadRequestsCount() {
  try {
    const reqs = await authStore.getFriendRequests("received");
    requestsCount.value = reqs.length;
  } catch (err) {
    /* ignore */
  }
}

function connectNotifications() {
  notifSocket = openNotificationSocket({
    onNotification: (data) => {
      notifStore.addNotification(data);
      if (data.type === "friend_request") requestsCount.value += 1;
      else if (data.type === "call") callsStore.setIncomingCall(data);
      else if (data.type === "message") {
        const inRoom = route.params.roomId === data.room_id;
        if (!inRoom) {
          chatStore.incrementUnread(data.room_id);
          playNotification();
        }
      }
    },
  });
}

function logout() {
  authStore.logout();
  router.push("/login");
}

onMounted(async () => {
  if (!authStore.user) {
    try {
      await authStore.fetchProfile();
    } catch (err) {
      /* ignore */
    }
  }
  notifStore.fetchUnreadCount();
  notifStore.fetchNotifications();
  loadRequestsCount();
  connectNotifications();
  chatStore.fetchUnreadCounts();
});

onUnmounted(() => {
  if (notifSocket) notifSocket.close();
});
</script>

<style scoped>
.topbar-actions { display: flex; align-items: center; gap: 12px; }
.topbar-user { display: flex; align-items: center; gap: 8px; }
.topbar-avatar { width: 36px; height: 36px; font-size: 0.85rem; }
.avatar-letter { color: #fff; font-weight: 800; font-size: inherit; display: grid; place-items: center; width: 100%; height: 100%; text-transform: uppercase; }
.logout-btn {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 10px;
  border: 1px solid rgba(239,68,68,0.4);
  background: rgba(239,68,68,0.12);
  color: #fca5a5;
  font-size: 0.95rem;
  cursor: pointer;
  transition: background 0.15s ease;
}
.logout-btn:hover { background: rgba(239,68,68,0.28); color: #fff; }
.icon-button {
  position: relative;
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border-radius: 12px;
  border: 1px solid var(--line-strong);
  background: rgba(47, 123, 255, 0.12);
  color: var(--ink);
  font-size: 1.1rem;
  transition: background 0.16s ease;
}
.icon-button:hover { background: rgba(47, 123, 255, 0.24); }
.badge {
  display: inline-grid;
  place-items: center;
  min-width: 18px;
  height: 18px;
  padding: 0 5px;
  margin-left: 6px;
  border-radius: 999px;
  background: rgba(126, 147, 191, 0.25);
  color: var(--ink-soft);
  font-size: 0.72rem;
  font-weight: 800;
}
.badge.accent {
  position: absolute;
  top: -5px;
  right: -5px;
  background: var(--red);
  color: #fff;
  box-shadow: 0 0 0 2px #0a1830;
}
.notif-wrapper { position: relative; }
.notif-dropdown {
  position: absolute;
  top: 50px;
  right: 0;
  width: 340px;
  max-height: 440px;
  overflow-y: auto;
  border: 1px solid var(--line-strong);
  border-radius: 16px;
  background: rgba(10, 24, 48, 0.96);
  backdrop-filter: blur(18px);
  box-shadow: var(--shadow);
  z-index: 60;
  color: var(--ink);
}
.notif-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  border-bottom: 1px solid var(--line);
}
.ghost-button.small { padding: 5px 10px; font-size: 0.78rem; min-height: 0; }
.notif-list { display: grid; }
.notif-empty { padding: 28px; text-align: center; color: var(--muted); }
.notif-item {
  display: flex;
  gap: 10px;
  padding: 12px 16px;
  cursor: pointer;
  border-bottom: 1px solid var(--line);
  transition: background 0.14s ease;
}
.notif-item:hover { background: rgba(47, 123, 255, 0.1); }
.notif-item.unread { background: rgba(47, 123, 255, 0.16); }
.notif-body strong { display: block; font-size: 0.9rem; color: var(--ink); }
.notif-body .muted { display: block; font-size: 0.82rem; color: var(--muted); }
.notif-time { display: block; margin-top: 3px; font-size: 0.72rem; color: var(--muted); }
.sidebar-footer { display: grid; gap: 12px; }
.sidebar-footer .ghost-button {
  color: var(--ink-soft);
  border-color: var(--line);
  background: rgba(255, 255, 255, 0.06);
}
.sidebar-footer .ghost-button:hover { background: rgba(47, 123, 255, 0.18); color: #fff; }
.status-pill.neutral { margin-top: 3px; }
.avatar.small { width: 34px; height: 34px; font-size: 0.9rem; }
.hamburger { display: none; place-items: center; width: 42px; height: 42px; border-radius: 12px; border: 1px solid var(--line-strong); background: rgba(47,123,255,0.12); color: var(--ink); font-size: 1.2rem; }
.nav-backdrop { display: none; }
@media (max-width: 980px) {
  .hamburger { display: grid; }
  .nav-backdrop { display: block; position: fixed; inset: 0; background: rgba(2,8,23,0.6); backdrop-filter: blur(4px); z-index: 40; }
  .sidebar { position: fixed; top: 0; left: 0; bottom: 0; width: 280px; transform: translateX(-100%); transition: transform 0.25s ease; z-index: 50; padding: 18px; }
  .sidebar.open { transform: translateX(0); box-shadow: 0 0 60px rgba(0,0,0,0.6); }
  .nav-links { grid-template-columns: 1fr !important; }
  .content-shell { padding: 16px; }
  .topbar { gap: 12px; }
  .page-title h1 { font-size: clamp(1.5rem, 5vw, 2.2rem); }
}
@media (max-width: 640px) {
  .sidebar { width: 260px; }
  .topbar { flex-direction: column; align-items: flex-start; gap: 10px; }
  .topbar-actions { width: 100%; justify-content: space-between; }
  .hamburger { width: 38px; height: 38px; }
  .icon-button { width: 38px; height: 38px; }
  .notif-dropdown { width: min(320px, 92vw); right: -8px; max-height: 70vh; }
  .sidebar-footer { gap: 8px; }
}</style>