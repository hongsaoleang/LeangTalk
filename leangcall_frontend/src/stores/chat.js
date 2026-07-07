import { defineStore } from "pinia";
import { ref, computed } from "vue";
import api from "@/services/api";

export const useChatStore = defineStore("chat", () => {
  const unreadCounts = ref({});
  const loading = ref(false);

  const totalUnread = computed(() =>
    Object.values(unreadCounts.value).reduce((sum, n) => sum + n, 0)
  );

  async function fetchUnreadCounts() {
    loading.value = true;
    try {
      const response = await api.get("/chat/unread-counts/");
      unreadCounts.value = response.data;
    } catch (err) {
      console.error("Failed to load unread counts", err);
    } finally {
      loading.value = false;
    }
  }

  function setUnread(roomId, count) {
    unreadCounts.value = { ...unreadCounts.value, [roomId]: count };
  }

  function clearUnread(roomId) {
    const next = { ...unreadCounts.value };
    delete next[roomId];
    unreadCounts.value = next;
  }

  function incrementUnread(roomId) {
    unreadCounts.value = {
      ...unreadCounts.value,
      [roomId]: (unreadCounts.value[roomId] || 0) + 1,
    };
  }

  return {
    unreadCounts,
    totalUnread,
    loading,
    fetchUnreadCounts,
    setUnread,
    clearUnread,
    incrementUnread,
  };
});
