<template>
  <AppShell eyebrow="Admin" title="Dashboard">
    <section class="admin-stats clean-stats">
      <div class="stat-tile">
        <strong>{{ stats.users || 0 }}</strong
        ><span>Registered users</span>
      </div>
      <div class="stat-tile">
        <strong>{{ stats.rooms || 0 }}</strong
        ><span>Rooms created</span>
      </div>
    </section>

    <section class="card compact-card">
      <div class="admin-toolbar">
        <h2>Users ({{ users.length }})</h2>
        <input
          v-model="query"
          class="search-input admin-search"
          placeholder="Search users..."
          @input="debouncedSearch"
        />
      </div>

      <div v-if="loading" class="empty-state compact-state">Loading...</div>
      <div v-else-if="users.length === 0" class="empty-state compact-state">
        No users.
      </div>
      <div v-else class="person-list">
        <article v-for="u in users" :key="u.id" class="person-row admin-row">
          <div class="person-main">
            <span class="avatar">{{ u.username.charAt(0).toUpperCase() }}</span>
            <div class="truncate">
              <strong>
                {{ u.username }}
                <span v-if="u.is_superuser" class="tag super">super</span>
                <span v-if="u.is_staff" class="tag staff">staff</span>
                <span v-if="!u.is_active" class="tag off">disabled</span>
              </strong>
              <span class="muted"
                >{{ u.email }} - joined {{ formatDate(u.date_joined) }} -
                {{ u.status }}</span
              >
            </div>
          </div>
          <div class="card-actions">
            <button
              v-if="!u.is_staff"
              class="ghost-button small"
              @click="act(u, 'promote')"
            >
              Make staff
            </button>
            <button v-else class="ghost-button small" @click="act(u, 'demote')">
              Remove staff
            </button>
            <button
              v-if="u.is_active"
              class="ghost-button small"
              @click="act(u, 'deactivate')"
            >
              Disable
            </button>
            <button
              v-else
              class="success-button small"
              @click="act(u, 'activate')"
            >
              Enable
            </button>
            <button class="danger-button small" @click="act(u, 'delete')">
              Delete
            </button>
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

function formatDate(iso) {
  if (!iso) return "";
  return new Date(iso).toLocaleDateString();
}
function debouncedSearch() {
  clearTimeout(t);
  t = setTimeout(loadUsers, 300);
}

async function loadStats() {
  try {
    stats.value = await authStore.getAdminStats();
  } catch (err) {
    error.value = "Failed to load stats. Admin only.";
  }
}

async function loadUsers() {
  loading.value = true;
  try {
    const data = await authStore.getAdminUsers(query.value);
    users.value = data.results;
  } catch (err) {
    error.value = "Failed to load users.";
  } finally {
    loading.value = false;
  }
}

async function act(u, action) {
  const confirmMsg = {
    delete: "Delete this user permanently?",
    deactivate: "Disable this user?",
  }[action];
  if (confirmMsg && !confirm(confirmMsg)) return;
  msg.value = "";
  error.value = "";
  try {
    await authStore.adminUserAction(u.id, action);
    msg.value = `${action} applied to ${u.username}.`;
    await loadUsers();
    await loadStats();
  } catch (err) {
    error.value = err.response?.data?.detail || "Action failed.";
  }
}

onMounted(async () => {
  if (!authStore.user) {
    try {
      await authStore.fetchProfile();
    } catch (e) {}
  }
  loadStats();
  loadUsers();
});
</script>

<style scoped>
.admin-stats {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 14px;
  margin-bottom: 18px;
}
.stat-tile {
  border: 1px solid var(--line);
  border-radius: 14px;
  background: var(--panel);
  padding: 18px;
  backdrop-filter: blur(16px);
}
.stat-tile strong {
  display: block;
  color: var(--ink);
  font-size: 1.8rem;
}
.stat-tile span {
  color: var(--muted);
  font-size: 0.85rem;
}
.admin-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}
.admin-toolbar h2 {
  margin: 0;
  color: var(--ink);
}
.admin-search {
  max-width: 280px;
}
.tag {
  font-size: 0.68rem;
  font-weight: 800;
  padding: 2px 7px;
  border-radius: 999px;
  margin-left: 5px;
  vertical-align: middle;
}
.tag.super {
  background: rgba(245, 158, 11, 0.2);
  color: #fcd34d;
}
.tag.staff {
  background: rgba(47, 123, 255, 0.2);
  color: var(--blue-light);
}
.tag.off {
  background: rgba(239, 68, 68, 0.2);
  color: #fca5a5;
}
.ghost-button.small,
.success-button.small,
.danger-button.small {
  min-height: 0;
  padding: 6px 10px;
  font-size: 0.78rem;
}
.admin-row .person-main strong {
  display: block;
}

@media (max-width: 640px) {
  .admin-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .stat-tile strong { font-size: 1.4rem; }
  .admin-toolbar { flex-direction: column; align-items: stretch; }
  .admin-search { max-width: none; }
  .admin-search .search-input { width: 100%; }
  .admin-row .card-actions { flex-wrap: wrap; gap: 4px; }
  .admin-row .card-actions button { padding: 5px 8px; font-size: 0.72rem; }
}
</style>
