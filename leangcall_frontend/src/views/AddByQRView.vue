<template>
  <AppShell eyebrow="People" title="Add by QR">
    <template #action>
      <router-link to="/my-qr" class="secondary-button">My QR</router-link>
    </template>

    <section class="card qr-card">
      <p class="section-copy">Paste a friend's ID or scan their QR code to send a request.</p>

      <div class="form-stack">
        <div class="field">
          <label for="friendId">Friend's User ID</label>
          <input id="friendId" v-model="manualId" type="text" placeholder="Paste user ID..." />
        </div>

        <div class="action-row">
          <button class="primary-button" :disabled="adding || !manualId.trim()" @click="addManual">
            {{ adding ? "Sending..." : "Send Request" }}
          </button>
          <button class="secondary-button" :disabled="scanning" @click="startScan">
            {{ scanning ? "Scanning..." : "Scan with Camera" }}
          </button>
        </div>
      </div>

      <video v-if="scanning" ref="videoEl" autoplay playsinline class="scan-video"></video>

      <p v-if="message" :class="messageType === 'error' ? 'error-text' : 'success-text'">{{ message }}</p>
      <p v-if="successUser" class="success-text">Friend request sent to <strong>{{ successUser }}</strong>!</p>
    </section>
  </AppShell>
</template>

<script setup>
import { onUnmounted, ref } from "vue";
import AppShell from "@/components/AppShell.vue";
import { useAuthStore } from "@/stores/auth";
import { mediaSupported, mediaContextError } from "@/utils/media";

const authStore = useAuthStore();
const manualId = ref("");
const adding = ref(false);
const scanning = ref(false);
const message = ref("");
const messageType = ref("");
const successUser = ref("");
const videoEl = ref(null);
let stream = null;
let scanInterval = null;
let codeReader = null;

async function addManual() {
  adding.value = true;
  message.value = "";
  successUser.value = "";
  try {
    const data = await authStore.addByQR(manualId.value.trim());
    successUser.value = data?.requester?.username || data?.receiver?.username || "user";
    manualId.value = "";
    messageType.value = "success";
  } catch (err) {
    message.value = err.response?.data?.detail || "Failed to add friend.";
    messageType.value = "error";
  } finally {
    adding.value = false;
  }
}

async function startScan() {
  message.value = "";
  successUser.value = "";
  if (scanning.value) {
    stopScan();
    return;
  }
  if (!mediaSupported()) { message.value = mediaContextError("Camera"); messageType.value = "error"; return; }
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
    scanning.value = true;
    videoEl.value.srcObject = stream;
    await videoEl.value.play();
    loadBarcodeLibrary();
  } catch (err) {
    message.value = "Camera not available. You can paste an ID instead.";
    messageType.value = "error";
    scanning.value = false;
  }
}

async function loadBarcodeLibrary() {
  try {
    const { BrowserMultiFormatReader } = await import("@zxing/browser");
    codeReader = new BrowserMultiFormatReader();
    codeReader.decodeFromVideoDevice(undefined, videoEl.value, (result, _err) => {
      if (result) {
        handleScannedText(result.getText());
      }
    });
  } catch (err) {
    // Fallback: try polling canvas
    startCanvasScan();
  }
}

function startCanvasScan() {
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  scanInterval = setInterval(async () => {
    if (!videoEl.value) return;
    canvas.width = videoEl.value.videoWidth;
    canvas.height = videoEl.value.videoHeight;
    ctx.drawImage(videoEl.value, 0, 0);
    // canvas-based QR scanning would need a lib; keep simple prompt
  }, 1000);
}

function handleScannedText(text) {
  let parsed = text;
  try {
    const obj = JSON.parse(text);
    if (obj.user_id) parsed = obj.user_id;
  } catch (err) {
    if (text.startsWith("leangtalk://add/")) {
      parsed = text.replace("leangtalk://add/", "");
    }
  }
  if (parsed && parsed !== manualId.value) {
    manualId.value = parsed;
    stopScan();
    addManual();
  }
}

function stopScan() {
  scanning.value = false;
  if (stream) {
    stream.getTracks().forEach((t) => t.stop());
    stream = null;
  }
  if (scanInterval) {
    clearInterval(scanInterval);
    scanInterval = null;
  }
  if (codeReader) {
    codeReader = null;
  }
}

onUnmounted(stopScan);
</script>

<style scoped>
.qr-card {
  max-width: 560px;
}
.scan-video {
  width: 100%;
  max-width: 420px;
  border-radius: 12px;
  border: 1px solid var(--line);
  margin-top: 8px;
}
</style>
