<template>
  <AppShell eyebrow="Admin" title="Users">
    <!-- overview stat tiles: how many users / online / banned / staff -->
    <section class="admin-stats clean-stats">
      <div class="stat-tile">
        <strong>{{ stats.users ?? 0 }}</strong><span>Total users</span>
      </div>
      <div class="stat-tile">
        <strong class="online-num">{{ stats.online ?? 0 }}</strong><span>Online now</span>
      </div>
      <div class="stat-tile">
        <strong class="banned-num">{{ stats.banned ?? 0 }}</strong><span>Banned</span>
      </div>
      <div class="stat-tile">
        <strong>{{ stats.staff ?? 0 }}</strong><span>Staff</span>
      </div>
    </section>

    <section class="card compact-card">
      <div class="admin-toolbar">
        <h2>Users ({{ users.length }})</h2>
        <input
          v-model="query"
          class="search-input admin-search"
          placeholder="Search by username or email..."
          @input="debouncedSearch"
        />
      </div>

      <div v-if="loading" class="empty-state compact-state">Loading users…</div>
      <div v-else-if="users.length === 0" class="empty-state compact-state">No users found.</div>

      <div v-else class="person-list">
        <article v-for="u in users" :key="u.id" class="person-row admin-row">
          <div class="person-main">
            <span class="avatar" :class="{ dim: !u.is_active }">{{ initial(u.username) }}</span>
            <div class="truncate">
              <strong>
                {{ u.username }}
                <span v-if="u.is_superuser" class="tag super">super</span>
                <span v-if="u.is_staff" class="tag staff">staff</span>
                <span v-if="!u.is_active" class="tag off">banned</span>
                <span v-if="u.online" class="tag live">online</span>
              </strong>
              <span class="muted">{{ u.email }}</span>
              <span class="muted">joined {{ formatDate(u.date_joined) }} · last seen {{ u.last_seen ? formatDate(u.last_seen) : "never" }}</span>
            </div>
          </div>

          <div class="card-actions">
            <button class="ghost-button small" @click="toggleDetail(u)">
              {{ openId === u.id ? "Hide" : "Details" }}
            </button>
            <button v-if="!u.is_staff" class="ghost-button small" @click="act(u, 'promote')">Make staff</button>
            <button v-else class="ghost-button small" @click="act(u, 'demote')">Remove staff</button>
            <button v-if="u.is_active" class="danger-button small" @click="act(u, 'ban')">Ban</button>
            <button v-else class="success-button small" @click="act(u, 'unban')">Unban</button>
            <button class="ghost-button small" @click="resetPassword(u)">Reset password</button>
            <button class="danger-button small" @click="act(u, 'delete')">Delete</button>
          </div>

          <!-- expandable: "see everything about a user" -->
          <div v-if="openId === u.id" class="user-detail">
            <div v-if="detailLoading" class="muted">Loading…</div>
            <template v-else-if="detail">
              <div class="detail-grid">
                <div class="detail-item"><span>Bio</span><strong>{{ detail.bio || "—" }}</strong></div>
                <div class="detail-item"><span>Status</span><strong>{{ detail.status }}</strong></div>
                <div class="detail-item"><span>Background</span><strong>{{ detail.background_color || "—" }}</strong></div>
                <div class="detail-item"><span>Avatar</span><strong>{{ detail.has_avatar ? "yes" : "no" }}</strong></div>
                <div class="detail-item"><span>Active</span><strong>{{ detail.is_active ? "yes" : "no" }}</strong></div>
                <div class="detail-item"><span>Staff</span><strong>{{ detail.is_staff ? "yes" : "no" }}</strong></div>
                <div class="detail-item"><span>Superuser</span><strong>{{ detail.is_superuser ? "yes" : "no" }}</strong></div>
                <div class="detail-item"><span>Date joined</span><strong>{{ formatDate(detail.date_joined) }}</strong></div>
                <div class="detail-item"><span>Last seen</span><strong>{{ detail.last_seen ? formatDate(detail.last_seen) : "never" }}</strong></div>
                <div class="detail-item detail-item-wide">
                  <span>Password (hashed — not reversible)</span>
                  <strong class="mono">{{ detail.password_hash || "—" }}</strong>
                </div>
              </div>
              <div class="counts-row">
                <div class="count-pill"><strong>{{ detail.counts.friends }}</strong><span>Friends</span></div>
                <div class="count-pill"><strong>{{ detail.counts.rooms }}</strong><span>Rooms</span></div>
                <div class="count-pill"><strong>{{ detail.counts.messages_sent }}</strong><span>Messages</span></div>
                <div class="count-pill"><strong>{{ detail.counts.calls_made }}</strong><span>Calls made</span></div>
                <div class="count-pill"><strong>{{ detail.counts.calls_received }}</strong><span>Calls received</span></div>
                <div class="count-pill"><strong>{{ detail.counts.calls_total }}</strong><span>Total calls</span></div>
              </div>
            </template>
          </div>
        </article>
      </div>
    </section>

    <p v-if="msg" class="success-text">{{ msg }}</p>
    <p v-if="error" class="error-text">{{ error }}</p>
  </AppShell>
</template>

<script setup>
import { onMounted, ref } from "vue";
import AppShell from "@/components/AppShell.vue";
import { useAuthStore } from "@/stores/auth";

const authStore = useAuthStore();
const stats = ref({});
const users = ref([]);
const query = ref("");
const loading = ref(false);
const msg = ref("");
const error = ref("");
let t;

const openId = ref(null);
const detail = ref(null);
const detailLoading = ref(false);

function initial(name) {
  return (name || "?").charAt(0).toUpperCase();
}
function formatDate(iso) {
  if (!iso) return "";
  return new Date(iso).toLocaleString();
}
function debouncedSearch() {
  clearTimeout(t);
  t = setTimeout(loadUsers, 300);
}

async function loadStats() {
  try {
    stats.value = await authStore.getAdminStats();
  } catch (e) {
    error.value = "Failed to load stats. Admin only.";
  }
}

async function loadUsers() {
  loading.value = true;
  try {
    const data = await authStore.getAdminUsers(query.value);
    users.value = data.results;
  } catch (e) {
    error.value = "Failed to load users.";
  } finally {
    loading.value = false;
  }
}

async function toggleDetail(u) {
  if (openId.value === u.id) {
    openId.value = null;
    detail.value = null;
    return;
  }
  openId.value = u.id;
  detail.value = null;
  detailLoading.value = true;
  try {
    detail.value = await authStore.getAdminUserDetail(u.id);
  } catch (e) {
    error.value = "Failed to load user detail.";
  } finally {
    detailLoading.value = false;
  }
}

async function act(u, action) {
  const confirmMsg = {
    delete: `Delete ${u.username} permanently? This cannot be undone.`,
    ban: `Ban ${u.username}? They will no longer be able to log in.`,
  }[action];
  if (confirmMsg && !confirm(confirmMsg)) return;
  msg.value = "";
  error.value = "";
  try {
    const res = await authStore.adminUserAction(u.id, action);
    msg.value = res.detail || `${action} applied to ${u.username}.`;
    await loadUsers();
    await loadStats();
    if (openId.value === u.id) {
      // refresh open detail
      detail.value = await authStore.getAdminUserDetail(u.id).catch(() => detail.value);
    }
  } catch (e) {
    error.value = e.response?.data?.detail || "Action failed.";
  }
}

async function resetPassword(u) {
  const np = prompt(`Set a new password for ${u.username} (min 8 characters):`);
  if (np === null) return;
  if (np.length < 8) {
    error.value = "Password must be at least 8 characters.";
    return;
  }
  msg.value = "";
  error.value = "";
  try {
    const res = await authStore.adminUserAction(u.id, "set_password", { new_password: np });
    msg.value = res.detail || `Password updated for ${u.username}.`;
  } catch (e) {
    error.value = e.response?.data?.detail || "Failed to reset password.";
  }
}

onMounted(async () => {
  if (!authStore.user) {
    try { await authStore.fetchProfile(); } catch (e) {}
  }
  loadStats();
  loadUsers();
});
</script>

<style scoped>
.admin-stats {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 14px;
  margin-bottom: 18px;
}
.stat-tile {
  border: 1px solid var(--line);
  border-radius: 14px;
  background: var(--panel);
  padding: 16px;
  backdrop-filter: blur(16px);
}
.stat-tile strong { display: block; color: var(--ink); font-size: 1.7rem; }
.stat-tile span { color: var(--muted); font-size: 0.82rem; }
.online-num { color: #4ade80; }
.banned-num { color: #fca5a5; }

.admin-toolbar {
  display: flex; align-items: center; justify-content: space-between;
  gap: 12px; flex-wrap: wrap; margin-bottom: 12px;
}
.admin-toolbar h2 { margin: 0; color: var(--ink); }
.admin-search { max-width: 300px; }

.tag {
  font-size: 0.66rem; font-weight: 800; padding: 2px 7px;
  border-radius: 999px; margin-left: 5px; vertical-align: middle;
}
.tag.super { background: rgba(245,158,11,0.2); color: #fcd34d; }
.tag.staff { background: rgba(47,123,255,0.2); color: var(--blue-light); }
.tag.off { background: rgba(239,68,68,0.2); color: #fca5a5; }
.tag.live { background: rgba(34,197,94,0.2); color: #4ade80; }

.ghost-button.small, .success-button.small, .danger-button.small {
  min-height: 0; padding: 6px 10px; font-size: 0.78rem;
}
.admin-row .person-main strong { display: block; }
.admin-row .person-main .muted { display: block; font-size: 0.8rem; }
.avatar.dim { opacity: 0.4; }

.user-detail {
  grid-column: 1 / -1;
  margin-top: 10px;
  padding: 14px;
  border-top: 1px solid var(--line);
}
.detail-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 10px;
  margin-bottom: 12px;
}
.detail-item { display: flex; flex-direction: column; gap: 2px; }
.detail-item span { color: var(--muted); font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.04em; }
.detail-item strong { color: var(--ink); font-size: 0.9rem; word-break: break-word; }
.detail-item-wide { grid-column: 1 / -1; }
.mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.78rem; color: var(--muted); word-break: break-all; }
.counts-row {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(110px, 1fr));
  gap: 10px;
}
.count-pill {
  border: 1px solid var(--line); border-radius: 10px;
  padding: 10px; text-align: center; background: var(--panel);
}
.count-pill strong { display: block; color: var(--ink); font-size: 1.3rem; }
.count-pill span { color: var(--muted); font-size: 0.72rem; }

@media (max-width: 640px) {
  .admin-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .stat-tile strong { font-size: 1.35rem; }
  .admin-toolbar { flex-direction: column; align-items: stretch; }
  .admin-search { max-width: none; }
  .admin-row .card-actions { flex-wrap: wrap; gap: 4px; }
  .admin-row .card-actions button { padding: 5px 8px; font-size: 0.72rem; }
}
</style>