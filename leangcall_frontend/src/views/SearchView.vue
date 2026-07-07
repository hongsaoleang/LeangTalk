<template>
  <AppShell eyebrow="Discover" title="Search">
    <section class="card compact-card">
      <input
        v-model.trim="query"
        type="search"
        class="search-input"
        placeholder="Search people or messages..."
        @input="debouncedSearch"
      />

      <div v-if="loading" class="empty-state compact-state">Searching...</div>
      <p v-else-if="error" class="error-text">{{ error }}</p>

      <template v-else>
        <div v-if="query.length < 2" class="empty-state compact-state">Type 2+ characters to search people and messages.</div>

        <template v-else>
          <h3 class="section-head">People</h3>
          <div v-if="users.length === 0" class="muted small">No people found.</div>
          <div v-else class="person-list">
            <article v-for="user in users" :key="user.id" class="person-row">
              <div class="person-main">
                <span class="avatar">{{ user.username.charAt(0).toUpperCase() }}</span>
                <div class="truncate">
                  <strong>{{ user.username }}</strong>
                  <span class="muted">{{ user.email }}</span>
                </div>
              </div>
              <div class="card-actions">
                <button v-if="user.friendship_status === 'none'" class="primary-button" @click="sendRequest(user)">Add</button>
                <span v-else-if="user.friendship_status === 'accepted'" class="status-pill">Friends</span>
                <span v-else class="status-pill neutral">{{ user.friendship_status }}</span>
              </div>
            </article>
          </div>

          <h3 class="section-head">Messages</h3>
          <div v-if="messages.length === 0" class="muted small">No messages found.</div>
          <div v-else class="person-list">
            <article v-for="m in messages" :key="m.id" class="person-row" style="cursor:pointer" @click="openMessage(m)">
              <div class="person-main">
                <span class="avatar">{{ m.sender.username.charAt(0).toUpperCase() }}</span>
                <div class="truncate">
                  <strong>{{ m.sender.username }} · {{ m.room.name }}</strong>
                  <span class="muted">{{ m.content }}</span>
                </div>
              </div>
              <span class="muted small">{{ formatTime(m.timestamp) }}</span>
            </article>
          </div>
        </template>
      </template>
    </section>
  </AppShell>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import AppShell from "@/components/AppShell.vue";
import { useAuthStore } from "@/stores/auth";

const authStore = useAuthStore();
const router = useRouter();
const query = ref("");
const users = ref([]);
const messages = ref([]);
const loading = ref(false);
const error = ref("");
let t;

function debouncedSearch() {
  clearTimeout(t);
  t = setTimeout(search, 300);
}

function formatTime(iso) {
  if (!iso) return "";
  return new Date(iso).toLocaleString();
}

async function search() {
  if (query.value.length < 2) { users.value = []; messages.value = []; return; }
  loading.value = true; error.value = "";
  try {
    const [u, m] = await Promise.all([
      authStore.searchUsers(query.value),
      authStore.searchMessages(query.value),
    ]);
    users.value = u; messages.value = m;
  } catch (err) {
    error.value = "Search failed.";
  } finally { loading.value = false; }
}

async function sendRequest(user) {
  try { await authStore.sendFriendRequest(user.id); user.friendship_status = "sent"; }
  catch (err) { alert(err.response?.data?.detail || "Failed."); }
}

function openMessage(m) { router.push(`/room/${m.room.id}`); }
</script>

<style scoped>
.section-head { margin: 18px 0 8px; color: var(--ink); font-size: 1rem; }
.small { font-size: 0.85rem; }
</style>
