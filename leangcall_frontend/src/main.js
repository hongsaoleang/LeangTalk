import { createApp } from "vue";
import { createPinia } from "pinia";
import App from "./App.vue";
import router from "./router";
import "./assets/main.css";

const app = createApp(App);
app.use(createPinia());
app.use(router);
app.mount("#app");

// Reveal the app once the first route/view is ready, then dismiss the splash.
router.isReady().then(() => {
  if (typeof window.__splashFinish === "function") window.__splashFinish();
});
