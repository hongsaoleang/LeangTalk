import os
from datetime import timedelta
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from users.models import User
from users.serializers import UserSerializer

ONLINE_WINDOW = timedelta(seconds=75)


def is_user_online(user):
    if not user:
        return False
    if user.last_seen and timezone.now() - user.last_seen < ONLINE_WINDOW:
        return True
    return False


class HeartbeatView(APIView):
    """Update the current user's last_seen (presence ping)."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        user.last_seen = timezone.now()
        if user.status == "offline":
            user.status = "online"
        user.save(update_fields=["last_seen", "status"])
        return Response({"online": True, "last_seen": user.last_seen.isoformat()})


class OnlineFriendsView(APIView):
    """Return friends currently online (by last_seen)."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        from friends.services import FriendService
        friends = FriendService.get_friends(request.user)
        online = [f for f in friends if is_user_online(f)]
        data = UserSerializer(online, many=True, context={"request": request}).data
        return Response(data)


class ICEServersView(APIView):
    """Return WebRTC ICE server config (STUN + optional TURN from env)."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        servers = [
            {"urls": "stun:stun.l.google.com:19302"},
            {"urls": "stun:stun1.l.google.com:19302"},
        ]
        turn_url = os.environ.get("TURN_URL")
        turn_user = os.environ.get("TURN_USER")
        turn_cred = os.environ.get("TURN_CREDENTIAL")
        if turn_url and turn_user and turn_cred:
            servers.append({
                "urls": turn_url,
                "username": turn_user,
                "credential": turn_cred,
            })
        return Response({"iceServers": servers})
