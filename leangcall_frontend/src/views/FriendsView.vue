<template>
  <AppShell eyebrow="People" title="Friends">
    <template #action>
      <router-link to="/search-users" class="primary-button">Add Friend</router-link>
    </template>

    <section class="card compact-card">
      <div v-if="loading" class="empty-state compact-state">Loading...</div>
      <p v-else-if="error" class="error-text">{{ error }}</p>
      <div v-else-if="friends.length === 0" class="empty-state compact-state">No friends yet.</div>

      <div v-else class="person-list">
        <article v-for="friend in friends" :key="friend.id" class="person-row">
          <div class="person-main">
            <span class="avatar">
              <img v-if="avatarUrl(friend)" :src="avatarUrl(friend)" alt="" />
              <span v-else>{{ friend.username.charAt(0).toUpperCase() }}</span>
            </span>
            <div class="truncate">
              <strong>{{ friend.username }}</strong>
              <span>{{ friend.email }}</span>
              <span class="presence-dot" :class="{ online: isOnline(friend.id), offline: !isOnline(friend.id) }"></span>
            </div>
          </div>
          <div class="card-actions">
            <button class="ghost-button" @click="startDM(friend)" title="Message">&#128172;</button>
            <button class="ghost-button" @click="callFriend(friend, 'audio')" title="Audio call">&#128222;</button>
            <button class="ghost-button" @click="callFriend(friend, 'video')" title="Video call">&#128249;</button>
            <button class="danger-button" @click="removeFriend(friend)">Remove</button>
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
import { useCallsStore } from "@/stores/calls";
import { useOnlineFriends } from "@/composables/usePresence";
import { avatarUrl } from "@/utils/avatar";

const authStore = useAuthStore();
const callsStore = useCallsStore();
const router = useRouter();
const { isOnline } = useOnlineFriends();
const friends = ref([]);
const loading = ref(false);
const error = ref("");

async function loadFriends() {
  loading.value = true; error.value = "";
  try { friends.value = await authStore.getFriends(); }
  catch (err) { error.value = "Failed to load friends."; }
  finally { loading.value = false; }
}

async function startDM(friend) {
  try { const room = await authStore.createDirectMessage(friend.id); router.push(`/room/${room.id}`); }
  catch (err) { alert(err.response?.data?.detail || "Failed to start conversation."); }
}

async function callFriend(friend, callType) {
  try { await callsStore.initiateCall(friend.id, callType); router.push(`/call/${callsStore.activeCall.id}`); }
  catch (err) { alert(err.response?.data?.detail || "Failed to start call."); }
}

async function removeFriend(friend) {
  if (!confirm("Remove this friend?")) return;
  try {
    const friendship = await authStore.findRequestWithUser(friend.id);
    if (friendship) await authStore.removeFriend(friendship.id);
    friends.value = friends.value.filter((f) => f.id !== friend.id);
  } catch (err) { alert("Failed to remove friend."); }
}

onMounted(async () => {
  if (!authStore.user) { try { await authStore.fetchProfile(); } catch (e) {} }
  loadFriends();
});
</script>

<style scoped>
.presence-dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-left: 8px; border: 2px solid rgba(255,255,255,0.15); }
.presence-dot.online { background: #22c55e; box-shadow: 0 0 8px rgba(34,197,94,0.7); }
.presence-dot.offline { background: #64748b; }

@media (max-width: 640px) {
  .card-actions { flex-wrap: wrap; gap: 6px; }
  .card-actions button { padding: 6px 8px; font-size: 0.8rem; }
  .person-main .avatar { width: 38px; height: 38px; }
}
</style>
