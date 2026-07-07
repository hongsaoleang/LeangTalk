<template>
  <AppShell eyebrow="People" title="Search Users">
    <template #action>
      <router-link to="/friend-requests" class="secondary-button">Requests</router-link>
    </template>

    <section class="card compact-card">
      <input
        v-model.trim="query"
        type="search"
        class="search-input"
        placeholder="Username or email"
        @input="debouncedSearch"
      />

      <div v-if="loading" class="empty-state compact-state">Searching...</div>
      <p v-else-if="error" class="error-text">{{ error }}</p>
      <div v-else-if="query.length > 1 && users.length === 0" class="empty-state compact-state">
        No users found.
      </div>
      <div v-else-if="query.length < 2" class="empty-state compact-state">
        Type 2+ characters.
      </div>

      <div v-else class="person-list">
        <article v-for="user in users" :key="user.id" class="person-row">
          <div class="person-main">
            <span class="avatar">{{ user.username.charAt(0).toUpperCase() }}</span>
            <div class="truncate">
              <strong>{{ user.username }}</strong>
              <span>{{ user.email }}</span>
            </div>
          </div>

          <div class="card-actions">
            <button
              v-if="user.friendship_status === 'none'"
              class="primary-button"
              @click="sendRequest(user)"
            >
              Add
            </button>
            <button
              v-else-if="user.friendship_status === 'sent'"
              class="ghost-button"
              @click="cancelRequest(user)"
            >
              Cancel
            </button>
            <button
              v-else-if="user.friendship_status === 'received'"
              class="success-button"
              @click="acceptRequest(user)"
            >
              Accept
            </button>
            <span v-else class="status-pill">{{ statusLabel(user.friendship_status) }}</span>
          </div>
        </article>
      </div>
    </section>
  </AppShell>
</template>

<script setup>
import { ref } from "vue";
import AppShell from "@/components/AppShell.vue";
import { useAuthStore } from "@/stores/auth";

const authStore = useAuthStore();
const query = ref("");
const users = ref([]);
const loading = ref(false);
const error = ref("");
let debounceTimer;

function debouncedSearch() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(search, 350);
}

function statusLabel(status) {
  return status === "accepted" ? "Friends" : status || "Checking";
}

async function search() {
  if (query.value.length < 2) {
    users.value = [];
    return;
  }

  loading.value = true;
  error.value = "";
  try {
    users.value = await authStore.searchUsers(query.value);
  } catch (err) {
    error.value = err.response?.data?.detail || "Search failed.";
  } finally {
    loading.value = false;
  }
}

async function sendRequest(user) {
  try {
    await authStore.sendFriendRequest(user.id);
    user.friendship_status = "sent";
  } catch (err) {
    alert(err.response?.data?.detail || "Failed to send request.");
  }
}

async function cancelRequest(user) {
  try {
    const request = await authStore.findRequestWithUser(user.id);
    if (request) await authStore.cancelFriendRequest(request.id);
    user.friendship_status = "none";
  } catch (err) {
    alert("Failed to cancel request.");
  }
}

async function acceptRequest(user) {
  try {
    const request = await authStore.findRequestWithUser(user.id);
    if (request) await authStore.acceptFriendRequest(request.id);
    user.friendship_status = "accepted";
  } catch (err) {
    alert("Failed to accept request.");
  }
}
</script>
