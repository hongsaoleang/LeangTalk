import { createRouter, createWebHistory } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const routes = [
  { path: "/login", name: "Login", component: () => import("@/views/LoginView.vue"), meta: { guest: true } },
  { path: "/register", name: "Register", component: () => import("@/views/RegisterView.vue"), meta: { guest: true } },
  { path: "/profile", name: "Profile", component: () => import("@/views/ProfileView.vue"), meta: { requiresAuth: true } },
  { path: "/", name: "Home", component: () => import("@/views/HomeView.vue"), meta: { requiresAuth: true } },
  { path: "/friends", name: "Friends", component: () => import("@/views/FriendsView.vue"), meta: { requiresAuth: true } },
  { path: "/friend-requests", name: "FriendRequests", component: () => import("@/views/FriendRequestsView.vue"), meta: { requiresAuth: true } },
  { path: "/search-users", name: "SearchUsers", component: () => import("@/views/SearchUsersView.vue"), meta: { requiresAuth: true } },
  { path: "/search", name: "Search", component: () => import("@/views/SearchView.vue"), meta: { requiresAuth: true } },
  { path: "/admin", name: "Admin", component: () => import("@/views/AdminView.vue"), meta: { requiresAuth: true } },
  { path: "/manage-users", name: "ManageUsers", component: () => import("@/views/ManageUsersView.vue"), meta: { requiresAuth: true } },
  { path: "/room/:roomId", name: "Room", component: () => import("@/views/RoomView.vue"), meta: { requiresAuth: true } },
  { path: "/rooms", name: "Rooms", component: () => import("@/views/RoomsView.vue"), meta: { requiresAuth: true } },
  { path: "/messages", name: "Messages", component: () => import("@/views/DirectMessagesView.vue"), meta: { requiresAuth: true } },
  { path: "/my-qr", name: "MyQR", component: () => import("@/views/MyQRView.vue"), meta: { requiresAuth: true } },
  { path: "/add-by-qr", name: "AddByQR", component: () => import("@/views/AddByQRView.vue"), meta: { requiresAuth: true } },
  { path: "/call-history", name: "CallHistory", component: () => import("@/views/CallHistoryView.vue"), meta: { requiresAuth: true } },
  { path: "/call/:callId", name: "Call", component: () => import("@/views/CallView.vue"), meta: { requiresAuth: true, hideShell: true } },
  { path: "/:pathMatch(.*)*", name: "NotFound", component: () => import("@/views/NotFoundView.vue") },
];

const router = createRouter({ history: createWebHistory(), routes });

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore();
  if (to.meta.requiresAuth && !authStore.isAuthenticated) next("/login");
  else if (to.meta.guest && authStore.isAuthenticated) next("/");
  else next();
});

export default router;
