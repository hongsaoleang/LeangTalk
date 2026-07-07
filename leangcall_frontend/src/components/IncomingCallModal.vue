<template>
  <div v-if="callsStore.incomingCall" class="incoming-overlay">
    <div class="incoming-card">
      <span class="avatar large">{{ callerInitial }}</span>
      <h2>Incoming {{ callsStore.incomingCall.call_type === "video" ? "Video" : "Audio" }} Call</h2>
      <p class="caller-name">{{ callerName }}</p>
      <div class="incoming-actions">
        <button class="control-button end" @click="reject">Decline</button>
        <button class="control-button accept" @click="accept">Accept</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue";
import { useRouter } from "vue-router";
import { useCallsStore } from "@/stores/calls";
import { playRingtone, stopRingtone } from "@/services/sound";
import { watch, onUnmounted } from "vue";

const callsStore = useCallsStore();

watch(
  () => callsStore.incomingCall,
  (call) => {
    if (call) playRingtone();
    else stopRingtone();
  },
  { immediate: true }
);

onUnmounted(stopRingtone);
const router = useRouter();

const callerName = computed(() => {
  const data = callsStore.incomingCall?.data || callsStore.incomingCall || {};
  return data.sender?.username || data.data?.sender_username || data.body?.split(" ")[0] || "Someone";
});
const callerInitial = computed(() => callerName.value.charAt(0).toUpperCase());

async function accept() {
  stopRingtone();
  const callId = callsStore.incomingCall?.data?.call_id || callsStore.incomingCall?.id;
  try {
    await callsStore.acceptCall(callId);
    router.push(`/call/${callId}`);
  } catch (err) {
    alert("Failed to accept call.");
    callsStore.clearIncomingCall();
  }
}

async function reject() {
  stopRingtone();
  const callId = callsStore.incomingCall?.data?.call_id || callsStore.incomingCall?.id;
  try {
    await callsStore.rejectCall(callId);
  } catch (err) {
    callsStore.clearIncomingCall();
  }
}
</script>

<style scoped>
.incoming-overlay {
  position: fixed;
  inset: 0;
  background: rgba(2, 8, 23, 0.75);
  backdrop-filter: blur(8px);
  display: grid;
  place-items: center;
  z-index: 500;
}
.incoming-card {
  display: grid;
  justify-items: center;
  gap: 12px;
  width: 360px;
  padding: 34px;
  border-radius: 22px;
  background: linear-gradient(160deg, rgba(14, 33, 80, 0.95), rgba(6, 13, 28, 0.95));
  border: 1px solid var(--line-strong);
  box-shadow: var(--shadow), 0 0 60px rgba(47, 123, 255, 0.3);
  text-align: center;
  color: var(--ink);
}
.avatar.large {
  width: 92px;
  height: 92px;
  font-size: 2.4rem;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--blue), var(--sky));
  box-shadow: 0 0 0 6px rgba(47, 123, 255, 0.18), 0 0 40px rgba(56, 189, 248, 0.5);
  animation: ring 1.6s ease-in-out infinite;
}
@keyframes ring {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.06); }
}
.incoming-card h2 { margin: 4px 0 0; }
.caller-name { margin: 0; color: var(--ink-soft); }
.incoming-actions { display: flex; gap: 22px; margin-top: 16px; }
.control-button {
  display: grid;
  place-items: center;
  width: 60px;
  height: 60px;
  border-radius: 50%;
  color: #fff;
  font-size: 1.5rem;
  border: none;
  transition: transform 0.15s ease;
}
.control-button:hover { transform: scale(1.08); }
.control-button.accept { background: linear-gradient(135deg, #22c55e, #15803d); box-shadow: 0 12px 30px rgba(34, 197, 94, 0.45); }
.control-button.end { background: linear-gradient(135deg, #ef4444, #b91c1c); box-shadow: 0 12px 30px rgba(239, 68, 68, 0.45); }
</style>
