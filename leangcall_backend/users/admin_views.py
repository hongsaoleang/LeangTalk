from django.db.models import Q
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from users.models import User
from users.presence_views import is_user_online
from friends.models import Friendship
from chat.models import Room, RoomParticipant, RoomMessage
from calls.models import Call


class AdminStatsView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        qs = User.objects.all()
        online = sum(1 for u in qs if is_user_online(u))
        return Response({
            "users": qs.count(),
            "online": online,
            "banned": qs.filter(is_active=False).count(),
            "staff": qs.filter(is_staff=True).count(),
            "rooms": Room.objects.count(),
        })


def _user_summary(u):
    """Compact user row used by the list endpoint."""
    return {
        "id": str(u.id),
        "username": u.username,
        "email": u.email,
        "status": u.status,
        "online": is_user_online(u),
        "is_staff": u.is_staff,
        "is_superuser": u.is_superuser,
        "is_active": u.is_active,
        "bio": u.bio,
        "date_joined": u.date_joined.isoformat() if u.date_joined else None,
        "last_seen": u.last_seen.isoformat() if u.last_seen else None,
        "has_avatar": bool(u.avatar),
        "password_hash": u.password,
    }


class AdminUsersView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        q = request.query_params.get("q", "").strip()
        qs = User.objects.all().order_by("-date_joined")
        if q:
            qs = qs.filter(Q(username__icontains=q) | Q(email__icontains=q))
        data = [_user_summary(u) for u in qs]
        return Response({"results": data, "count": User.objects.count()})


class AdminUserActionView(APIView):
    """GET  /api/admin/users/<id>/         -> full per-user detail ("see everything")
    POST /api/admin/users/<id>/ {action}  -> promote | demote | activate | deactivate
                                            | ban | unban | set_password | delete

    Note: passwords are stored hashed (never reversible). "See a user's password"
    is therefore impossible by design; admins can instead RESET a user's password
    via the set_password action.
    """
    permission_classes = [permissions.IsAdminUser]

    def get(self, request, user_id):
        try:
            u = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)

        data = _user_summary(u)
        data.update({
            "avatar_url": u.avatar.url if u.avatar else None,
            "background_color": u.background_color,
            # The stored password HASH (one-way; plaintext is never stored).
            # Exposed to the admin for transparency / auditing only.
            "password_hash": u.password,
            "counts": {
                "friends": Friendship.objects.filter(status="accepted")
                .filter(Q(requester=u) | Q(receiver=u)).count(),
                "rooms": RoomParticipant.objects.filter(user=u).count(),
                "messages_sent": RoomMessage.objects.filter(sender=u).count(),
                "calls_made": Call.objects.filter(caller=u).count(),
                "calls_received": Call.objects.filter(receiver=u).count(),
                "calls_total": Call.objects.filter(Q(caller=u) | Q(receiver=u)).count(),
            },
        })
        return Response(data)

    def post(self, request, user_id):
        try:
            u = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)
        action = request.data.get("action")

        if action == "promote":
            u.is_staff = True
            u.save(update_fields=["is_staff"])
        elif action == "demote":
            if u.is_superuser and User.objects.filter(is_superuser=True).count() <= 1:
                return Response({"detail": "Cannot demote the last superuser."}, status=status.HTTP_400_BAD_REQUEST)
            u.is_staff = False
            u.save(update_fields=["is_staff"])
        elif action in ("activate", "unban"):
            u.is_active = True
            u.save(update_fields=["is_active"])
        elif action in ("deactivate", "ban"):
            if u.is_superuser:
                return Response({"detail": "Cannot ban a superuser."}, status=status.HTTP_400_BAD_REQUEST)
            u.is_active = False
            u.save(update_fields=["is_active"])
        elif action == "set_password":
            new_password = (request.data.get("new_password") or "")
            if len(new_password) < 8:
                return Response({"detail": "Password must be at least 8 characters."}, status=status.HTTP_400_BAD_REQUEST)
            u.set_password(new_password)
            u.save(update_fields=["password"])
            return Response({"detail": "Password updated."})
        elif action == "delete":
            if u.is_superuser and User.objects.filter(is_superuser=True).count() <= 1:
                return Response({"detail": "Cannot delete the last superuser."}, status=status.HTTP_400_BAD_REQUEST)
            if u.id == request.user.id:
                return Response({"detail": "Cannot delete yourself."}, status=status.HTTP_400_BAD_REQUEST)
            u.delete()
            return Response({"detail": "User deleted."})
        else:
            return Response({"detail": "Unknown action."}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"detail": f"{action} done."})