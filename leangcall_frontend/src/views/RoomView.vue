<template>
  <AppShell eyebrow="Chat" :title="displayTitle">
    <template #action>
      <div class="room-top-actions">
        <button class="ghost-button" @click="showPeopleModal = true" title="People in this room">&#128101; {{ participantCount }}</button>
        <button @click="leaveRoom" class="secondary-button">Leave</button>
      </div>
    </template>

    <div class="room-layout" ref="layoutRef">
      <!-- CENTER: the people who joined the room (stage) -->
      <section class="stage">
        <div class="stage-head">
          <div class="stage-title">
            <span class="stage-icon">&#129518;</span>
            <h3>In this room</h3>
          </div>
          <div class="stage-meta">
            <span class="pill voice"><span class="voice-dot"></span> {{ statusCounts.v }} in voice</span>
            <span class="pill"><span class="p-dot on"></span> {{ statusCounts.o }} connected</span>
            <span class="muted">{{ statusCounts.f }} offline · {{ participantCount }} members</span>
          </div>
        </div>
        <div class="member-search">
          <span class="search-icon">&#128269;</span>
          <input v-model="memberQuery" type="text" class="search-input member-search-input" placeholder="Search people in this room…" />
        </div>
        <div class="stage-grid">
        <div class="stage-tiles">
          <div v-for="p in sortedParticipants" :key="p.id" class="ptile" :class="{ speaking: isVoice(String(p.id)) && isSpeaking(String(p.id)), online: isOnline(String(p.id)), self: String(p.id) === meId }">
            <div class="ptile-media">
              <video v-if="String(p.id) === meId && camEnabled" class="local-video mirror" autoplay playsinline muted />
              <video v-else-if="hasRemoteVideo(String(p.id))" :data-peer-video="String(p.id)" autoplay playsinline />
              <img v-else-if="avatarUrl(p)" class="ptile-avatar-img" :src="avatarUrl(p)" alt="" />
              <span v-else class="ptile-avatar" :style="{ background: tileGradient(p.username) }">{{ (p.username || '?').charAt(0).toUpperCase() }}</span>
              <span class="ptile-overlay">
                <span class="ptile-oname">{{ p.username }}<span v-if="String(p.id) === meId" class="you-tag">You</span></span>
                <span v-if="isVoice(String(p.id))" class="mic-badge" :class="{ muted: String(p.id) === meId && !micEnabled }">{{ (String(p.id) === meId && !micEnabled) ? "&#128263;" : "&#127908;" }}</span>
              </span>
              <span class="ptile-corner"><span class="p-dot" :class="isOnline(String(p.id)) ? 'on' : 'off'"></span></span>
            </div>
            <div class="ptile-foot">
              <span class="ptile-name">{{ p.username }}<span v-if="String(p.id) === meId" class="you-tag">You</span></span>
              <span class="ptile-status">
                <span v-if="isVoice(String(p.id))" class="voice-tag">voice</span>
                <span v-else-if="isOnline(String(p.id))" class="on-tag">online</span>
                <span v-else class="off-tag">offline</span>
              </span>
            </div>
          </div>
        </div>
          <div v-if="sortedParticipants.length === 0" class="empty-stage">{{ participantList.length ? 'No one matches your search.' : 'Loading room…' }}</div>
        </div>

        <!-- media controls docked at the bottom of the stage -->
        <div class="voice-dock">
          <div class="voice-controls">
            <template v-if="!voiceActive">
              <button class="vc-btn primary" @click="joinVoice" :disabled="voiceJoining">{{ voiceJoining ? "…" : "Join voice" }}</button>
              <button v-if="canCall" class="vc-btn" @click="openCallModal('audio')" title="Audio call">&#127897; Audio call</button>
              <button v-if="canCall" class="vc-btn" @click="openCallModal('video')" title="Video call">&#128249; Video call</button>
            </template>
            <template v-else>
              <span class="voice-live"><span class="voice-dot"></span> Live</span>
              <div class="vc-group">
                <button class="vc-icon" :class="{ off: !micEnabled }" @click="toggleMic" :title="micEnabled ? 'Mute mic' : 'Unmute mic'">{{ micEnabled ? "&#127908;" : "&#128263;" }}<span class="vc-label">Mic</span></button>
                <button class="vc-icon" :class="{ off: !speakerEnabled }" @click="toggleSpeaker" :title="speakerEnabled ? 'Mute speaker' : 'Unmute speaker'">{{ speakerEnabled ? "&#128266;" : "&#128265;" }}<span class="vc-label">Speaker</span></button>
                <button class="vc-icon" :class="{ off: !camEnabled }" @click="toggleCamera" :title="camEnabled ? 'Cam off' : 'Cam on'">{{ camEnabled ? "&#128249;" : "&#128247;" }}<span class="vc-label">Cam</span></button>
              </div>
              <span class="voice-peers">
                <span class="voice-chip you" :class="{ speaking: isSpeaking(meId) }">You</span>
                <span v-for="p in voicePeerList" :key="p.id" class="voice-chip" :class="{ speaking: isSpeaking(String(p.id)) }">{{ p.username }}</span>
              </span>
              <button class="vc-btn leave" @click="leaveVoice">Leave</button>
            </template>
            <span v-if="voiceError" class="voice-error">{{ voiceError }}</span>
          </div>
        </div>
      </section>

      <div class="resizer" @pointerdown.prevent="startResize" title="Drag to resize chat width"><span class="resizer-grip"></span></div>

      <!-- RIGHT: the chat -->
      <section class="chat-panel" :style="chatPanelStyle">
        <div class="messages-container" ref="messagesContainer">
          <template v-for="(message, idx) in messages" :key="message.id || message.key">
            <div v-if="showDateDivider(idx)" class="date-divider"><span>{{ formatDate(messages[idx].timestamp) }}</span></div>
            <div class="message-row" :class="{ own: isOwn(message), system: message.is_system_message }">
              <div v-if="message.is_system_message" class="system-msg">{{ message.content }}</div>
              <template v-else>
              <span class="avatar small">{{ (message.sender?.username || message.senderName || '?').charAt(0).toUpperCase() }}</span>
              <div class="message-content">
                <strong>{{ message.sender?.username || message.senderName }}</strong>
                <div v-if="message.is_deleted" class="deleted-msg">message deleted</div>
                <template v-else>
                  <form v-if="editingId === (message.id || message.key)" class="edit-form" @submit.prevent="saveEdit">
                    <input v-model="editingText" class="search-input edit-input" />
                    <button type="submit" class="primary-button small">Save</button>
                    <button type="button" class="ghost-button small" @click="cancelEdit">Cancel</button>
                  </form>
                  <p v-else-if="message.content || message.text">{{ message.content || message.text }}<span v-if="message.updated_at" class="edited"> (edited)</span></p>
                  <a v-if="message.attachment && message.attachment_type === 'image'" :href="message.attachment" target="_blank" class="msg-image-link">
                    <img :src="message.attachment" class="msg-image" alt="attachment" />
                  </a>
                  <a v-else-if="message.attachment" :href="message.attachment" target="_blank" class="msg-file">&#128206; Download file</a>
                  <div v-if="message.reactions && Object.keys(message.reactions).length" class="reactions-row">
                    <span v-for="(users, emoji) in message.reactions" :key="emoji" class="reaction-chip" @click="react(message, emoji)">{{ emoji }} {{ users.length }}</span>
                  </div>
                  <div v-if="reactingTo === (message.id || message.key)" class="reaction-picker">
                    <button v-for="e in QUICK_REACTIONS" :key="e" class="reaction-btn" @click="react(message, e)">{{ e }}</button>
                  </div>
                  <div class="msg-actions" v-if="!message.is_deleted">
                    <button class="msg-action" @click="toggleReactionPicker(message)" title="React">&#128522;</button>
                    <button v-if="isOwn(message)" class="msg-action" @click="startEdit(message)" title="Edit">&#9999;&#65039;</button>
                    <button v-if="isOwn(message)" class="msg-action" @click="deleteMessageNow(message)" title="Delete">&#128465;&#65039;</button>
                  </div>
                </template>
                <span class="msg-meta">{{ formatTime(message.timestamp) }}<span v-if="isOwn(message) && message.read_by?.length" class="seen"> &#183; seen</span></span>
              </div>
              </template>
            </div>
          </template>
          <div v-if="typingUsers.length" class="typing-indicator">{{ typingLabel }}</div>
          <div v-if="messages.length === 0" class="empty-chat">No messages yet. Say hi! &#128075;</div>
        </div>

        <form @submit.prevent="sendMessage" class="chat-input-form">
          <label class="attach-button" title="Attach file/image">&#128206;
            <input type="file" hidden @change="onFileChange" />
          </label>
          <span v-if="pendingFile" class="pending-file">{{ pendingFile.name }}</span>
          <input v-model="newMessage" placeholder="Type a message..." class="search-input" autocomplete="off" @input="onTyping" @blur="stopTyping" />
          <button type="submit" class="primary-button">Send</button>
        </form>
      </section>
    </div>

    <div v-if="showCallModal" class="modal-overlay" @click.self="cancelCallModal">
      <div class="auth-card">
        <h3>Start {{ pendingCallType === "audio" ? "audio" : "video" }} call</h3>
        <p class="muted">Do you want to open your devices for this call?</p>
        <div v-if="isGroupRoom" class="field">
          <label for="callTarget">Who to call</label>
          <select id="callTarget" v-model="callTarget" class="search-input">
            <option v-for="p in otherParticipants" :key="p.id" :value="p.id">{{ p.username }}</option>
          </select>
        </div>
        <label class="call-pref"><input type="checkbox" v-model="callMic" /><span>Open microphone</span></label>
        <label class="call-pref"><input type="checkbox" v-model="callCam" :disabled="pendingCallType === 'audio'" /><span>Open camera</span></label>
        <div class="action-row">
          <button class="primary-button" @click="confirmStartCall" :disabled="callStarting">{{ callStarting ? "Starting..." : "Start call" }}</button>
          <button class="secondary-button" @click="cancelCallModal">Cancel</button>
        </div>
      </div>
    </div>

    <div v-if="autoJoinModal" class="modal-overlay" @click.self="declineAutoJoin">
      <div class="auth-card">
        <h3>Join voice room?</h3>
        <p class="muted">Open your microphone so you can <strong>talk</strong> with people in this room (not just chat)?</p>
        <div class="action-row">
          <button class="primary-button" @click="acceptAutoJoin">Open microphone</button>
          <button class="secondary-button" @click="declineAutoJoin">Not now</button>
        </div>
      </div>
    </div>

    <div v-if="showPeopleModal" class="modal-overlay" @click.self="showPeopleModal = false">
      <div class="auth-card people-card">
        <div class="people-header">
          <h3>People in this room</h3>
          <span class="muted">{{ participantCount }} total · {{ onlineCount }} online</span>
        </div>
        <div class="people-list">
          <div v-for="p in participantList" :key="p.id" class="people-row" :class="{ speaking: isVoice(String(p.id)) && isSpeaking(String(p.id)) }">
            <span class="avatar small">{{ (p.username || '?').charAt(0).toUpperCase() }}</span>
            <div class="people-meta">
              <strong>{{ p.username }}<span v-if="String(p.id) === meId" class="you-tag">You</span></strong>
              <span class="status-line">
                <span class="p-dot" :class="isOnline(String(p.id)) ? 'on' : 'off'"></span>
                {{ isOnline(String(p.id)) ? 'online' : 'offline' }}
                <span v-if="isVoice(String(p.id))" class="voice-tag">in voice</span>
              </span>
            </div>
          </div>
        </div>
        <div class="action-row"><button class="secondary-button" @click="showPeopleModal = false">Close</button></div>
      </div>
    </div>

    <div ref="remoteAudioContainer" class="remote-audio" aria-hidden="true"></div>
  </AppShell>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";
import { useChatStore } from "@/stores/chat";
import { API_BASE } from "@/config.js";
import { toRelativeMedia } from "@/utils/url";
import { useCallsStore } from "@/stores/calls";
import AppShell from "@/components/AppShell.vue";
import { openChatSocket } from "@/services/websocket";
import { playMessageSound } from "@/services/sound";
import { avatarUrl } from "@/utils/avatar";
import { mediaSupported, mediaContextError } from "@/utils/media";

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const chatStore = useChatStore();
const callsStore = useCallsStore();

const roomId = route.params.roomId;
const room = ref(null);
const messages = ref([]);
const newMessage = ref("");
const typingUsers = ref([]);
const editingId = ref(null);
const editingText = ref("");
const reactingTo = ref(null);
const pendingFile = ref(null);
const messagesContainer = ref(null);
const layoutRef = ref(null);
const QUICK_REACTIONS = ["\uD83D\uDC4D", "\u2764\uFE0F", "\uD83D\uDE02", "\uD83D\uDE2E", "\uD83D\uDE22", "\uD83D\uDD25"];

let socket = null;
let typingTimeouts = new Map();
let typingStopTimer = null;

const meId = computed(() => String(authStore.user?.id || ""));
const userInitial = computed(() => (authStore.user?.username || "L").charAt(0).toUpperCase());
const otherUser = computed(() => {
  if (!room.value) return null;
  const parts = room.value.participants || [];
  return parts.find((p) => String(p.id) !== meId.value) || parts[0] || null;
});
const canCall = computed(() => (room.value?.participants?.length || 0) >= 2);
const isGroupRoom = computed(() => (room.value?.participants?.length || 0) > 2);
const otherParticipants = computed(() => (room.value?.participants || []).filter((p) => String(p.id) !== meId.value));

const displayTitle = computed(() => {
  const r = room.value;
  if (!r) return "Room";
  const parts = r.participants || [];
  if ((r.is_direct || parts.length === 2) && otherUser.value) {
    return otherUser.value.username || (r.is_direct ? "Direct message" : "Call");
  }
  return r.name || "Room";
});

function isOwn(message) { return String(message.sender?.id || message.senderId) === meId.value; }

function formatTime(iso) { if (!iso) return ""; return new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }); }
function formatDate(iso) {
  if (!iso) return "";
  const d = new Date(iso), today = new Date(), y = new Date(); y.setDate(today.getDate() - 1);
  if (d.toDateString() === today.toDateString()) return "Today";
  if (d.toDateString() === y.toDateString()) return "Yesterday";
  return d.toLocaleDateString([], { month: "short", day: "numeric", year: d.getFullYear() === today.getFullYear() ? undefined : "numeric" });
}
function showDateDivider(idx) {
  if (idx === 0) return true;
  const cur = messages.value[idx]?.timestamp, prev = messages.value[idx - 1]?.timestamp;
  if (!cur || !prev) return true;
  return new Date(cur).toDateString() !== new Date(prev).toDateString();
}
const typingLabel = computed(() => {
  if (typingUsers.value.length === 1) return `${typingUsers.value[0]} is typing...`;
  if (typingUsers.value.length > 1) return `${typingUsers.value.slice(0, 2).join(", ")} are typing...`;
  return "";
});

async function loadRoom() { try { room.value = await authStore.getRoom(roomId); } catch (err) { router.push("/rooms"); } }
async function loadMessages() { try { const data = await authStore.getRoomMessages(roomId); messages.value = data.map((m) => ({ ...m, key: m.id })); scrollToBottom(); } catch (err) { console.error(err); } }
async function joinRoom() { try { await authStore.joinRoom(roomId); } catch (err) {} }

function connectSocket() {
  socket = openChatSocket(roomId, {
    onOpen: () => { socket.send({ type: "presence", user: authStore.user?.username, status: "online" }); markRead(); },
    onMessage: (data) => {
      if (String(data.sender_id) === meId.value) return;
      const exists = messages.value.some((m) => m.content === data.message && String(m.sender?.id || m.senderId) === String(data.sender_id) && !data.attachment);
      if (exists && !data.attachment) return;
      messages.value.push({
        key: data.message_id || `ws-${data.sender_id}-${data.timestamp}`, id: data.message_id, senderId: data.sender_id, senderName: data.sender,
        content: data.message, is_system_message: data.is_system_message, attachment: data.attachment ? absoluteUrl(data.attachment) : null, attachment_type: data.attachment_type,
        timestamp: data.timestamp, sender: { id: data.sender_id, username: data.sender },
      });
      scrollToBottom(); playMessageSound(); markRead();
    },
    onPresence: (data) => {
      if (String(data.user_id) === meId.value) return;
      const id = String(data.user_id);
      if (data.status === "online") {
        addOnlineUser(id);
        if (voiceActive.value) socket.send({ type: "voice", is_active: true });
      } else {
        removeOnlineUser(id);
        removeVoiceUser(id);
        closePeer(id);
      }
    },
    onVoice: (data) => {
      if (String(data.user_id) === meId.value) return;
      const id = String(data.user_id);
      if (data.is_active) {
        addVoiceUser(id);
        if (voiceActive.value) ensurePeer(id, shouldOffer(id));
      } else {
        removeVoiceUser(id);
        closePeer(id);
      }
    },
    onSignal: async (data) => {
      if (String(data.sender_id) === meId.value) return;
      if (data.target_id && String(data.target_id) !== meId.value) return;
      if (!voiceActive.value) return;
      const sid = String(data.sender_id);
      ensurePeer(sid, false);
      const pc = peers.get(sid);
      if (!pc) return;
      try {
        if (data.signal === "offer") {
          await pc.setRemoteDescription({ type: "offer", sdp: data.candidate });
          const answer = await pc.createAnswer();
          await pc.setLocalDescription(answer);
          sendSignal("answer", answer.sdp, sid);
          flushICE(sid, pc);
        } else if (data.signal === "answer") {
          if (!pc.currentRemoteDescription) {
            await pc.setRemoteDescription({ type: "answer", sdp: data.candidate });
            flushICE(sid, pc);
          }
        } else if (data.signal === "ice") {
          // Buffer candidates that arrive before the remote description is set
          // (common with 3+ peers due to concurrent signaling) and apply them later.
          const c = typeof data.candidate === "string" ? { candidate: data.candidate } : data.candidate;
          if (!c) return;
          if (pc.remoteDescription) { try { await pc.addIceCandidate(c); } catch (e) {} }
          else { if (!pendingICE.has(sid)) pendingICE.set(sid, []); pendingICE.get(sid).push(c); }
        } else if (data.signal === "renegotiate") {
          if (shouldOffer(sid)) { const o = await pc.createOffer(); await pc.setLocalDescription(o); sendSignal("offer", o.sdp, sid); }
        }
      } catch (err) { console.error("Voice signal error", err); }
    },
    onTyping: (data) => {
      if (String(data.user_id) === meId.value) return;
      if (data.is_typing) {
        if (!typingUsers.value.includes(data.user)) typingUsers.value.push(data.user);
        clearTimeout(typingTimeouts.get(data.user_id));
        typingTimeouts.set(data.user_id, setTimeout(() => { typingUsers.value = typingUsers.value.filter((u) => u !== data.user); }, 3000));
      } else { typingUsers.value = typingUsers.value.filter((u) => u !== data.user); }
    },
    onRead: (data) => {
      if (String(data.user_id) === meId.value) return;
      messages.value.forEach((m) => { if (m.sender && String(m.sender.id) !== String(data.user_id)) { if (!m.read_by) m.read_by = []; if (!m.read_by.includes(data.user_id)) m.read_by.push(data.user_id); } });
    },
    onEdit: (data) => { const m = messages.value.find((x) => x.id === data.message_id || x.key === data.message_id); if (m) { m.content = data.content; m.updated_at = data.updated_at; } },
    onDelete: (data) => { const m = messages.value.find((x) => x.id === data.message_id || x.key === data.message_id); if (m) { m.is_deleted = true; m.content = ""; m.attachment = null; m.attachment_type = "none"; m.reactions = {}; } },
    onReaction: (data) => {
      const m = messages.value.find((x) => x.id === data.message_id || x.key === data.message_id);
      if (!m) return;
      if (!m.reactions) m.reactions = {};
      if (data.action === "added") { if (!m.reactions[data.emoji]) m.reactions[data.emoji] = []; if (!m.reactions[data.emoji].some((r) => r.user_id === data.user_id)) m.reactions[data.emoji].push({ user_id: data.user_id, username: data.username }); }
      else { if (m.reactions[data.emoji]) { m.reactions[data.emoji] = m.reactions[data.emoji].filter((r) => r.user_id !== data.user_id); if (m.reactions[data.emoji].length === 0) delete m.reactions[data.emoji]; } }
    },
  });
}

function absoluteUrl(url) { if (!url) return null; if (url.startsWith("http")) return toRelativeMedia(url); return `${API_BASE}${url}`; }

function startEdit(message) { editingId.value = message.id || message.key; editingText.value = message.content; reactingTo.value = null; }
function cancelEdit() { editingId.value = null; editingText.value = ""; }
async function saveEdit() {
  const id = editingId.value, text = editingText.value.trim();
  if (!text) return;
  try { await authStore.editMessage(id, text); const m = messages.value.find((x) => x.id === id || x.key === id); if (m) m.content = text; }
  catch (err) { alert("Failed to edit message."); } finally { cancelEdit(); }
}
async function deleteMessageNow(message) { if (!confirm("Delete this message?")) return; try { await authStore.deleteMessage(message.id || message.key); } catch (err) { alert("Failed to delete message."); } }
async function react(message, emoji) { try { await authStore.toggleReaction(message.id || message.key, emoji); } catch (err) {} reactingTo.value = null; }
function toggleReactionPicker(message) { reactingTo.value = reactingTo.value === (message.id || message.key) ? null : (message.id || message.key); }

async function sendMessage() {
  const text = newMessage.value.trim();
  if (!text && !pendingFile.value) return;
  const file = pendingFile.value; pendingFile.value = null; newMessage.value = ""; stopTyping();
  try {
    const data = file ? await authStore.sendRoomMessageWithAttachment(roomId, text, file) : await authStore.sendRoomMessage(roomId, text);
    if (!messages.value.some((m) => m.id === data.id)) messages.value.push({ ...data, key: data.id });
    scrollToBottom();
  } catch (err) { console.error(err); newMessage.value = text; pendingFile.value = file; }
}
function onFileChange(e) { pendingFile.value = e.target.files[0]; }
function onTyping() { if (!socket) return; socket.send({ type: "typing", is_typing: true }); clearTimeout(typingStopTimer); typingStopTimer = setTimeout(stopTyping, 2500); }
function stopTyping() { if (!socket) return; socket.send({ type: "typing", is_typing: false }); clearTimeout(typingStopTimer); }
async function markRead() { try { await authStore.markRoomRead(roomId); chatStore.clearUnread(roomId); } catch (err) {} }
function scrollToBottom() { nextTick(() => { if (messagesContainer.value) messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight; }); }
function fitHeight() {
    if (!layoutRef.value) return;

    const top = layoutRef.value.getBoundingClientRect().top;

    layoutRef.value.style.height =
        Math.max(240, window.innerHeight - top) + "px";
}

/* ---- 1:1 calls: ask the user first whether to open mic/camera ---- */
const showCallModal = ref(false);
const pendingCallType = ref("video");
const callMic = ref(true);
const callCam = ref(true);
const callTarget = ref("");
const callStarting = ref(false);

function openCallModal(type) {
  if (!canCall.value) return;
  pendingCallType.value = type;
  callMic.value = true;
  callCam.value = type === "video";
  callTarget.value = otherParticipants.value[0]?.id || "";
  showCallModal.value = true;
}
function cancelCallModal() { showCallModal.value = false; }
async function confirmStartCall() {
  if (!callTarget.value) { alert("Choose someone to call."); return; }
  callStarting.value = true;
  try {
    await callsStore.initiateCall(callTarget.value, pendingCallType.value);
    router.push(`/call/${callsStore.activeCall.id}?audio=${callMic.value ? 1 : 0}&video=${callCam.value ? 1 : 0}`);
    showCallModal.value = false;
  } catch (err) {
    alert(err.response?.data?.detail || "Failed to start call.");
  } finally {
    callStarting.value = false;
  }
}

/* ---- Voice room: live audio (mesh WebRTC) with optional camera ---- */
let localStream = null;
let peers = new Map();
let pendingICE = new Map(); // otherId -> [RTCIceCandidateInit, ...] (arriving before remote description)
let audioCtx = null;
let analysers = new Map();
let rafId = null;

const voiceActive = ref(false);
const voiceJoining = ref(false);
const voiceError = ref("");
const voicePeerCount = ref(0);
const micEnabled = ref(true);
const speakerEnabled = ref(true);
const camEnabled = ref(false);
const speakingIds = ref([]);
const voiceUsers = ref([]);
const remoteVideoPeers = ref([]);
const iceServers = ref([{ urls: "stun:stun.l.google.com:19302" }]);
const remoteAudioContainer = ref(null);
const localVideo = ref(null);
const autoJoinModal = ref(false);
const onlineUsers = ref([]);
const showPeopleModal = ref(false);

/* Resizable chat divider */
const chatWidth = ref(360);
const chatHeight = ref(320);
const isStacked = ref(false);
let stackMql = null;
let ro = null;
function updateStacked() { isStacked.value = stackMql && stackMql.matches; }
const chatPanelStyle = computed(() => ({ flex: isStacked.value ? `0 0 ${chatHeight.value}px` : `0 0 ${chatWidth.value}px` }));
let resizeState = null;
function startResize(e) {
  if (isStacked.value) resizeState = { startP: e.clientY, startH: chatHeight.value };
  else resizeState = { startP: e.clientX, startW: chatWidth.value };
  document.body.style.cursor = isStacked.value ? "row-resize" : "col-resize";
  document.body.style.userSelect = "none";
  window.addEventListener("pointermove", onResize);
  window.addEventListener("pointerup", stopResize);
  window.addEventListener("pointercancel", stopResize);
}
function onResize(e) {
  if (!resizeState) return;
  if (resizeState.startH !== undefined) {
    const d = resizeState.startP - e.clientY; // drag up -> taller chat
    chatHeight.value = Math.min(Math.max(resizeState.startH + d, 220), window.innerHeight - 220);
  } else {
    const d = resizeState.startP - e.clientX; // drag left -> wider chat
    chatWidth.value = Math.min(Math.max(resizeState.startW + d, 280), window.innerWidth - 440);
  }
  fitHeight();
}
function stopResize() {
  resizeState = null;
  document.body.style.cursor = "";
  document.body.style.userSelect = "";
  window.removeEventListener("pointermove", onResize);
  window.removeEventListener("pointerup", stopResize);
  window.removeEventListener("pointercancel", stopResize);
}

const voicePeerList = computed(() => otherParticipants.value.filter((p) => voiceUsers.value.includes(String(p.id))));
function isSpeaking(id) { return speakingIds.value.includes(id); }
function addVoiceUser(id) { if (!voiceUsers.value.includes(id)) voiceUsers.value = [...voiceUsers.value, id]; }
function removeVoiceUser(id) { voiceUsers.value = voiceUsers.value.filter((x) => x !== id); }
function addOnlineUser(id) { if (!onlineUsers.value.includes(id)) onlineUsers.value = [...onlineUsers.value, id]; }
function removeOnlineUser(id) { onlineUsers.value = onlineUsers.value.filter((x) => x !== id); }
function addRemoteVideoPeer(id) { if (!remoteVideoPeers.value.includes(id)) remoteVideoPeers.value = [...remoteVideoPeers.value, id]; }
function hasRemoteVideo(id) { return remoteVideoPeers.value.includes(id); }

const participantList = computed(() => room.value?.participants || []);
const participantCount = computed(() => participantList.value.length);
function isOnline(id) { return id === meId.value || onlineUsers.value.includes(id); }
function isVoice(id) { return id === meId.value ? voiceActive.value : voiceUsers.value.includes(id); }
const onlineCount = computed(() => participantList.value.filter((p) => isOnline(String(p.id))).length);
const statusCounts = computed(() => { let v = 0, o = 0, f = 0; for (const p of participantList.value) { const id = String(p.id); if (isVoice(id)) v++; else if (isOnline(id)) o++; else f++; } return { v, o, f }; });
const sortedParticipants = computed(() => {
  const q = memberQuery.value.trim().toLowerCase();
  const rank = (id) => (isVoice(id) ? 0 : isOnline(id) ? 1 : 2);
  return participantList.value
    .filter((p) => !q || (p.username || "").toLowerCase().includes(q))
    .slice().sort((a, b) => rank(String(a.id)) - rank(String(b.id)));
});
const memberQuery = ref("");
const groupedParticipants = computed(() => {
  const q = memberQuery.value.trim().toLowerCase();
  const filtered = sortedParticipants.value.filter((p) => !q || (p.username || "").toLowerCase().includes(q));
  const groups = [
    { key: "voice", label: "In voice", items: [] },
    { key: "online", label: "Online", items: [] },
    { key: "offline", label: "Offline", items: [] },
  ];
  for (const p of filtered) {
    const id = String(p.id);
    if (isVoice(id)) groups[0].items.push(p);
    else if (isOnline(id)) groups[1].items.push(p);
    else groups[2].items.push(p);
  }
  return groups.filter((g) => g.items.length);
});
const spotlightParticipant = computed(() => {
  const ids = speakingIds.value;
  if (!ids.length) return null;
  for (const p of participantList.value) { if (ids.includes(String(p.id))) return p; }
  return null;
});
function peerName(pid) { const p = participantList.value.find((x) => String(x.id) === pid); return p?.username || "User"; }
const TILE_GRADIENTS = [
  "linear-gradient(135deg, #2f7bff, #38bdf8)",
  "linear-gradient(135deg, #ec4899, #fb7185)",
  "linear-gradient(135deg, #10b981, #34d399)",
  "linear-gradient(135deg, #f59e0b, #fbbf24)",
  "linear-gradient(135deg, #8b5cf6, #a78bfa)",
  "linear-gradient(135deg, #06b6d4, #22d3ee)",
  "linear-gradient(135deg, #ef4444, #f97316)",
  "linear-gradient(135deg, #6366f1, #818cf8)",
];
function tileGradient(name) {
  let h = 0; const s = String(name || "?");
  for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0;
  return TILE_GRADIENTS[h % TILE_GRADIENTS.length];
}

function shouldOffer(otherId) { return meId.value < otherId; }
function sendSignal(signal, candidate, targetId) { if (socket) socket.send({ type: "signal", signal, candidate, target_id: targetId }); }

function ensureAudioContext() {
  if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  if (audioCtx.state === "suspended") audioCtx.resume();
}
function setupAnalyser(stream, id) {
  if (!stream) return;
  try { ensureAudioContext(); const src = audioCtx.createMediaStreamSource(stream); const an = audioCtx.createAnalyser(); an.fftSize = 256; src.connect(an); analysers.set(id, { analyser: an, data: new Uint8Array(an.frequencyBinCount) }); } catch (e) {}
}
function startLevelLoop() {
  const tick = () => {
    const speaking = [];
    analysers.forEach(({ analyser, data }, id) => { analyser.getByteFrequencyData(data); let s = 0; for (let i = 0; i < data.length; i++) s += data[i]; if (s / data.length > 16) speaking.push(id); });
    speakingIds.value = speaking;
    rafId = requestAnimationFrame(tick);
  };
  tick();
}
function stopLevelLoop() { if (rafId) cancelAnimationFrame(rafId); rafId = null; }

function attachRemoteAudio(otherId, stream) {
  if (!remoteAudioContainer.value) return;
  let el = remoteAudioContainer.value.querySelector(`audio[data-peer="${otherId}"]`);
  if (!el) { el = document.createElement("audio"); el.setAttribute("data-peer", otherId); el.autoplay = true; el.playsInline = true; remoteAudioContainer.value.appendChild(el); }
  el.muted = !speakerEnabled.value;
  el.srcObject = stream;
  el.play().catch(() => {});
}
function attachRemoteVideo(otherId, stream) {
  nextTick(() => { document.querySelectorAll(`video[data-peer-video="${otherId}"]`).forEach((el) => { el.srcObject = stream; }); });
}

async function ensurePeer(otherId, offer) {
  if (peers.has(otherId)) return peers.get(otherId);
  const pc = new RTCPeerConnection({ iceServers: iceServers.value });
  if (localStream) localStream.getTracks().forEach((t) => pc.addTrack(t, localStream));
  pc.ontrack = (e) => {
    const stream = e.streams && e.streams[0];
    if (e.track.kind === "video") { addRemoteVideoPeer(otherId); attachRemoteVideo(otherId, stream); }
    else if (stream) { attachRemoteAudio(otherId, stream); }
    if (stream) setupAnalyser(stream, otherId);
  };
  pc.onicecandidate = (e) => { if (e.candidate) sendSignal("ice", e.candidate, otherId); };
  peers.set(otherId, pc);
  voicePeerCount.value = peers.size;
  if (offer && shouldOffer(otherId)) {
    try { const o = await pc.createOffer(); await pc.setLocalDescription(o); sendSignal("offer", o.sdp, otherId); } catch (err) { console.error("Voice offer error", err); }
  }
  return pc;
}

function closePeer(otherId) {
  const pc = peers.get(otherId);
  if (pc) { try { pc.close(); } catch (e) {} peers.delete(otherId); voicePeerCount.value = peers.size; }
  pendingICE.delete(otherId);
  analysers.delete(otherId);
  const el = remoteAudioContainer.value?.querySelector(`audio[data-peer="${otherId}"]`);
  if (el) el.remove();
  remoteVideoPeers.value = remoteVideoPeers.value.filter((x) => x !== otherId);
}

// Apply any ICE candidates that arrived before the remote SDP was set.
async function flushICE(otherId, pc) {
  const buffered = pendingICE.get(otherId);
  if (!buffered || !buffered.length) return;
  pendingICE.delete(otherId);
  for (const c of buffered) { try { await pc.addIceCandidate(c); } catch (e) {} }
}

async function renegotiate(otherId) {
  const pc = peers.get(otherId);
  if (!pc) return;
  try {
    if (shouldOffer(otherId)) { const o = await pc.createOffer(); await pc.setLocalDescription(o); sendSignal("offer", o.sdp, otherId); }
    else { sendSignal("renegotiate", null, otherId); }
  } catch (e) { console.error("Renegotiate error", e); }
}

function toggleMic() {
  if (!localStream) return;
  const t = localStream.getAudioTracks()[0];
  if (t) { t.enabled = !t.enabled; micEnabled.value = t.enabled; }
}

function toggleSpeaker() {
  speakerEnabled.value = !speakerEnabled.value;
  if (remoteAudioContainer.value) {
    remoteAudioContainer.value.querySelectorAll("audio").forEach((el) => { el.muted = !speakerEnabled.value; });
  }
}

async function toggleCamera() {
  if (!voiceActive.value || !localStream) return;
  if (camEnabled.value) {
    const vt = localStream.getVideoTracks()[0];
    if (vt) { peers.forEach((pc) => { const s = pc.getSenders().find((x) => x.track && x.track.kind === "video"); if (s) s.replaceTrack(null); }); vt.stop(); localStream.removeTrack(vt); }
    camEnabled.value = false;
    document.querySelectorAll("video.local-video").forEach((el) => { el.srcObject = localStream; });
    return;
  }
  if (!mediaSupported()) { voiceError.value = mediaContextError("Camera"); return; }
  try {
    const s = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
    const vt = s.getVideoTracks()[0];
    localStream.addTrack(vt);
    const toRene = [];
    peers.forEach((pc, id) => {
      const sender = pc.getSenders().find((x) => x.track && x.track.kind === "video");
      if (sender) { sender.replaceTrack(vt); } else { pc.addTrack(vt, localStream); toRene.push(id); }
    });
    camEnabled.value = true;
    nextTick(() => { document.querySelectorAll("video.local-video").forEach((el) => { el.srcObject = localStream; }); });
    toRene.forEach((id) => renegotiate(id));
  } catch (e) { voiceError.value = "Could not access camera."; }
}
async function joinVoice() {
  voiceJoining.value = true;
  voiceError.value = "";
  if (!mediaSupported()) { voiceError.value = mediaContextError("Microphone"); voiceJoining.value = false; return; }
  try {
    localStream = await navigator.mediaDevices.getUserMedia({ audio: true, video: false });
    micEnabled.value = true;
    camEnabled.value = false;
    ensureAudioContext();
    setupAnalyser(localStream, meId.value);
    voiceActive.value = true;
    if (socket) socket.send({ type: "voice", is_active: true });
    voiceUsers.value.forEach((id) => ensurePeer(id, shouldOffer(id)));
    startLevelLoop();
    nextTick(() => { document.querySelectorAll("video.local-video").forEach((el) => { el.srcObject = localStream; }); });
  } catch (err) {
    voiceError.value = "Could not access microphone. " + (err.message || "");
    localStream = null;
  } finally {
    voiceJoining.value = false;
  }
}

function leaveVoice() {
  if (socket) socket.send({ type: "voice", is_active: false });
  stopLevelLoop();
  peers.forEach((pc) => { try { pc.close(); } catch (e) {} });
  peers.clear();
  pendingICE.clear();
  voicePeerCount.value = 0;
  analysers.clear();
  if (audioCtx) { try { audioCtx.close(); } catch (e) {} audioCtx = null; }
  if (localStream) { localStream.getTracks().forEach((t) => t.stop()); localStream = null; }
  if (remoteAudioContainer.value) remoteAudioContainer.value.innerHTML = "";
  voiceUsers.value = [];
  remoteVideoPeers.value = [];
  speakingIds.value = [];
  micEnabled.value = true;
  camEnabled.value = false;
  speakerEnabled.value = true;
  voiceActive.value = false;
}

function declineAutoJoin() { autoJoinModal.value = false; }
async function acceptAutoJoin() { autoJoinModal.value = false; await joinVoice(); }

async function leaveRoom() {
  try { if (voiceActive.value) leaveVoice(); } catch (e) {}
  try { if (socket) socket.close(); } catch (e) {}
  try { await authStore.leaveRoom(roomId); } catch (err) {}
  router.push("/rooms");
}

onMounted(async () => {
  if (!authStore.user) { try { await authStore.fetchProfile(); } catch (e) {} }
  await loadRoom();
  await loadMessages();
  await joinRoom();
  try { iceServers.value = await authStore.getICEServers(); } catch (e) {}
  connectSocket();
  markRead();
  if (canCall.value) autoJoinModal.value = true;
  stackMql = window.matchMedia("(max-width: 900px)");
  isStacked.value = stackMql.matches;
  stackMql.addEventListener("change", updateStacked);
  nextTick(fitHeight);
  window.addEventListener("resize", fitHeight);
  const topbar = document.querySelector(".topbar");
  if (topbar && window.ResizeObserver) {
    ro = new ResizeObserver(() => fitHeight());
    ro.observe(topbar);
  }
});
onUnmounted(() => { if (voiceActive.value) leaveVoice(); if (socket) socket.close(); window.removeEventListener("pointermove", onResize); window.removeEventListener("pointerup", stopResize); window.removeEventListener("pointercancel", stopResize); if (stackMql) stackMql.removeEventListener("change", updateStacked); window.removeEventListener("resize", fitHeight); if (ro) ro.disconnect(); });
</script>
<style scoped>
/* Room layout: stage (people) + chat */
.room-layout {
  display: flex;
  align-items: stretch;
  gap: 14px;
  height: calc(100vh - 150px);
  min-height: 420px;
}

.stage {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  height: 100%;
  border: 1px solid var(--line);
  border-radius: 16px;
  overflow: hidden;
  background: var(--panel-soft);
  box-shadow: 0 18px 48px rgba(2,8,23,0.4);
}
.stage-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 16px 20px;
  border-bottom: 1px solid var(--line);
  background: linear-gradient(180deg, rgba(255,255,255,0.04), transparent);
  flex-wrap: wrap;
}
.stage-title { display: inline-flex; align-items: center; gap: 10px; }
.stage-title h3 { margin: 0; font-size: 1.1rem; letter-spacing: 0.2px; }
.stage-icon {
  display: grid;
  place-items: center;
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: linear-gradient(135deg, var(--blue), var(--sky));
  box-shadow: 0 8px 20px rgba(47,123,255,0.4);
  font-size: 1.1rem;
}
.stage-meta { display: inline-flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.stage-meta .muted { font-size: 0.8rem; }
.pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 11px;
  border-radius: 999px;
  background: rgba(16,185,129,0.14);
  border: 1px solid rgba(16,185,129,0.3);
  color: #6ee7b7;
  font-size: 0.78rem;
  font-weight: 700;
}
.pill.voice { background: rgba(16,185,129,0.22); border-color: rgba(16,185,129,0.45); }
.stage-grid {
  flex: 1;
  overflow-y: auto;
  padding: 14px 18px 18px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.stage-grid::-webkit-scrollbar { width: 8px; }
.stage-grid::-webkit-scrollbar-thumb { background: rgba(126,147,191,0.3); border-radius: 999px; }
.member-search {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  border-bottom: 1px solid var(--line);
  background: rgba(255,255,255,0.03);
}
.member-search .search-icon { font-size: 0.9rem; opacity: 0.7; }
.member-search-input {
  flex: 1;
  padding: 8px 12px;
  border-radius: 10px;
  border: 1px solid var(--line);
  background: rgba(255,255,255,0.05);
  color: var(--ink);
  font-size: 0.88rem;
}
.member-search-input:focus { outline: none; border-color: var(--blue-light); }
.stage-section { display: flex; flex-direction: column; gap: 8px; }
.stage-section-label {
  font-size: 0.72rem;
  font-weight: 800;
  letter-spacing: 0.6px;
  text-transform: uppercase;
  color: var(--muted);
  padding: 0 2px;
}
.stage-tiles { display: flex; flex-wrap: wrap; gap: 12px; }
.ptile-avatar-img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }

.ptile {
  position: relative;
  display: flex;
  flex-direction: column;
  flex: 1 1 150px;
  max-width: 220px;
  gap: 8px;
  padding: 10px;
  border-radius: 16px;
  border: 1px solid var(--line);
  background: linear-gradient(180deg, rgba(255,255,255,0.05), rgba(255,255,255,0.02));
  transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
  overflow: hidden;
}
.ptile:hover { transform: translateY(-3px); box-shadow: 0 16px 36px rgba(2,8,23,0.5); border-color: rgba(56,189,248,0.4); }
.ptile.online { border-color: rgba(16,185,129,0.25); }
.ptile.self { border-color: rgba(56,189,248,0.45); }
.ptile.speaking { border-color: rgba(16,185,129,0.85); animation: speakPulse 1.3s ease-in-out infinite; }
@keyframes speakPulse {
  0%,100% { box-shadow: 0 0 0 2px rgba(16,185,129,0.4), 0 0 18px rgba(16,185,129,0.35); }
  50% { box-shadow: 0 0 0 3px rgba(16,185,129,0.65), 0 0 30px rgba(16,185,129,0.6); }
}
.ptile-media {
  position: relative;
  width: 100%;
  aspect-ratio: 1/1;
  min-height: 0;
  border-radius: 12px;
  overflow: hidden;
  background: #0c1830;
  box-shadow: inset 0 0 0 1px rgba(255,255,255,0.06);
}
.ptile-media video { width: 100%; height: 100%; object-fit: cover; }
.ptile-media video.mirror { transform: scaleX(-1); }
.ptile-avatar {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  font-size: 2.2rem;
  font-weight: 800;
  color: #fff;
  text-shadow: 0 2px 8px rgba(0,0,0,0.35);
}
.ptile-overlay {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  padding: 14px 10px 8px;
  background: linear-gradient(180deg, transparent, rgba(2,8,23,0.85));
  color: #fff;
}
.ptile-oname {
  font-size: 0.82rem;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.mic-badge {
  display: grid;
  place-items: center;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: rgba(16,185,129,0.9);
  color: #fff;
  font-size: 0.66rem;
  flex: 0 0 auto;
  box-shadow: 0 2px 6px rgba(0,0,0,0.4);
}
.mic-badge.muted { background: rgba(239,68,68,0.9); }
.ptile-corner { position: absolute; top: 8px; right: 8px; }
.ptile-corner .p-dot { width: 11px; height: 11px; box-shadow: 0 0 0 2px rgba(6,13,28,0.8); }
.ptile-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  padding: 0 2px;
}
.ptile-name {
  font-size: 0.88rem;
  font-weight: 700;
  color: var(--ink);
  display: inline-flex;
  align-items: center;
  gap: 6px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.ptile-status { display: inline-flex; align-items: center; gap: 5px; font-size: 0.7rem; font-weight: 700; }
.voice-tag { color: #6ee7b7; background: rgba(16,185,129,0.14); border: 1px solid rgba(16,185,129,0.3); padding: 1px 8px; border-radius: 999px; }
.on-tag { color: #86efac; }
.off-tag { color: #94a3b8; }
.p-dot { width: 8px; height: 8px; border-radius: 50%; }
.p-dot.on { background: #10b981; box-shadow: 0 0 6px rgba(16,185,129,0.7); }
.p-dot.off { background: #475569; }
.you-tag {
  font-size: 0.6rem;
  font-weight: 800;
  color: #38bdf8;
  background: rgba(56,189,248,0.18);
  padding: 1px 7px;
  border-radius: 999px;
  text-transform: uppercase;
  letter-spacing: 0.4px;
}
.empty-stage { grid-column: 1 / -1; text-align: center; color: var(--muted); padding: 50px 20px; font-size: 0.95rem; }

@keyframes tileIn { from { opacity: 0; transform: translateY(10px) scale(0.96); } to { opacity: 1; transform: none; } }
.ptile { animation: tileIn 0.35s ease both; }
@keyframes onlinePulse {
  0%,100% { box-shadow: inset 0 0 0 1px rgba(255,255,255,0.06), 0 0 0 0 rgba(16,185,129,0); }
  50% { box-shadow: inset 0 0 0 1px rgba(255,255,255,0.06), 0 0 0 4px rgba(16,185,129,0.14); }
}
.ptile.online .ptile-media { animation: onlinePulse 2.6s ease-in-out infinite; }

.spotlight {
  margin: 16px 18px 0;
  border-radius: 16px;
  overflow: hidden;
  border: 2px solid rgba(16,185,129,0.65);
  background: #0c1830;
  box-shadow: 0 0 26px rgba(16,185,129,0.35);
  animation: tileIn 0.3s ease both;
}
.spotlight-media { position: relative; width: 100%; aspect-ratio: 16/7; }
.spotlight-media video { width: 100%; height: 100%; object-fit: cover; }
.spotlight-media video.mirror { transform: scaleX(-1); }
.spotlight-media .ptile-avatar.big { font-size: 3.6rem; }
.spotlight-badge {
  position: absolute;
  top: 12px;
  left: 12px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  border-radius: 999px;
  background: rgba(16,185,129,0.92);
  color: #fff;
  font-size: 0.78rem;
  font-weight: 800;
  box-shadow: 0 4px 12px rgba(0,0,0,0.4);
}
.spotlight-name {
  position: absolute;
  left: 14px;
  bottom: 12px;
  color: #fff;
  font-weight: 800;
  font-size: 1.05rem;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  text-shadow: 0 2px 8px rgba(0,0,0,0.6);
}

/* media controls docked at the bottom of the stage */
.voice-dock { border-top: 1px solid var(--line); background: rgba(6,13,28,0.6); }
.voice-controls {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 7px 12px;
  flex-wrap: nowrap;
  overflow-x: auto;
}
.voice-live { display: inline-flex; align-items: center; gap: 5px; color: #6ee7b7; font-weight: 800; font-size: 0.75rem; white-space: nowrap; flex-shrink: 0; }
.voice-dot { width: 8px; height: 8px; border-radius: 50%; background: #10b981; box-shadow: 0 0 0 3px rgba(16,185,129,0.25); animation: voicePulse 1.4s ease-in-out infinite; }
@keyframes voicePulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.25); } }
.vc-group { display: inline-flex; gap: 4px; flex-shrink: 0; }
.vc-icon {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 10px;
  border-radius: 8px;
  border: 1px solid var(--line-strong);
  background: rgba(47,123,255,0.14);
  color: var(--ink);
  font-size: 0.78rem;
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.15s ease, transform 0.15s ease;
}
.vc-icon:hover { background: rgba(47,123,255,0.28); transform: translateY(-1px); }
.vc-icon.off { background: rgba(148,163,184,0.16); color: #94a3b8; }
.vc-label { font-size: 0.72rem; }
.vc-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 6px 11px;
  border-radius: 8px;
  border: 1px solid var(--line-strong);
  background: rgba(47,123,255,0.14);
  color: var(--ink);
  font-size: 0.78rem;
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
  flex-shrink: 0;
  transition: background 0.15s ease, transform 0.15s ease;
}
.vc-btn:hover { background: rgba(47,123,255,0.28); transform: translateY(-1px); }
.vc-btn.primary { background: linear-gradient(135deg, var(--blue), var(--blue-dark)); color: #fff; border-color: transparent; }
.vc-btn.off { background: rgba(148,163,184,0.16); color: #94a3b8; }
.vc-btn.leave { background: rgba(239,68,68,0.18); color: #fca5a5; border-color: rgba(239,68,68,0.4); }
.voice-peers { display: inline-flex; gap: 4px; flex-wrap: nowrap; margin-left: auto; flex-shrink: 0; }
.voice-chip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 8px;
  border-radius: 999px;
  background: rgba(148,163,184,0.18);
  color: var(--ink-soft);
  font-size: 0.72rem;
  border: 1px solid var(--line);
  white-space: nowrap;
  transition: all 0.12s ease;
}
.voice-error { color: var(--red); font-size: 0.8rem; }
.remote-audio { position: absolute; width: 0; height: 0; overflow: hidden; opacity: 0; pointer-events: none; }

/* Chat panel on the right */
.chat-panel {
  width: 420px;
  flex: 0 0 420px;
  display: flex;
  flex-direction: column;
  height: 100%;
  min-width: 0;
  border: 1px solid var(--line);
  border-radius: 16px;
  background: var(--panel-soft);
  overflow: hidden;
}
.voice-chip.you { background: rgba(56,189,248,0.18); color: #cfe9ff; }
.voice-chip.speaking { background: rgba(16,185,129,0.3); color: #6ee7b7; border-color: rgba(16,185,129,0.6); box-shadow: 0 0 12px rgba(16,185,129,0.5); transform: scale(1.06); }
.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  display: grid;
  gap: 12px;
  align-content: start;
  min-height: 0;
}
.date-divider { display: grid; justify-items: center; margin: 4px 0; }
.date-divider span { font-size: 0.7rem; color: var(--muted); background: rgba(126,147,191,0.14); padding: 3px 12px; border-radius: 999px; }
.message-row { display: flex; gap: 8px; align-items: flex-start; }
.message-row.own { flex-direction: row-reverse; }
.message-row.own .message-content { text-align: right; align-items: flex-end; }
.avatar.small { width: 32px; height: 32px; font-size: 0.85rem; flex: 0 0 auto; }
.message-content {
  display: flex;
  flex-direction: column;
  gap: 3px;
  min-width: 0;
  max-width: min(72%, 560px);
}
.message-content strong { font-size: 0.78rem; color: var(--ink-soft); }
.message-content p {
  margin: 0;
  padding: 8px 12px;
  border-radius: 12px;
  word-break: break-word;
  color: var(--ink);
  background: #13203c;
  border: 1px solid var(--line);
  font-size: 0.9rem;
}
.message-row.own .message-content p { background: linear-gradient(135deg, var(--blue), var(--blue-dark)); color: #fff; border-color: transparent; }
.msg-image-link { display: block; }
.msg-image { max-width: 200px; max-height: 200px; border-radius: 10px; border: 1px solid var(--line); cursor: pointer; }
.msg-file { display: inline-block; color: var(--blue-light); font-weight: 700; font-size: 0.85rem; }
.msg-meta { font-size: 0.68rem; color: var(--muted); }
.msg-meta .seen { color: var(--blue-light); font-weight: 700; }
.deleted-msg { font-style: italic; color: var(--muted); background: #13203c; border: 1px solid var(--line); padding: 6px 10px; border-radius: 10px; font-size: 0.85rem; }
.edited { color: var(--muted); font-size: 0.7rem; }
.msg-actions { display: flex; gap: 4px; opacity: 0; transition: opacity 0.15s ease; }
.message-row:hover .msg-actions { opacity: 1; }
.msg-action { border: none; background: transparent; font-size: 0.8rem; padding: 2px 4px; border-radius: 6px; cursor: pointer; }
.msg-action:hover { background: rgba(47,123,255,0.18); }
.reactions-row { display: flex; flex-wrap: wrap; gap: 4px; }
.reaction-chip {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 2px 8px;
  border-radius: 999px;
  background: rgba(47,123,255,0.18);
  color: var(--blue-light);
  font-size: 0.74rem;
  cursor: pointer;
  border: 1px solid var(--line);
}
.reaction-chip:hover { background: rgba(47,123,255,0.3); }
.reaction-picker { display: flex; gap: 4px; }
.reaction-btn { border: 1px solid var(--line); background: #0e1d3a; border-radius: 8px; font-size: 1rem; padding: 3px 6px; cursor: pointer; }
.reaction-btn:hover { background: rgba(47,123,255,0.22); }
.edit-form { display: flex; gap: 6px; align-items: center; }
.edit-input { max-width: 220px; }
.primary-button.small, .ghost-button.small { min-height: 0; padding: 6px 10px; font-size: 0.78rem; }
.typing-indicator { color: var(--muted); font-size: 0.78rem; font-style: italic; padding: 2px 6px; }
.empty-chat { text-align: center; color: var(--muted); padding: 30px; font-size: 0.9rem; }
.message-row.system { justify-content: center; }
.system-msg { font-size: 0.74rem; color: var(--muted); background: rgba(126,147,191,0.14); padding: 4px 14px; border-radius: 999px; border: 1px solid var(--line); }

.chat-input-form {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 14px;
  border-top: 1px solid var(--line);
  background: rgba(6,13,28,0.6);
}
.chat-input-form .search-input { min-height: 44px; }
.attach-button {
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: rgba(47,123,255,0.16);
  cursor: pointer;
  font-size: 1.05rem;
  flex: 0 0 auto;
}
.attach-button:hover { background: rgba(47,123,255,0.28); }
.pending-file { font-size: 0.74rem; color: var(--blue-light); max-width: 120px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.search-input { font-size: 0.9rem; }
.room-top-actions { display: flex; gap: 8px; align-items: center; }

.resizer {
  flex: 0 0 8px;
  align-self: stretch;
  display: grid;
  place-items: center;
  cursor: col-resize;
  position: relative;
  border-radius: 8px;
  transition: background 0.15s ease;
  touch-action: none;
}
.resizer:hover, .resizer:active { background: rgba(56,189,248,0.18); }
.resizer-grip { width: 4px; height: 46px; border-radius: 999px; background: rgba(126,147,191,0.45); transition: background 0.15s ease, height 0.15s ease; }
.resizer:hover .resizer-grip, .resizer:active .resizer-grip { background: #38bdf8; height: 70px; }

/* Modals */
.modal-overlay { position: fixed; inset: 0; background: rgba(2, 6, 23, 0.55); display: grid; place-items: center; z-index: 100; padding: 20px; }
.call-pref { display: flex; align-items: center; gap: 10px; padding: 10px 4px; border-radius: 8px; cursor: pointer; font-size: 1rem; color: var(--ink); }
.call-pref input { width: 18px; height: 18px; }
.call-pref:hover { background: rgba(0, 133, 255, 0.06); }
.action-row { display: flex; gap: 10px; margin-top: 14px; }
.field { margin-bottom: 8px; }
.people-card { width: min(440px, 92vw); }
.people-header { display: flex; align-items: baseline; justify-content: space-between; gap: 10px; margin-bottom: 12px; }
.people-header h3 { margin: 0; }
.people-list { display: grid; gap: 8px; max-height: 60vh; overflow-y: auto; }
.people-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 12px;
  border: 1px solid var(--line);
  background: rgba(255,255,255,0.04);
  transition: all 0.12s ease;
}
.people-row.speaking { border-color: rgba(16,185,129,0.6); box-shadow: 0 0 14px rgba(16,185,129,0.35); }
.people-meta { display: grid; gap: 2px; }
.people-meta strong { color: var(--ink); }
.status-line { display: inline-flex; align-items: center; gap: 6px; font-size: 0.78rem; color: var(--muted); }

/* Phone / small tablet responsive */
@media (max-width: 980px) {
  .room-layout {
    flex-direction: column;
    height: auto;
    min-height: calc(100vh - 180px);
  }
  .stage {
    flex: 1 1 auto;
    min-height: 280px;
  }
  .chat-panel {
    width: 100%;
    flex: 0 0 auto;
    min-height: 380px;
    height: 50vh;
  }
  .resizer {
    flex: 0 0 12px;
    width: 100%;
    height: 12px;
    cursor: row-resize;
  }
  .resizer-grip { width: 46px; height: 4px; }
  .stage-tiles { gap: 10px; }
  .ptile { flex: 1 1 130px; max-width: 180px; }
  .voice-controls { gap: 6px; }
  .vc-btn { padding: 5px 9px; font-size: 0.75rem; }
  .vc-icon { padding: 5px 9px; font-size: 0.75rem; }
}

@media (max-width: 640px) {
  .room-layout { gap: 8px; }
  .stage-head { padding: 10px 12px; gap: 6px; }
  .stage-title h3 { font-size: 0.95rem; }
  .stage-icon { width: 28px; height: 28px; font-size: 0.95rem; border-radius: 8px; }
  .stage-meta { gap: 6px; }
  .stage-meta .muted { display: none; }
  .pill { padding: 3px 8px; font-size: 0.68rem; }
  .member-search { padding: 6px 10px; }
  .member-search-input { font-size: 0.82rem; padding: 6px 10px; }
  .stage-grid { padding: 10px 10px 12px; gap: 10px; }
  .stage-section-label { font-size: 0.65rem; }
  .stage-tiles { gap: 8px; }
  .ptile { flex: 0 0 auto; width: 92px; max-width: 92px; padding: 5px; border-radius: 12px; gap: 4px; }
  .ptile-media { aspect-ratio: 1/1; border-radius: 8px; }
  .ptile-avatar { font-size: 1.3rem; }
  .ptile-avatar-img { border-radius: 8px; }
  .ptile-overlay { padding: 10px 5px 4px; }
  .ptile-oname { font-size: 0.66rem; }
  .mic-badge { width: 18px; height: 18px; font-size: 0.55rem; }
  .ptile-corner { top: 5px; right: 5px; }
  .ptile-corner .p-dot { width: 8px; height: 8px; }
  .ptile-foot { gap: 3px; }
  .ptile-name { font-size: 0.66rem; }
  .ptile-status { font-size: 0.58rem; }
  .voice-tag { padding: 0px 5px; font-size: 0.55rem; }
  .you-tag { font-size: 0.5rem; padding: 0px 4px; }
  .voice-controls { gap: 5px; padding: 6px 8px; overflow-x: auto; }
  .vc-icon { padding: 4px 7px; font-size: 0.7rem; gap: 3px; }
  .vc-label { font-size: 0.62rem; }
  .vc-btn { padding: 4px 8px; font-size: 0.68rem; }
  .voice-live { font-size: 0.65rem; }
  .voice-chip { padding: 2px 6px; font-size: 0.62rem; }
  .voice-peers { gap: 3px; }
  .chat-panel { min-height: 300px; }
  .messages-container { padding: 10px; gap: 8px; }
  .message-content { max-width: 82%; }
  .message-content p { font-size: 0.85rem; padding: 6px 9px; }
  .msg-image { max-width: 140px; max-height: 140px; }
  .chat-input-form { padding: 8px; }
  .chat-input-form .search-input { min-height: 38px; padding: 8px 10px; font-size: 0.85rem; }
  .attach-button { width: 34px; height: 34px; font-size: 0.9rem; }
  .room-top-actions { gap: 5px; }
  .ghost-button, .secondary-button { padding: 6px 9px; font-size: 0.75rem; }
}
</style>