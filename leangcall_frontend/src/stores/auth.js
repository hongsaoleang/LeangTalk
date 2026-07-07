import { defineStore } from "pinia";
import { ref, computed } from "vue";
import api from "@/services/api";

export const useAuthStore = defineStore("auth", () => {
  const user = ref(null);
  const token = ref(localStorage.getItem("access_token"));
  const refreshToken = ref(localStorage.getItem("refresh_token"));

  const isAuthenticated = computed(() => !!token.value);

  function persistSession(data) {
    token.value = data.access;
    refreshToken.value = data.refresh;
    user.value = data.user;
    localStorage.setItem("access_token", data.access);
    localStorage.setItem("refresh_token", data.refresh);
  }

  async function register(username, email, password, confirmPassword) {
    const response = await api.post("/auth/register/", {
      username,
      email,
      password,
      confirm_password: confirmPassword,
    });
    persistSession(response.data);
    return response.data;
  }

  async function login(identifier, password) {
    const isEmail = identifier.includes("@");
    const payload = { password };
    if (isEmail) payload.email = identifier;
    else payload.username = identifier;
    const response = await api.post("/auth/login/", payload);
    persistSession(response.data);
    return response.data;
  }

  async function fetchProfile() {
    const response = await api.get("/profile/");
    user.value = response.data;
    return response.data;
  }

  async function changePassword(oldPassword, newPassword) {
    await api.post("/auth/change-password/", { old_password: oldPassword, new_password: newPassword });
  }

  function logout() {
    user.value = null;
    token.value = null;
    refreshToken.value = null;
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
  }

  async function searchUsers(query) {
    const response = await api.get("/friends/users/search/", { params: { q: query } });
    return response.data;
  }

  async function sendFriendRequest(userId) {
    const response = await api.post(`/friends/requests/send/${userId}/`);
    return response.data;
  }

  async function acceptFriendRequest(friendshipId) {
    const response = await api.post(`/friends/requests/accept/${friendshipId}/`);
    return response.data;
  }

  async function rejectFriendRequest(friendshipId) {
    const response = await api.post(`/friends/requests/reject/${friendshipId}/`);
    return response.data;
  }

  async function cancelFriendRequest(friendshipId) {
    await api.delete(`/friends/requests/cancel/${friendshipId}/`);
  }

  async function removeFriend(friendshipId) {
    await api.delete(`/friends/remove/${friendshipId}/`);
  }

  async function getFriends() {
    const response = await api.get("/friends/list/");
    return response.data;
  }

  async function getFriendRequests(type = "received") {
    const response = await api.get("/friends/requests/", { params: { type } });
    return response.data;
  }

  async function findRequestWithUser(userId) {
    const requests = await getFriendRequests("all");
    return requests.find((request) => request.requester.id === userId || request.receiver.id === userId);
  }

  async function getFriendshipStatus(userId) {
    const response = await api.get(`/friends/status/${userId}/`);
    return response.data;
  }

  async function createRoom(name, participantIds) {
    const response = await api.post("/chat/rooms/", {
      name,
      participants: participantIds,
    });
    return response.data;
  }

  async function getRooms() {
    const response = await api.get("/chat/rooms/list/");
    return response.data;
  }

  async function getRoom(roomId) {
    const response = await api.get(`/chat/rooms/${roomId}/`);
    return response.data;
  }

  async function joinRoom(roomId) {
    const response = await api.post(`/chat/rooms/${roomId}/`, {});
    return response.data;
  }

  async function joinRoomByPassword(password) {
    const response = await api.post(`/chat/rooms/join-by-password/`, { password });
    return response.data;
  }
  async function leaveRoom(roomId) {
    await api.post(`/chat/rooms/${roomId}/leave/`);
  }

  async function deleteRoom(roomId) {
    await api.delete(`/chat/rooms/${roomId}/`);
  }

  async function getRoomMessages(roomId) {
    const response = await api.get(`/chat/rooms/${roomId}/messages/`);
    return response.data;
  }

  async function sendRoomMessage(roomId, content) {
    const response = await api.post(`/chat/rooms/${roomId}/messages/`, { content });
    return response.data;
  }

  async function sendRoomMessageWithAttachment(roomId, content, file) {
    const formData = new FormData();
    if (content) formData.append("content", content);
    formData.append("attachment", file);
    const response = await api.post(`/chat/rooms/${roomId}/messages/`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return response.data;
  }

  async function markRoomRead(roomId) {
    await api.post(`/chat/rooms/${roomId}/read/`);
  }

  async function editMessage(messageId, content) {
    const response = await api.patch(`/chat/messages/${messageId}/`, { content });
    return response.data;
  }

  async function deleteMessage(messageId) {
    await api.delete(`/chat/messages/${messageId}/`);
  }

  async function toggleReaction(messageId, emoji) {
    const response = await api.post(`/chat/messages/${messageId}/react/`, { emoji });
    return response.data;
  }

  async function getUnreadCounts() {
    const response = await api.get("/chat/unread-counts/");
    return response.data;
  }

  async function heartbeat() {
    try { await api.post("/presence/", {}); } catch (err) {}
  }

  async function getOnlineFriends() {
    const response = await api.get("/friends/online/");
    return response.data;
  }

  async function getICEServers() {
    const response = await api.get("/calls/ice-servers/");
    return response.data.iceServers;
  }

  async function searchMessages(query) {
    const response = await api.get("/chat/messages/search/", { params: { q: query } });
    return response.data;
  }

  async function getAdminStats() {
    const response = await api.get("/admin/stats/");
    return response.data;
  }

  async function getAdminUsers(q = "") {
    const response = await api.get("/admin/users/", { params: { q } });
    return response.data;
  }

  async function adminUserAction(userId, action, payload = {}) {
    const response = await api.post(`/admin/users/${userId}/`, { action, ...payload });
    return response.data;
  }

  async function getAdminUserDetail(userId) {
    const response = await api.get(`/admin/users/${userId}/`);
    return response.data;
  }

  async function createDirectMessage(userId) {
    const response = await api.post("/chat/dm/", { user_id: userId });
    return response.data;
  }

  async function getMyQR() {
    const response = await api.get("/profile/qr/");
    return response.data;
  }

  async function addByQR(userId) {
    const response = await api.post("/friends/add-by-qr/", { user_id: userId });
    return response.data;
  }





  async function uploadAvatar(file) {
    const formData = new FormData();
    formData.append("avatar", file);
    const response = await api.post("/profile/avatar/", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    user.value = response.data;
    return response.data;
  }



  async function deleteAccount() {
    await api.delete("/profile/");
    logout();
  }

  async function clearProfile() {
    const response = await api.delete("/profile/clear/");
    user.value = response.data;
    return response.data;
  }

  async function updateProfile(payload) {
    const response = await api.patch("/profile/", payload);
    user.value = response.data;
    return response.data;
  }

  return {
    user,
    token,
    refreshToken,
    isAuthenticated,
    register,
    login,
    fetchProfile,
    changePassword,
    logout,
    searchUsers,
    sendFriendRequest,
    acceptFriendRequest,
    rejectFriendRequest,
    cancelFriendRequest,
    removeFriend,
    getFriends,
    getFriendRequests,
    findRequestWithUser,
    getFriendshipStatus,
    createRoom,
    getRooms,
    getRoom,
    joinRoom,
    joinRoomByPassword,
    leaveRoom,
    deleteRoom,
    getRoomMessages,
    sendRoomMessage,
    sendRoomMessageWithAttachment,
    markRoomRead,
    editMessage,
    deleteMessage,
    toggleReaction,
    getUnreadCounts,
    heartbeat,
    getOnlineFriends,
    getICEServers,
    searchMessages,
    getAdminStats,
    getAdminUsers,
    getAdminUserDetail,
    adminUserAction,
    createDirectMessage,
    getMyQR,
    addByQR,
    uploadAvatar,
    updateProfile,
    deleteAccount,
    clearProfile,
  };
});
