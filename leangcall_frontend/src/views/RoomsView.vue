<template>
  <AppShell eyebrow="Chat" title="Rooms">
    <template #action>
      <button @click="showCreateModal = true" class="primary-button">New Room</button>
    </template>

    <!-- Join an existing room by its auto-generated password -->
    <section class="card compact-card join-card">
      <h3>Join a room by password</h3>
      <p class="muted">Got a room password? (capital letters & numbers) Enter it to join.</p>
      <form @submit.prevent="joinByPassword" class="join-row">
        <input v-model="joinPassword" type="text" placeholder="e.g. A4B9C2" maxlength="16"
               class="join-input" :disabled="joining" />
        <button type="submit" :disabled="joining || !joinPassword.trim()" class="primary-button">
          {{ joining ? "Joining..." : "Join" }}
        </button>
      </form>
      <p v-if="joinError" class="error-text">{{ joinError }}</p>
    </section>

    <section class="card compact-card">
      <div v-if="loading" class="empty-state compact-state">Loading...</div>
      <p v-else-if="error" class="error-text">{{ error }}</p>
      <div v-else-if="rooms.length === 0" class="empty-state compact-state">
        No rooms yet. Create one to start chatting with camera, audio and text.
      </div>

      <div v-else class="person-list">
        <article v-for="room in rooms" :key="room.id" class="person-row">
          <div class="person-main">
            <span class="avatar">{{ roomInitial(room) }}</span>
            <div class="truncate">
              <strong>{{ roomDisplayName(room) }}</strong>
              <span class="muted">{{ roomSubtitle(room) }}</span>
              <span v-if="room.password && !room.is_direct" class="room-password">
                Password: <code>{{ room.password }}</code>
                <button class="copy-mini" @click="copyText(room.password)" title="Copy password">Copy</button>
              </span>
            </div>
          </div>
          <div class="room-actions">
            <router-link :to="`/room/${room.id}`" class="primary-button">Join</router-link>
            <button v-if="isRoomCreator(room)" class="danger-button small-btn" @click="deleteRoom(room)" title="Delete room">&#128465;</button>
            <button v-else class="ghost-button small-btn" @click="leaveRoom(room)" title="Leave room">Leave</button>
          </div>
        </article>
      </div>
    </section>

    <!-- Create room modal -->
    <div v-if="showCreateModal" class="modal-overlay" @click.self="showCreateModal = false">
      <div class="auth-card">
        <h3>Create Room</h3>
        <form @submit.prevent="createRoomHandler" class="form-stack">
          <div class="field">
            <label for="roomName">Room Name</label>
            <input id="roomName" v-model="roomName" type="text" placeholder="My Room" required />
          </div>

          <div class="field">
            <label>Friends to invite <span class="muted">(you can invite as many as you want)</span></label>
            <div class="person-list" style="max-height: 220px; overflow-y: auto;">
              <label v-for="friend in friends" :key="friend.id" class="friend-check">
                <input type="checkbox" :value="friend.id" v-model="selectedParticipants" />
                <span class="avatar small">{{ friend.username.charAt(0).toUpperCase() }}</span>
                <span>{{ friend.username }}</span>
              </label>
              <div v-if="friends.length === 0" class="muted" style="padding:8px;">No friends to invite yet.</div>
            </div>
            <p class="muted invite-hint">{{ selectedParticipants.length }} friend(s) selected</p>
          </div>

          <div class="action-row">
            <button type="submit" :disabled="creating" class="primary-button">
              {{ creating ? "Creating..." : "Create" }}
            </button>
            <button type="button" @click="showCreateModal = false" class="secondary-button">Cancel</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Room created modal: shows the auto-generated password to share -->
    <div v-if="createdRoom" class="modal-overlay" @click.self="createdRoom = null">
      <div class="auth-card">
        <h3>Room created!</h3>
        <p class="muted">Share this password so others can join <strong>{{ createdRoom.name }}</strong>.</p>
        <div class="password-box">
          <code class="big-password">{{ createdRoom.password }}</code>
          <button class="primary-button" @click="copyText(createdRoom.password)">Copy password</button>
        </div>
        <p class="muted hint">Password uses capital letters and numbers only.</p>
        <div class="action-row">
          <button class="primary-button" @click="goToCreatedRoom">Go to room</button>
          <button class="secondary-button" @click="createdRoom = null">Close</button>
        </div>
      </div>
    </div>
  </AppShell>
</template>

<script setup>
import { onMounted, ref } from "vue";
import AppShell from "@/components/AppShell.vue";
import { useAuthStore } from "@/stores/auth";
import { useChatStore } from "@/stores/chat";
import { useRouter } from "vue-router";

const authStore = useAuthStore();
const chatStore = useChatStore();
const router = useRouter();

const rooms = ref([]);
const friends = ref([]);
const loading = ref(false);
const creating = ref(false);
const error = ref("");

const showCreateModal = ref(false);
const roomName = ref("");
const selectedParticipants = ref([]);
const createdRoom = ref(null);

// Join by password
const joinPassword = ref("");
const joining = ref(false);
const joinError = ref("");

async function loadRooms() {
  loading.value = true;
  error.value = "";
  try {
    const all = await authStore.getRooms();
    rooms.value = all.filter((r) => !r.is_direct);
  } catch (err) {
    error.value = "Failed to load rooms.";
  } finally {
    loading.value = false;
  }
}

function otherParticipant(room) {
  const meId = authStore.user?.id;
  return room.participants?.find((p) => p.id !== meId) || room.participants?.[0];
}
function roomDisplayName(room) {
  const parts = room.participants || [];
  if (parts.length === 2) return otherParticipant(room)?.username || room.name;
  return room.name;
}
function roomInitial(room) {
  return (roomDisplayName(room) || "?").charAt(0).toUpperCase();
}
function roomSubtitle(room) {
  const parts = room.participants || [];
  if (parts.length === 2) return "Direct call";
  return parts.length === 1 ? "1 participant" : `${parts.length} participants`;
}

async function loadFriends() {
  try {
    friends.value = await authStore.getFriends();
  } catch (err) {
    console.error("Failed to load friends", err);
  }
}

function isRoomCreator(room) {
  return room.created_by?.id === authStore.user?.id;
}

async function deleteRoom(room) {
  if (!confirm(`Delete room "${roomDisplayName(room)}"? This cannot be undone.`)) return;
  try {
    await authStore.deleteRoom(room.id);
    await loadRooms();
  } catch (err) {
    alert(err?.response?.data?.detail || "Failed to delete room.");
  }
}

async function leaveRoom(room) {
  if (!confirm(`Leave room "${roomDisplayName(room)}"?`)) return;
  try {
    await authStore.leaveRoom(room.id);
    await loadRooms();
  } catch (err) {
    alert(err?.response?.data?.detail || "Failed to leave room.");
  }
}
async function createRoomHandler() {
  creating.value = true;
  try {
    const room = await authStore.createRoom(roomName.value, selectedParticipants.value);
    showCreateModal.value = false;
    roomName.value = "";
    selectedParticipants.value = [];
    createdRoom.value = room; // includes the auto-generated password
    await loadRooms();
  } catch (err) {
    alert("Failed to create room.");
  } finally {
    creating.value = false;
  }
}

function goToCreatedRoom() {
  const room = createdRoom.value;
  createdRoom.value = null;
  if (room) router.push(`/room/${room.id}`);
}

async function joinByPassword() {
  joining.value = true;
  joinError.value = "";
  try {
    const room = await authStore.joinRoomByPassword(joinPassword.value.trim());
    joinPassword.value = "";
    router.push(`/room/${room.id}`);
  } catch (err) {
    joinError.value =
      err?.response?.data?.detail || "Could not join. Check the password and try again.";
  } finally {
    joining.value = false;
  }
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text || "");
  } catch (e) {
    /* clipboard may be blocked; ignore */
  }
}

onMounted(async () => {
  chatStore.fetchUnreadCounts();
  if (!authStore.user) { try { await authStore.fetchProfile(); } catch (e) {} }
  loadRooms();
  loadFriends();
});
</script>

<style scoped>
.friend-check {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 4px;
  border-radius: 8px;
  cursor: pointer;
}
.friend-check:hover { background: rgba(0, 133, 255, 0.06); }
.avatar.small { width: 32px; height: 32px; font-size: 0.85rem; }
.invite-hint { margin: 8px 0 0; font-size: 0.8rem; }

.join-card { margin-bottom: 16px; }
.join-card h3 { margin: 0 0 4px; }
.join-card .muted { margin: 0 0 12px; font-size: 0.85rem; }
.join-row { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.join-input {
  flex: 1; min-width: 160px; padding: 10px 12px; border-radius: 10px;
  border: 1px solid var(--line-strong); background: rgba(255,255,255,0.05);
  color: var(--ink); font-size: 1rem; letter-spacing: 2px; text-transform: uppercase;
}
.join-input:focus { outline: none; border-color: var(--blue-light); }

.room-password {
  display: inline-flex; align-items: center; gap: 6px; margin-top: 4px;
  font-size: 0.78rem; color: var(--muted);
}
.room-password code {
  background: rgba(56,189,248,0.16); color: #cfe9ff; padding: 1px 7px;
  border-radius: 6px; letter-spacing: 1.5px; font-weight: 700;
}
.copy-mini {
  border: 1px solid var(--line); background: rgba(255,255,255,0.06);
  color: var(--ink-soft); border-radius: 6px; padding: 1px 7px; font-size: 0.72rem;
  cursor: pointer;
}
.copy-mini:hover { background: rgba(47,123,255,0.18); color: #fff; }

.password-box {
  display: flex; align-items: center; gap: 14px; flex-wrap: wrap;
  background: rgba(56,189,248,0.10); border: 1px solid var(--line);
  border-radius: 14px; padding: 16px; margin: 14px 0 6px;
}
.big-password {
  font-size: 2rem; font-weight: 800; letter-spacing: 8px; color: #fde9c2;
}
.hint { font-size: 0.78rem; margin-top: 8px; }

.modal-overlay {
  position: fixed; inset: 0; background: rgba(2, 6, 23, 0.55);
  display: grid; place-items: center; z-index: 100; padding: 20px;
}
.error-text { color: var(--red); margin: 8px 0 0; font-size: 0.85rem; }
.room-actions { display: flex; gap: 8px; align-items: center; flex-shrink: 0; }
.small-btn { min-height: 38px; padding: 8px 12px; font-size: 0.82rem; }

@media (max-width: 640px) {
  .join-row { flex-direction: column; align-items: stretch; }
  .join-input { width: 100%; font-size: 1.1rem; }
  .password-box { flex-direction: column; align-items: stretch; gap: 10px; }
  .big-password { font-size: 1.5rem; letter-spacing: 4px; }
  .room-password { flex-wrap: wrap; }
}
</style>
