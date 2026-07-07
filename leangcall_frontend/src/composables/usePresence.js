import { onMounted, onUnmounted, ref } from "vue";
import { useAuthStore } from "@/stores/auth";

export function usePresence() {
  const authStore = useAuthStore();
  let heartbeatTimer = null;

  function start() {
    authStore.heartbeat();
    heartbeatTimer = setInterval(() => authStore.heartbeat(), 25000);
  }

  function stop() {
    if (heartbeatTimer) {
      clearInterval(heartbeatTimer);
      heartbeatTimer = null;
    }
  }

  onMounted(start);
  onUnmounted(stop);

  return { start, stop };
}

export function useOnlineFriends(intervalMs = 20000) {
  const authStore = useAuthStore();
  const onlineFriends = ref([]);
  const onlineIds = ref(new Set());
  let timer = null;

  async function refresh() {
    try {
      const list = await authStore.getOnlineFriends();
      onlineFriends.value = list;
      onlineIds.value = new Set(list.map((u) => String(u.id)));
    } catch (err) {
      /* ignore */
    }
  }

  function isOnline(userId) {
    return onlineIds.value.has(String(userId));
  }

  onMounted(() => {
    refresh();
    timer = setInterval(refresh, intervalMs);
  });
  onUnmounted(() => {
    if (timer) clearInterval(timer);
  });

  return { onlineFriends, isOnline, refresh };
}
