<template>
  <AppShell eyebrow="Calls" title="Call History">
    <template #action>
      <router-link to="/messages" class="secondary-button">Messages</router-link>
    </template>

    <section class="card compact-card">
      <div v-if="loading" class="empty-state compact-state">Loading...</div>
      <div v-else-if="calls.length === 0" class="empty-state compact-state">No calls yet.</div>

      <div v-else class="person-list">
        <article v-for="call in calls" :key="call.id" class="person-row">
          <div class="person-main">
            <span class="avatar">{{ otherName(call).charAt(0).toUpperCase() }}</span>
            <div class="truncate">
              <strong>{{ otherName(call) }}</strong>
              <span class="muted">
                {{ call.call_type === "video" ? "📹 Video" : "📞 Audio" }} ·
                {{ call.call_status }} · {{ formatTime(call.created_at) }}
              </span>
            </div>
          </div>
          <button class="primary-button" @click="callAgain(call)">Call again</button>
        </article>
      </div>
    </section>
  </AppShell>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import AppShell from "@/components/AppShell.vue";
import { useAuthStore } from "@/stores/auth";
import { useCallsStore } from "@/stores/calls";

const authStore = useAuthStore();
const callsStore = useCallsStore();
const router = useRouter();

const calls = ref([]);
const loading = ref(false);

function otherName(call) {
  const meId = authStore.user?.id;
  if (call.caller?.id === meId) return call.receiver?.username || "Unknown";
  return call.caller?.username || "Unknown";
}

function otherId(call) {
  const meId = authStore.user?.id;
  return call.caller?.id === meId ? call.receiver?.id : call.caller?.id;
}

function formatTime(iso) {
  if (!iso) return "";
  return new Date(iso).toLocaleString();
}

async function callAgain(call) {
  const targetId = otherId(call);
  if (!targetId) return;
  try {
    await callsStore.initiateCall(targetId, call.call_type);
    router.push(`/call/${callsStore.activeCall.id}`);
  } catch (err) {
    alert(err.response?.data?.detail || "Failed to start call.");
  }
}

async function load() {
  loading.value = true;
  try {
    await callsStore.fetchHistory();
    calls.value = callsStore.history;
  } finally {
    loading.value = false;
  }
}

onMounted(async () => {
  if (!authStore.user) { try { await authStore.fetchProfile(); } catch (e) {} }
  load();
});
</script>
