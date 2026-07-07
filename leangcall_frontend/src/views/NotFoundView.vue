<template>
  <div class="notfound">
    <div class="nf-card">
      <span class="nf-code">404</span>
      <h1>Page not found</h1>
      <p class="muted">The page you're looking for doesn't exist or has moved.</p>
      <router-link to="/" class="primary-button">Back to Dashboard</router-link>
    </div>
  </div>
</template>

<script setup>
</script>

<style scoped>
.notfound {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 24px;
  background: radial-gradient(circle at 30% 20%, #102a4c 0%, #0a1830 45%, #060d1c 100%);
}
.nf-card {
  text-align: center;
  display: grid;
  gap: 12px;
  justify-items: center;
  padding: 40px;
  border-radius: 20px;
  background: var(--panel);
  border: 1px solid var(--line-strong);
  backdrop-filter: blur(16px);
  max-width: 420px;
}
.nf-code {
  font-size: 4rem;
  font-weight: 900;
  background: linear-gradient(135deg, var(--blue), var(--sky));
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  line-height: 1;
}
.nf-card h1 { margin: 0; color: var(--ink); }
.nf-card .muted { margin: 0 0 10px; }
</style>
