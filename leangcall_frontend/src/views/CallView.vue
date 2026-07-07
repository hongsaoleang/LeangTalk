<template>
  <div class="call-screen">
    <div class="call-stage">
      <div class="video-tile remote">
        <video ref="remoteVideo" autoplay playsinline />
        <div v-if="!remoteStream" class="video-placeholder">
          <span class="call-avatar">{{ otherInitial }}</span>
          <span class="call-name">{{ otherName }}</span>
          <span class="call-status">{{ callStatusText }} <span v-if="duration" class="dur">{{ duration }}</span></span>
        </div>
        <div class="glow" />
      </div>
      <div class="video-tile local">
        <video ref="localVideo" autoplay playsinline muted />
        <div v-if="!isVideoEnabled" class="video-placeholder small"><span class="call-avatar sm">{{ userInitial }}</span></div>
        <span class="video-label">You</span>
      </div>
    </div>

    <div class="call-controls">
      <button class="control-button" :class="{ off: !isAudioEnabled }" @click="toggleAudio" :title="isAudioEnabled ? 'Mute' : 'Unmute'">{{ isAudioEnabled ? "\uD83C\uDFA4\uFE0F" : "\uD83D\uDD07" }}</button>
      <button class="control-button" :class="{ off: !isVideoEnabled }" @click="toggleVideo" :title="isVideoEnabled ? 'Stop video' : 'Start video'">{{ isVideoEnabled ? "\uD83D\uDCF9" : "\uD83C\uDF95" }}</button>
      <button class="control-button" :class="{ off: !isSharing }" @click="toggleScreen" title="Share screen">&#128187;</button>
      <button class="control-button end" @click="endCall" title="End call"><span class="end-icon">&#128222;</span></button>
    </div>

    <p v-if="error" class="call-error">{{ error }}</p>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, ref, computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";
import { useCallsStore } from "@/stores/calls";
import { openChatSocket } from "@/services/websocket";
import api from "@/services/api.js";
import { mediaSupported, mediaContextError } from "@/utils/media";

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const callsStore = useCallsStore();

const callId = route.params.callId;
const call = ref(null);
const localVideo = ref(null);
const remoteVideo = ref(null);
const localStream = ref(null);
const remoteStream = ref(null);
const isAudioEnabled = ref(true);
const isVideoEnabled = ref(true);
const isSharing = ref(false);
const error = ref("");
const duration = ref("");
let callStart = null;
let durTimer = null;

let socket = null;
let pc = null;
let statusTimer = null;
const iceServers = ref([{ urls: "stun:stun.l.google.com:19302" }]);

const meId = computed(() => String(authStore.user?.id || ""));
const otherUser = computed(() => {
  if (!call.value) return null;
  return call.value.caller?.id === authStore.user?.id ? call.value.receiver : call.value.caller;
});
const otherId = computed(() => String(otherUser.value?.id || ""));
const otherName = computed(() => otherUser.value?.username || "Calling...");
const otherInitial = computed(() => otherName.value.charAt(0).toUpperCase() || "L");
const userInitial = computed(() => authStore.user?.username?.charAt(0).toUpperCase() || "L");
const isCaller = computed(() => call.value?.caller?.id === authStore.user?.id);

const callStatusText = computed(() => {
  if (!call.value) return "Connecting...";
  const s = call.value.call_status;
  if (s === "ringing") return isCaller.value ? "Ringing..." : "Incoming call";
  if (s === "accepted") return "Connected";
  if (["ended", "rejected", "missed"].includes(s)) return "Call ended";
  return s;
});

function startDuration() {
  callStart = Date.now();
  durTimer = setInterval(() => {
    const s = Math.floor((Date.now() - callStart) / 1000);
    const m = Math.floor(s / 60);
    duration.value = `${String(m).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
  }, 1000);
}

async function initMedia() {
  // Honor the user's pre-call choice (?audio=0/1 & video=0/1). Only request the
  // devices they agreed to open.
  const q = route.query;
  const isAudioCall = call.value?.call_type === "audio";
  const wantVideo = !isAudioCall && String(q.video ?? "1") !== "0";
  const wantAudio = String(q.audio ?? "1") !== "0";
  isVideoEnabled.value = wantVideo;
  isAudioEnabled.value = wantAudio;

  if (!mediaSupported()) { error.value = mediaContextError(); return; }

  try {
    if (wantVideo || wantAudio) {
      localStream.value = await navigator.mediaDevices.getUserMedia({ video: wantVideo, audio: wantAudio });
      if (localVideo.value) localVideo.value.srcObject = localStream.value;
    }
  } catch (err) {
    error.value = "Could not access camera/microphone. " + (err.message || "");
  }
}

function setupPeerConnection() {
  pc = new RTCPeerConnection({ iceServers: iceServers.value });
  pc.ontrack = (event) => {
    remoteStream.value = event.streams[0];
    if (remoteVideo.value) remoteVideo.value.srcObject = remoteStream.value;
    if (!durTimer && callStart === null) startDuration();
  };
  pc.onicecandidate = (event) => { if (event.candidate) sendSignal("ice", event.candidate.candidate, otherId.value); };
  pc.onconnectionstatechange = () => { if (pc.connectionState === "failed") error.value = "Connection failed. Try again."; };
  if (localStream.value) localStream.value.getTracks().forEach((track) => pc.addTrack(track, localStream.value));
}

function sendSignal(signal, candidate, targetId) {
  if (socket && socket.socket && socket.socket.readyState === WebSocket.OPEN) {
    socket.socket.send(JSON.stringify({ type: "signal", signal, candidate, target_id: targetId }));
  }
}

async function createOffer() {
  if (!pc) setupPeerConnection();
  try {
    const offer = await pc.createOffer();
    await pc.setLocalDescription(offer);
    sendSignal("offer", offer.sdp, otherId.value);
  } catch (err) { console.error("Offer error", err); }
}

function startSignaling() {
  if (!call.value?.room) return;
  socket = openChatSocket(call.value.room, {
    onOpen: () => { socket.send({ type: "presence", user: authStore.user?.username, status: "online" }); },
    onPresence: (data) => {
      if (String(data.user_id) === meId.value) return;
      if (data.status === "online" && isCaller.value && pc) createOffer();
    },
    onSignal: async (data) => {
      if (String(data.sender_id) === meId.value) return;
      if (data.target_id && String(data.target_id) !== meId.value) return;
      if (!pc) setupPeerConnection();
      try {
        if (data.signal === "offer") {
          await pc.setRemoteDescription({ type: "offer", sdp: data.candidate });
          const answer = await pc.createAnswer();
          await pc.setLocalDescription(answer);
          sendSignal("answer", answer.sdp, String(data.sender_id));
        } else if (data.signal === "answer") {
          if (!pc.currentRemoteDescription) await pc.setRemoteDescription({ type: "answer", sdp: data.candidate });
        } else if (data.signal === "ice") {
          if (pc.remoteDescription) { try { await pc.addIceCandidate({ candidate: data.candidate, sdpMLineIndex: 0 }); } catch (e) {} }
        }
      } catch (err) { console.error("Signaling error", err); }
    },
  });
}

async function toggleAudio() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { error.value = "Microphone access requires HTTPS on this device."; return; }
  if (!localStream.value) {
    try { localStream.value = await navigator.mediaDevices.getUserMedia({ audio: true }); if (localVideo.value) localVideo.value.srcObject = localStream.value; if (pc) localStream.value.getAudioTracks().forEach((tr) => pc.addTrack(tr, localStream.value)); isAudioEnabled.value = true; }
    catch (e) { error.value = "Could not access microphone."; }
    return;
  }
  const t = localStream.value.getAudioTracks()[0];
  if (t) { t.enabled = !t.enabled; isAudioEnabled.value = t.enabled; }
  else {
    try { const s = await navigator.mediaDevices.getUserMedia({ audio: true }); const at = s.getAudioTracks()[0]; localStream.value.addTrack(at); if (pc) pc.addTrack(at, localStream.value); isAudioEnabled.value = true; }
    catch (e) { error.value = "Could not access microphone."; }
  }
}
async function toggleVideo() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { error.value = "Camera access requires HTTPS on this device."; return; }
  if (!localStream.value) {
    try { localStream.value = await navigator.mediaDevices.getUserMedia({ video: true }); if (localVideo.value) localVideo.value.srcObject = localStream.value; if (pc) localStream.value.getVideoTracks().forEach((tr) => pc.addTrack(tr, localStream.value)); isVideoEnabled.value = true; }
    catch (e) { error.value = "Could not access camera."; }
    return;
  }
  const t = localStream.value.getVideoTracks()[0];
  if (t) { t.enabled = !t.enabled; isVideoEnabled.value = t.enabled; }
  else {
    try { const s = await navigator.mediaDevices.getUserMedia({ video: true }); const vt = s.getVideoTracks()[0]; localStream.value.addTrack(vt); if (localVideo.value) localVideo.value.srcObject = localStream.value; if (pc) pc.addTrack(vt, localStream.value); isVideoEnabled.value = true; }
    catch (e) { error.value = "Could not access camera."; }
  }
}
async function toggleScreen() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getDisplayMedia) { error.value = "Screen sharing requires HTTPS on this device."; return; }
  if (isSharing.value) { isSharing.value = false; await initMedia(); if (pc) { const s = pc.getSenders().find((x) => x.track && x.track.kind === "video"); if (s && localStream.value.getVideoTracks()[0]) s.replaceTrack(localStream.value.getVideoTracks()[0]); } return; }
  try {
    const screen = await navigator.mediaDevices.getDisplayMedia({ video: true, audio: true });
    isSharing.value = true;
    if (localVideo.value) localVideo.value.srcObject = screen;
    localStream.value = screen;
    if (pc) { const s = pc.getSenders().find((x) => x.track && x.track.kind === "video"); if (s && screen.getVideoTracks()[0]) s.replaceTrack(screen.getVideoTracks()[0]); }
    screen.getVideoTracks()[0].onended = () => { isSharing.value = false; initMedia(); };
  } catch (err) { isSharing.value = false; }
}

async function loadCall() {
  try {
    const res = await api.get(`/calls/${callId}/`);
    call.value = res.data;
  } catch (err) {
    if (err.response) { error.value = "Failed to load call. " + (err.response.data.detail || err.message || ""); }
    else { error.value = "Failed to load call — network/HTTPS blocked. If you are on a phone, trust the self-signed certificate first so the backend is reachable, then reload. (" + (err.message || "") + ")"; }
  }
}

function pollStatus() {
  if (!isCaller.value) return;
  statusTimer = setInterval(async () => {
    if (!call.value) return;
    try {
      const res = await api.get(`/calls/${callId}/`);
      const data = res.data;
      call.value.call_status = data.call_status;
      if (["ended", "rejected", "missed"].includes(data.call_status)) { cleanup(); router.push("/call-history"); }
    } catch (err) {}
  }, 3000);
}

async function endCall() { try { await callsStore.endCall(callId); } catch (err) {} cleanup(); router.push("/call-history"); }
function cleanup() {
  if (statusTimer) { clearInterval(statusTimer); statusTimer = null; }
  if (durTimer) { clearInterval(durTimer); durTimer = null; }
  if (socket) { socket.close(); socket = null; }
  if (pc) { try { pc.close(); } catch (e) {} pc = null; }
  if (localStream.value) localStream.value.getTracks().forEach((t) => t.stop());
}

onMounted(async () => {
  if (!authStore.user) { try { await authStore.fetchProfile(); } catch (e) {} }
  await loadCall();
  try { iceServers.value = await authStore.getICEServers(); } catch (e) {}
  await initMedia();
  setupPeerConnection();
  startSignaling();
  pollStatus();
});
onUnmounted(cleanup);
</script>

<style scoped>
.call-screen { position: fixed; inset: 0; background: radial-gradient(circle at 30% 20%, #102a4c 0%, #0a1830 45%, #060d1c 100%); display: grid; grid-template-rows: 1fr auto; z-index: 400; padding: 22px; gap: 16px; }
.call-stage { display: grid; grid-template-columns: 1fr 260px; grid-template-rows: 1fr; gap: 14px; min-height: 0; }
.video-tile { position: relative; background: #0c1830; border-radius: 18px; overflow: hidden; border: 1px solid rgba(56,132,255,0.25); box-shadow: 0 30px 80px rgba(0,0,0,0.55); }
.video-tile.remote { height: 100%; }
.video-tile.local { width: 260px; height: 190px; align-self: end; justify-self: end; }
.video-tile video { width: 100%; height: 100%; object-fit: cover; }
.video-placeholder { position: absolute; inset: 0; display: grid; place-items: center; gap: 10px; color: #dbeafe; text-align: center; }
.video-placeholder.small { gap: 6px; }
.call-avatar { width: 96px; height: 96px; border-radius: 50%; display: grid; place-items: center; font-size: 2.4rem; font-weight: 800; color: #fff; background: linear-gradient(135deg, #1d4ed8, #0ea5e9); box-shadow: 0 0 0 6px rgba(37,99,235,0.18), 0 0 40px rgba(14,165,233,0.5); animation: pulse 2s ease-in-out infinite; }
.call-avatar.sm { width: 56px; height: 56px; font-size: 1.4rem; }
@keyframes pulse { 0%,100% { box-shadow: 0 0 0 6px rgba(37,99,235,0.18), 0 0 40px rgba(14,165,233,0.45); } 50% { box-shadow: 0 0 0 12px rgba(37,99,235,0.08), 0 0 60px rgba(14,165,233,0.7); } }
.call-name { font-size: 1.35rem; font-weight: 800; }
.call-status { color: #7dd3fc; font-size: 0.95rem; }
.dur { color: #e0f2fe; font-weight: 800; }
.glow { position: absolute; inset: 0; background: radial-gradient(circle at 50% 60%, rgba(37,99,235,0.18), transparent 60%); pointer-events: none; }
.video-label { position: absolute; bottom: 10px; left: 10px; background: rgba(6,13,28,0.7); color: #e2e8f0; padding: 4px 10px; border-radius: 8px; font-size: 0.78rem; border: 1px solid rgba(56,132,255,0.3); }
.call-controls { display: flex; justify-content: center; gap: 16px; padding: 10px; }
.control-button { display: grid; place-items: center; width: 56px; height: 56px; border-radius: 50%; background: rgba(56,132,255,0.18); color: #e0f2fe; font-size: 1.35rem; border: 1px solid rgba(56,132,255,0.35); transition: transform 0.15s ease, background 0.15s ease; }
.control-button:hover { transform: translateY(-2px); background: rgba(56,132,255,0.32); }
.control-button.off { background: rgba(148,163,184,0.18); color: #94a3b8; }
.control-button.end { background: linear-gradient(135deg, #ef4444, #b91c1c); color: #fff; border-color: rgba(239,68,68,0.5); transform: rotate(135deg); }
.control-button.end:hover { background: linear-gradient(135deg, #f87171, #dc2626); }
.end-icon { display: inline-block; }
.call-error { color: #fecaca; text-align: center; margin: 0; font-size: 0.9rem; }
@media (max-width: 720px) { .call-stage { grid-template-columns: 1fr; } .video-tile.local { width: 100%; height: 150px; justify-self: stretch; } }
</style>
