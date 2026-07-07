<template>
  <AppShell eyebrow="Chat" title="Direct Messages">
    <template #action>
      <button
        v-if="chatStore.totalUnread > 0"
        class="ghost-button"
        :disabled="clearing"
        @click="markAllRead"
      >
        {{ clearing ? "Clearing..." : "Mark all read" }}
      </button>
      <router-link to="/friends" class="primary-button">Start a DM</router-link>
    </template>

    <section class="card compact-card">
      <div v-if="loading" class="empty-state compact-state">Loading...</div>
      <p v-else-if="error" class="error-text">{{ error }}</p>
      <div v-else-if="dmRooms.length === 0" class="empty-state compact-state">No conversations yet. Start a DM from your friends list.</div>

      <div v-else class="person-list">
        <article v-for="room in dmRooms" :key="room.id" class="person-row">
          <div class="person-main" @click="openDM(room)" style="cursor: pointer; flex: 1;">
            <span class="avatar"><img v-if="avatarUrl(otherUser(room))" :src="avatarUrl(otherUser(room))" alt="" /><span v-else>{{ otherUser(room)?.username?.charAt(0).toUpperCase() }}</span></span>
            <div class="truncate">
              <strong>{{ otherUser(room)?.username }}</strong><span class="presence-dot" :class="{ online: isOnline(otherUser(room)?.id), offline: !isOnline(otherUser(room)?.id) }"></span>
              <span class="muted">{{ otherUser(room)?.email }}<span v-if="chatStore.unreadCounts[room.id] > 0" class="unread-dot">{{ chatStore.unreadCounts[room.id] }}</span></span>
              <span class="last-preview">{{ room.last_message || 'Say hi! &#128075;' }}</span>
            </div>
          </div>
          <div class="card-actions">
            <button class="ghost-button" @click="startCall(room, 'audio')" title="Audio call">&#128222;</button>
            <button class="ghost-button" @click="startCall(room, 'video')" title="Video call">&#128249;</button>
            <router-link :to="`/room/${room.id}`" class="primary-button">Open</router-link>
          </div>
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
import { useChatStore } from "@/stores/chat";
import { useCallsStore } from "@/stores/calls";
import { useOnlineFriends } from "@/composables/usePresence";
import { avatarUrl } from "@/utils/avatar";

const authStore = useAuthStore();
const callsStore = useCallsStore();
const chatStore = useChatStore();
const { isOnline } = useOnlineFriends();
const router = useRouter();

const dmRooms = ref([]);
const loading = ref(false);
const error = ref("");
const clearing = ref(false);

function otherUser(room) {
  const meId = authStore.user?.id;
  return room.participants?.find((p) => p.id !== meId) || room.participants?.[0];
}
function openDM(room) { router.push(`/room/${room.id}`); }

async function startCall(room, callType) {
  const other = otherUser(room);
  if (!other) return;
  try { await callsStore.initiateCall(other.id, callType); router.push(`/call/${callsStore.activeCall.id}`); }
  catch (err) { alert(err.response?.data?.detail || "Failed to start call."); }
}

async function loadDMs() {
  loading.value = true; error.value = "";
  try { const rooms = await authStore.getRooms(); dmRooms.value = rooms.filter((r) => r.is_direct); }
  catch (err) { error.value = "Failed to load conversations."; }
  finally { loading.value = false; }
}

/* Clear every conversation's unread badge in one place. Marks each room as read
   on the server and clears the local count so the red numbers disappear. */
async function markAllRead() {
  const unreadRooms = dmRooms.value.filter((r) => (chatStore.unreadCounts[r.id] || 0) > 0);
  if (unreadRooms.length === 0) return;
  clearing.value = true;
  try {
    await Promise.all(
      unreadRooms.map(async (room) => {
        try {
          await authStore.markRoomRead(room.id);
          chatStore.clearUnread(room.id);
        } catch (err) { /* ignore individual failures */ }
      })
    );
    await chatStore.fetchUnreadCounts();
  } finally {
    clearing.value = false;
  }
}

onMounted(async () => {
  if (!authStore.user) { try { await authStore.fetchProfile(); } catch (e) {} }
  chatStore.fetchUnreadCounts();
  loadDMs();
});
</script>

<style scoped>
.presence-dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-left: 8px; border: 2px solid rgba(255,255,255,0.15); vertical-align: middle; }
.presence-dot.online { background: #22c55e; box-shadow: 0 0 8px rgba(34,197,94,0.7); }
.presence-dot.offline { background: #64748b; }
.unread-dot { margin-left: 8px; display: inline-grid; place-items: center; min-width: 18px; height: 18px; padding: 0 5px; border-radius: 999px; background: var(--red); color: #fff; font-size: 0.72rem; font-weight: 800; }
.last-preview { display: block; color: var(--muted); font-size: 0.8rem; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 280px; }

@media (max-width: 640px) {
  .last-preview { max-width: 200px; }
}
</style>
