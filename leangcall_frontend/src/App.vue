<script setup>
import { computed, watch } from "vue";
import IncomingCallModal from "@/components/IncomingCallModal.vue";
import { useAuthStore } from "@/stores/auth";

const authStore = useAuthStore();

/* Sync the user's chosen background color to a CSS variable on :root so the
   app bar (sidebar/topbar) can tint itself to match, not just the background. */
watch(
  () => authStore.user?.background_color || "",
  (color) => {
    document.documentElement.style.setProperty(
      "--user-bg",
      color || "#060d1c",
    );
  },
  { immediate: true },
);

// Which background mode are we in?
//   fire-bg         -> default animated temple/fire look (no choice made)
//   custom-color-bg -> user's solid color with the fire glow rising from the bottom
//   custom-image-bg -> user's uploaded image with the fire glow at the bottom
const bgClass = computed(() => {
  const u = authStore.user;
  if (u?.background_image) return "custom-image-bg";
  if (u?.background_color) return "custom-color-bg";
  return "fire-bg";
});

// Two fire glow layers reused for custom backgrounds (same look as the default fire).
const FIRE_GLOW =
  "radial-gradient(ellipse 120% 100% at 50% 120%, rgba(255,100,0,0.45) 0%, rgba(255,60,0,0.25) 30%, transparent 70%)," +
  "radial-gradient(ellipse 80% 60% at 50% 130%, rgba(255,180,0,0.55) 0%, rgba(255,80,0,0.2) 40%, transparent 75%)";

const bgStyle = computed(() => {
  const u = authStore.user;
  if (!u) return {};
  if (u.background_image) {
    return {
      backgroundImage: `${FIRE_GLOW}, url("${u.background_image}")`,
      backgroundSize: "200% 200%, 200% 200%, cover",
      backgroundPosition: "50% 100%, 50% 110%, center bottom",
      backgroundRepeat: "no-repeat, no-repeat, no-repeat",
    };
  }
  if (u.background_color) {
    return {
      // fire glow on top of the user's chosen solid color (color is the base layer)
      background: `${FIRE_GLOW}, ${u.background_color}`,
      backgroundSize: "200% 200%, 200% 200%, 100% 100%",
    };
  }
  return {};
});
</script>

<template>
  <div class="app-bg" :class="bgClass" :style="bgStyle"></div>
  <router-view />
  <IncomingCallModal />
</template>

<style>
.app-bg {
  position: fixed;
  inset: 0;
  z-index: -2;
  background-size: cover;
  background-position: center bottom;
  background-repeat: no-repeat;
  background-color: #060d1c;
  transition: background 0.4s ease;
}
.app-bg::after {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(5, 10, 24, 0.55) 0%, rgba(5, 10, 24, 0.2) 40%, rgba(5, 10, 24, 0.75) 100%);
}
/* Custom solid color: keep the fire glow rising from the bottom and gently animate
   it, with a light scrim so the chosen color stays visible. */
.app-bg.custom-color-bg {
  animation: fireMove 8s ease-in-out infinite alternate;
}
.app-bg.custom-color-bg::after {
  background: linear-gradient(180deg, rgba(5, 10, 24, 0.3) 0%, rgba(5, 10, 24, 0.06) 45%, rgba(5, 10, 24, 0.12) 100%);
}
/* Custom image: static fire glow at the bottom, slightly stronger scrim for readability. */
.app-bg.custom-image-bg::after {
  background: linear-gradient(180deg, rgba(5, 10, 24, 0.38) 0%, rgba(5, 10, 24, 0.12) 45%, rgba(5, 10, 24, 0.22) 100%);
}
</style>
