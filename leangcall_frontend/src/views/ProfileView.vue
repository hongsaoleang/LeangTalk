<template>
  <AppShell eyebrow="Account" title="Profile">
    <section class="card compact-card">
      <div class="profile-head">
        <span class="avatar large">
          <img v-if="avatarSrc" :src="avatarSrc" alt="avatar" />
          <span v-else class="avatar-letter">{{ userInitial }}</span>
        </span>
        <div>
          <h2>{{ user.username || "Your profile" }}</h2>
          <p class="muted">{{ user.email }}</p>
          <span class="status-pill" :class="statusClass">{{
            user.status || "offline"
          }}</span>
        </div>
      </div>

      <form class="form-stack" @submit.prevent="handleSubmit">
        <div class="field">
          <label for="username">Username</label>
          <input id="username" v-model="form.username" type="text" />
          <small>You can use any username - spaces and symbols allowed.</small>
        </div>
        <div class="field">
          <label for="bio">Bio</label>
          <textarea id="bio" v-model="form.bio" rows="3"></textarea>
        </div>
        <div class="field">
          <label for="status">Status</label>
          <select id="status" v-model="form.status">
            <option value="online">Online</option>
            <option value="offline">Offline</option>
            <option value="busy">Busy</option>
            <option value="away">Away</option>
          </select>
        </div>
        <div class="action-row">
          <button type="submit" :disabled="loading" class="primary-button">
            {{ loading ? "Saving..." : "Save" }}
          </button>
          <router-link to="/my-qr" class="secondary-button"
            >My QR Code</router-link
          >
        </div>
      </form>
      <p v-if="success" class="success-text">Saved.</p>
      <p v-if="error" class="error-text">{{ error }}</p>
    </section>

    <section class="card compact-card avatar-card">
      <h2>Avatar</h2>
      <p class="section-copy">Upload your own avatar image.</p>
      <div class="avatar-upload">
        <span class="avatar large">
          <img v-if="avatarSrc" :src="avatarSrc" alt="avatar" />
          <span v-else class="avatar-letter">{{ userInitial }}</span>
        </span>
        <label class="ghost-button"
          >Choose file<input
            type="file"
            accept="image/*"
            hidden
            @change="onAvatarChange"
        /></label>
        <button
          v-if="avatarFile"
          class="primary-button"
          :disabled="uploading"
          @click="uploadAvatarNow"
        >
          {{ uploading ? "Uploading..." : "Upload" }}
        </button>
        <button v-if="user.avatar" class="danger-button" @click="removeAvatar">
          Remove upload
        </button>
      </div>
      <p
        v-if="avatarMessage"
        :class="avatarMessageType === 'error' ? 'error-text' : 'success-text'"
      >
        {{ avatarMessage }}
      </p>
    </section>

    <section class="card compact-card avatar-card">
      <h2>Background Color</h2>
      <p class="section-copy">
        Pick a color for your app background. The default is a fiery glow at the
        bottom.
      </p>

      <div class="color-grid">
        <button
          v-for="color in BG_COLORS"
          :key="color.value"
          class="color-tile"
          :class="{ active: user.background_color === color.value }"
          :style="{ background: color.value }"
          :title="color.label"
          @click="setBgColor(color.value)"
        >
          <span>{{ color.label }}</span>
        </button>
        <button
          class="color-tile reset"
          :class="{ active: !user.background_color }"
          @click="setBgColor('')"
        >
          <span>Default (fire)</span>
        </button>
      </div>

      <div class="custom-color">
        <label>Custom color<input v-model="customColor" type="color" /></label>
        <button
          class="primary-button"
          :disabled="!customColor"
          @click="setBgColor(customColor)"
        >
          Apply
        </button>
      </div>
      <p
        v-if="bgMessage"
        :class="bgMessageType === 'error' ? 'error-text' : 'success-text'"
      >
        {{ bgMessage }}
      </p>
    </section>

    <section class="card compact-card avatar-card">
      <h2>Change Password</h2>
      <form class="form-stack" @submit.prevent="handleChangePassword">
        <div class="field">
          <label for="oldpw">Current password</label
          ><input
            id="oldpw"
            v-model="pw.old"
            type="password"
            autocomplete="current-password"
            required
          />
        </div>
        <div class="field">
          <label for="newpw">New password</label
          ><input
            id="newpw"
            v-model="pw.new"
            type="password"
            autocomplete="new-password"
            required
          />
        </div>
        <button type="submit" :disabled="pwLoading" class="primary-button">
          {{ pwLoading ? "Updating..." : "Update password" }}
        </button>
      </form>
      <p
        v-if="pwMsg"
        :class="pwType === 'error' ? 'error-text' : 'success-text'"
      >
        {{ pwMsg }}
      </p>
    </section>

    <section class="card compact-card avatar-card">
      <h2>Notifications</h2>
      <label class="toggle-row"
        ><span>Play sounds for messages &amp; calls</span
        ><input type="checkbox" v-model="soundsEnabled" @change="saveSounds"
      /></label>
    </section>

    <section class="card compact-card avatar-card warn-zone">
      <h2>Clear Profile</h2>
      <p class="section-copy">
        Remove your avatar, bio, status, and background choices, but keep your
        account.
      </p>
      <button
        class="danger-button"
        :disabled="clearLoading"
        @click="handleClearProfile"
      >
        {{ clearLoading ? "Clearing..." : "Clear my profile" }}
      </button>
      <p
        v-if="clearMsg"
        :class="clearType === 'error' ? 'error-text' : 'success-text'"
      >
        {{ clearMsg }}
      </p>
    </section>

    <section class="card compact-card avatar-card danger-zone">
      <h2>Delete Account</h2>
      <p class="section-copy">
        Permanently delete your account and all your data. This cannot be
        undone.
      </p>
      <button
        class="danger-button"
        :disabled="deleteLoading"
        @click="handleDeleteAccount"
      >
        {{ deleteLoading ? "Deleting..." : "Delete my account" }}
      </button>
      <p v-if="deleteError" class="error-text">{{ deleteError }}</p>
    </section>
  </AppShell>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import AppShell from "@/components/AppShell.vue";
import { useAuthStore } from "@/stores/auth";
import { avatarUrl } from "@/utils/avatar";

const BG_COLORS = [
  { value: "#0a1830", label: "Midnight" },
  { value: "#1e1b4b", label: "Deep Indigo" },
  { value: "#312e81", label: "Indigo" },
  { value: "#064e3b", label: "Forest" },
  { value: "#14532d", label: "Green" },
  { value: "#7f1d1d", label: "Dark Red" },
  { value: "#9a3412", label: "Burnt Orange" },
  { value: "#c2410c", label: "Orange" },
  { value: "#713f12", label: "Brown" },
  { value: "#581c87", label: "Purple" },
  { value: "#831843", label: "Magenta" },
  { value: "#000000", label: "Black" },
];

const authStore = useAuthStore();
const router = useRouter();
const user = ref({});
const form = ref({ username: "", bio: "", status: "offline" });
const loading = ref(false);
const success = ref(false);
const error = ref("");
const avatarFile = ref(null);
const uploading = ref(false);
const avatarMessage = ref("");
const avatarMessageType = ref("");
const bgMessage = ref("");
const bgMessageType = ref("");
const customColor = ref("#2f7bff");
const deleteLoading = ref(false);
const deleteError = ref("");
const clearLoading = ref(false);
const clearMsg = ref("");
const clearType = ref("");
const pw = ref({ old: "", new: "" });
const pwLoading = ref(false);
const pwMsg = ref("");
const pwType = ref("");
const soundsEnabled = ref(localStorage.getItem("leangtalk_sound") !== "off");

const userInitial = computed(
  () => user.value.username?.charAt(0).toUpperCase() || "L",
);
const avatarSrc = computed(() => avatarUrl(user.value));
const statusClass = computed(() => {
  const s = user.value.status;
  if (s === "online") return "";
  if (s === "busy") return "warn";
  return "neutral";
});

function hydrateProfile(profile = {}) {
  user.value = profile;
  form.value = {
    username: profile.username || "",
    bio: profile.bio || "",
    status: profile.status || "offline",
  };
}

onMounted(async () => {
  if (authStore.user) hydrateProfile(authStore.user);
  try {
    hydrateProfile(await authStore.fetchProfile());
  } catch (err) {
    error.value = "Failed to load profile.";
  }
});

async function handleSubmit() {
  loading.value = true;
  error.value = "";
  success.value = false;
  try {
    const data = await authStore.updateProfile(form.value);
    hydrateProfile(data);
    authStore.user = data;
    success.value = true;
  } catch (err) {
    error.value = err.response?.data?.detail || "Failed to save profile.";
  } finally {
    loading.value = false;
  }
}

function onAvatarChange(e) {
  avatarFile.value = e.target.files[0];
  avatarMessage.value = "";
}
async function uploadAvatarNow() {
  if (!avatarFile.value) return;
  uploading.value = true;
  avatarMessage.value = "";
  try {
    const data = await authStore.uploadAvatar(avatarFile.value);
    hydrateProfile(data);
    authStore.user = data;
    avatarMessage.value = "Avatar updated!";
    avatarMessageType.value = "success";
    avatarFile.value = null;
  } catch (err) {
    avatarMessage.value =
      err.response?.data?.detail || "Failed to upload avatar.";
    avatarMessageType.value = "error";
  } finally {
    uploading.value = false;
  }
}

async function removeAvatar() {
  try {
    const data = await authStore.updateProfile({ avatar: "" });
    hydrateProfile(data);
    authStore.user = data;
  } catch (err) {
    avatarMessage.value = "Failed to remove avatar.";
    avatarMessageType.value = "error";
  }
}

async function setBgColor(color) {
  bgMessage.value = "";
  bgMessageType.value = "";
  try {
    const data = await authStore.updateProfile({ background_color: color });
    hydrateProfile(data);
    authStore.user = data;
    bgMessage.value = "Background color updated.";
    bgMessageType.value = "success";
  } catch (err) {
    bgMessage.value =
      err.response?.data?.detail || "Failed to update background color.";
    bgMessageType.value = "error";
  }
}

async function handleDeleteAccount() {
  if (!confirm("Delete your account permanently? This cannot be undone."))
    return;
  deleteLoading.value = true;
  deleteError.value = "";
  try {
    await authStore.deleteAccount();
    router.push("/login");
  } catch (err) {
    deleteError.value =
      err.response?.data?.detail || "Failed to delete account.";
  } finally {
    deleteLoading.value = false;
  }
}

async function handleClearProfile() {
  if (
    !confirm(
      "Clear your profile? This removes avatar, bio, status, and background color but keeps your account.",
    )
  )
    return;
  clearLoading.value = true;
  clearMsg.value = "";
  try {
    const data = await authStore.clearProfile();
    hydrateProfile(data);
    authStore.user = data;
    clearMsg.value = "Profile cleared.";
    clearType.value = "success";
  } catch (err) {
    clearMsg.value = err.response?.data?.detail || "Failed to clear profile.";
    clearType.value = "error";
  } finally {
    clearLoading.value = false;
  }
}

async function handleChangePassword() {
  pwLoading.value = true;
  pwMsg.value = "";
  try {
    await authStore.changePassword(pw.value.old, pw.value.new);
    pwMsg.value = "Password updated.";
    pwType.value = "success";
    pw.value = { old: "", new: "" };
  } catch (err) {
    pwMsg.value = err.response?.data?.detail || "Failed to update password.";
    pwType.value = "error";
  } finally {
    pwLoading.value = false;
  }
}

function saveSounds() {
  localStorage.setItem("leangtalk_sound", soundsEnabled.value ? "on" : "off");
}
</script>

<style scoped>
.avatar-card {
  margin-top: 18px;
}
.avatar-upload {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
  margin-top: 16px;
}
.profile-head .status-pill {
  margin-top: 6px;
}
.toggle-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  cursor: pointer;
  margin-top: 8px;
}
.toggle-row input {
  width: 20px;
  height: 20px;
  accent-color: var(--blue);
}
.color-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 12px;
  margin-top: 14px;
}
.color-tile {
  display: grid;
  place-items: center;
  height: 60px;
  border: 2px solid transparent;
  border-radius: 12px;
  cursor: pointer;
  transition:
    transform 0.15s ease,
    box-shadow 0.15s ease;
  padding: 6px;
}
.color-tile:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 24px rgba(0, 0, 0, 0.35);
}
.color-tile.active {
  border-color: var(--blue);
  box-shadow: 0 0 0 2px rgba(47, 123, 255, 0.35);
}
.color-tile span {
  font-size: 0.72rem;
  font-weight: 700;
  color: #fff;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.7);
  text-align: center;
}
.color-tile.reset {
  background: linear-gradient(135deg, #1a1a2e, #2d1b15);
}
.custom-color {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 16px;
}
.custom-color input[type="color"] {
  width: 52px;
  height: 42px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: transparent;
  cursor: pointer;
}
.danger-zone {
  border-color: rgba(239, 68, 68, 0.35);
}
.warn-zone {
  border-color: rgba(245, 158, 11, 0.35);
}

@media (max-width: 640px) {
  .color-grid { grid-template-columns: repeat(auto-fill, minmax(80px, 1fr)); }
  .color-tile { height: 50px; }
  .custom-color { flex-direction: column; align-items: flex-start; }
}
</style>
