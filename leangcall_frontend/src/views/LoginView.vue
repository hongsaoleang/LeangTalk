<template>
  <main class="auth-page">
    <div class="auth-center">
      <router-link to="/login" class="auth-brand" aria-label="LeangTalk home">
        <span class="brand-mark"><AppLogo /></span>
        <span>LeangTalk</span>
      </router-link>
      <h1>Welcome back.</h1>

      <div class="auth-card">
        <form class="form-stack" @submit.prevent="handleSubmit">
          <div class="field">
            <label for="username">Username or Email</label>
            <input
              id="username"
              v-model="username"
              type="text"
              placeholder="your@email.com"
              autocomplete="username"
              required
            />
          </div>

          <div class="field">
            <label for="password">Password</label>
            <div class="password-control">
              <input
                id="password"
                v-model="password"
                :type="showPassword ? 'text' : 'password'"
                placeholder="Enter your password"
                required
              />
              <button
                type="button"
                class="password-toggle"
                :aria-label="showPassword ? 'Hide password' : 'Show password'"
                @click="showPassword = !showPassword"
              >
                {{ showPassword ? "Hide" : "Show" }}
              </button>
            </div>
          </div>

          <button type="submit" :disabled="loading" class="primary-button full-button">
            {{ loading ? "Logging in..." : "Login" }}
          </button>
        </form>

        <p v-if="error" class="error-text">{{ error }}</p>
        <p class="helper-link">
          Don't have an account?
          <router-link to="/register">Register</router-link>
        </p>
      </div>
    </div>
  </main>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";
import AppLogo from "@/components/AppLogo.vue";

const router = useRouter();
const authStore = useAuthStore();

const username = ref("");
const password = ref("");
const showPassword = ref(false);
const loading = ref(false);
const error = ref("");

async function handleSubmit() {
  loading.value = true;
  error.value = "";
  try {
    await authStore.login(username.value, password.value);
    router.push("/");
  } catch (err) {
    error.value = err.response?.data?.detail || "Login failed. Please try again.";
  } finally {
    loading.value = false;
  }
}
</script>
