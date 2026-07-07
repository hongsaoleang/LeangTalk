import { defineStore } from "pinia";
import { ref, computed } from "vue";
import api from "@/services/api";

export const useNotificationsStore = defineStore("notifications", () => {
  const items = ref([]);
  const unreadCount = ref(0);
  const loading = ref(false);

  async function fetchNotifications() {
    loading.value = true;
    try {
      const response = await api.get("/notifications/", { params: { filter: "all" } });
      items.value = response.data.results;
      unreadCount.value = response.data.unread_count;
    } catch (err) {
      console.error("Failed to load notifications", err);
    } finally {
      loading.value = false;
    }
  }

  async function fetchUnreadCount() {
    try {
      const response = await api.get("/notifications/unread-count/");
      unreadCount.value = response.data.unread_count;
    } catch (err) {
      console.error("Failed to load unread count", err);
    }
  }

  async function markRead(notificationId) {
    try {
      await api.post(`/notifications/${notificationId}/read/`);
      const item = items.value.find((n) => n.id === notificationId);
      if (item && !item.is_read) {
        item.is_read = true;
        unreadCount.value = Math.max(0, unreadCount.value - 1);
      }
    } catch (err) {
      console.error("Failed to mark notification read", err);
    }
  }

  async function markAllRead() {
    try {
      await api.post("/notifications/read-all/");
      items.value.forEach((n) => (n.is_read = true));
      unreadCount.value = 0;
    } catch (err) {
      console.error("Failed to mark all read", err);
    }
  }

  function addNotification(notification) {
    const exists = items.value.some((n) => n.id === notification.id);
    if (!exists) {
      items.value.unshift(notification);
      if (!notification.is_read) unreadCount.value += 1;
    }
  }

  return {
    items,
    unreadCount,
    loading,
    fetchNotifications,
    fetchUnreadCount,
    markRead,
    markAllRead,
    addNotification,
  };
});
