<template>
  <AppShell eyebrow="People" title="My QR Code">
    <template #action>
      <router-link to="/add-by-qr" class="secondary-button">Scan / Add</router-link>
    </template>

    <section class="card qr-card">
      <p class="section-copy">Show this code to a friend so they can add you instantly.</p>

      <div v-if="loading" class="empty-state compact-state">Generating QR...</div>
      <p v-else-if="error" class="error-text">{{ error }}</p>

      <div v-else class="qr-display">
        <img v-if="qrData" :src="qrData" alt="My QR code" class="qr-image" />
        <div class="qr-user">
          <span class="avatar large">{{ userInitial }}</span>
          <div>
            <strong>{{ qrUsername || user?.username }}</strong>
            <span class="muted">leangtalk://add/{{ userId }}</span>
          </div>
        </div>
        <button class="primary-button" @click="copyId">Copy my ID</button>
        <p v-if="copied" class="success-text">ID copied to clipboard!</p>
      </div>
    </section>
  </AppShell>
</template>

<script setup>
import { onMounted, ref, computed } from "vue";
import AppShell from "@/components/AppShell.vue";
import { useAuthStore } from "@/stores/auth";

const authStore = useAuthStore();
const qrData = ref("");
const qrUsername = ref("");
const userId = ref("");
const loading = ref(false);
const error = ref("");
const copied = ref(false);

const userInitial = computed(() => authStore.user?.username?.charAt(0).toUpperCase() || "L");

async function loadQR() {
  loading.value = true;
  error.value = "";
  try {
    const data = await authStore.getMyQR();
    qrData.value = data.qr;
    qrUsername.value = data.username;
    userId.value = data.user_id;
  } catch (err) {
    error.value = "Failed to generate QR code.";
  } finally {
    loading.value = false;
  }
}

async function copyId() {
  try {
    await navigator.clipboard.writeText(userId.value);
    copied.value = true;
    setTimeout(() => (copied.value = false), 2000);
  } catch (err) {
    copied.value = false;
  }
}

onMounted(async () => {
  if (!authStore.user) {
    try {
      await authStore.fetchProfile();
    } catch (err) {
      /* ignore */
    }
  }
  loadQR();
});
</script>

<style scoped>
.qr-card {
  max-width: 560px;
}
.qr-display {
  display: grid;
  justify-items: center;
  gap: 18px;
  margin-top: 8px;
}
.qr-image {
  width: 240px;
  height: 240px;
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 12px;
  background: #fff;
}
.qr-user {
  display: flex;
  align-items: center;
  gap: 14px;
  text-align: left;
}
.qr-user strong {
  display: block;
  color: var(--ink);
}
</style>
