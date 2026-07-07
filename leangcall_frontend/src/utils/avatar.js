import { toRelativeMedia } from "@/utils/url";

// Returns the uploaded avatar URL for a user, or null (caller shows initial letter).
export function avatarUrl(user) {
  if (user?.avatar) return toRelativeMedia(user.avatar);
  return null;
}
