<template>
  <AppShell eyebrow="People" title="Requests">
    <template #action>
      <router-link to="/search-users" class="primary-button">Search</router-link>
    </template>

    <section class="card compact-card">
      <div v-if="loading" class="empty-state compact-state">Loading...</div>
      <p v-else-if="error" class="error-text">{{ error }}</p>
      <div v-else-if="requests.length === 0" class="empty-state compact-state">No requests.</div>

      <div v-else class="person-list">
        <article v-for="request in requests" :key="request.id" class="person-row">
          <div class="person-main">
            <span class="avatar">{{ request.requester.username.charAt(0).toUpperCase() }}</span>
            <div class="truncate">
              <strong>{{ request.requester.username }}</strong>
              <span>{{ request.requester.email }}</span>
            </div>
          </div>
          <div class="card-actions">
            <button class="success-button" @click="acceptRequest(request.id)">Accept</button>
            <button class="danger-button" @click="rejectRequest(request.id)">Reject</button>
          </div>
        </article>
      </div>
    </section>
  </AppShell>
</template>

<script setup>
import { onMounted, ref } from "vue";
import AppShell from "@/components/AppShell.vue";
import { useAuthStore } from "@/stores/auth";

const authStore = useAuthStore();
const requests = ref([]);
const loading = ref(false);
const error = ref("");

async function loadRequests() {
  loading.value = true;
  error.value = "";
  try {
    requests.value = await authStore.getFriendRequests();
  } catch (err) {
    error.value = "Failed to load requests.";
  } finally {
    loading.value = false;
  }
}

async function acceptRequest(friendshipId) {
  try {
    await authStore.acceptFriendRequest(friendshipId);
    requests.value = requests.value.filter((request) => request.id !== friendshipId);
  } catch (err) {
    alert(err.response?.data?.detail || "Failed to accept request.");
  }
}

async function rejectRequest(friendshipId) {
  try {
    await authStore.rejectFriendRequest(friendshipId);
    requests.value = requests.value.filter((request) => request.id !== friendshipId);
  } catch (err) {
    alert(err.response?.data?.detail || "Failed to reject request.");
  }
}

onMounted(loadRequests);
</script>
