<template>
  <main class="auth-page">
    <div class="auth-center">
      <router-link to="/login" class="auth-brand" aria-label="LeangTalk home">
        <span class="brand-mark"><AppLogo /></span>
        <span>LeangTalk</span>
      </router-link>
      <h1>Create account.</h1>

      <div class="auth-card">
        <form class="form-stack" @submit.prevent="handleSubmit">
          <div class="field">
            <label for="username">Username</label>
            <input
              id="username"
              v-model="username"
              type="text"
              placeholder="Your name"
              autocomplete="username"
              required
            />
            <small>Enter any username you like.</small>
          </div>

          <div class="field">
            <label for="email">Email</label>
            <input id="email" v-model="email" type="email" placeholder="you@example.com" required />
          </div>

          <div class="field">
            <label for="password">Password</label>
            <div class="password-control">
              <input
                id="password"
                v-model="password"
                :type="showPassword ? 'text' : 'password'"
                placeholder="Create a password"
                autocomplete="new-password"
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

          <div class="field">
            <label for="confirmPassword">Confirm password</label>
            <div class="password-control">
              <input
                id="confirmPassword"
                v-model="confirmPassword"
                :type="showConfirmPassword ? 'text' : 'password'"
                placeholder="Repeat your password"
                autocomplete="new-password"
                required
              />
              <button
                type="button"
                class="password-toggle"
                :aria-label="showConfirmPassword ? 'Hide password' : 'Show password'"
                @click="showConfirmPassword = !showConfirmPassword"
              >
                {{ showConfirmPassword ? "Hide" : "Show" }}
              </button>
            </div>
          </div>

          <button type="submit" :disabled="loading" class="primary-button full-button">
            {{ loading ? "Creating account..." : "Create account" }}
          </button>
        </form>

        <p v-if="error" class="error-text">{{ error }}</p>
        <p class="helper-link">
          Already have an account?
          <router-link to="/login">Login</router-link>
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
const email = ref("");
const password = ref("");
const confirmPassword = ref("");
const showPassword = ref(false);
const showConfirmPassword = ref(false);
const loading = ref(false);
const error = ref("");

async function handleSubmit() {
  if (username.value.length === 0) {
    error.value = "Username cannot be empty.";
    return;
  }

  if (password.value !== confirmPassword.value) {
    error.value = "Passwords do not match.";
    return;
  }

  loading.value = true;
  error.value = "";
  try {
    await authStore.register(username.value, email.value, password.value, confirmPassword.value);
    router.push("/");
  } catch (err) {
    error.value =
      err.response?.data?.email?.[0] ||
      err.response?.data?.username?.[0] ||
      err.response?.data?.password?.[0] ||
      err.response?.data?.confirm_password?.[0] ||
      err.response?.data?.non_field_errors?.[0] ||
      "Registration failed. Please try again.";
  } finally {
    loading.value = false;
  }
}
</script>
