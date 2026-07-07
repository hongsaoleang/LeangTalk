import json
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from rest_framework import permissions, status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView

from chat.models import Room, RoomMessage, RoomParticipant, MessageReadStatus, MessageReaction, generate_room_password
from chat.serializers import RoomSerializer, RoomCreateSerializer, RoomMessageSerializer
from users.models import User
from users.serializers import UserSerializer
from notifications.models import Notification


def push_room_message(room, message, request=None):
    """Broadcast a chat message to the room websocket group."""
    try:
        channel_layer = get_channel_layer()
        attachment = None
        if message.attachment:
            attachment = message.attachment.url
        async_to_sync(channel_layer.group_send)(
            f"chat_{room.id}",
            {
                "type": "chat_message",
                "message": message.content,
                "sender": message.sender.username,
                "sender_id": str(message.sender.id),
                "timestamp": message.timestamp.isoformat() if message.timestamp else None,
                "attachment": attachment,
                "attachment_type": message.attachment_type,
                "message_id": str(message.id),
            },
        )
    except Exception:
        pass


def push_room_event(room_id, event_type, payload):
    try:
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f"chat_{room_id}",
            {"type": event_type, **payload},
        )
    except Exception:
        pass


def push_message_notification(room, sender, message):
    """Push a lightweight message event to other participants for live unread badges."""
    try:
        channel_layer = get_channel_layer()
        for p in room.participants.exclude(id=sender.id):
            async_to_sync(channel_layer.group_send)(
                f"notifications_{p.id}",
                {"type": "send_notification", "data": {
                    "type": "message",
                    "room_id": str(room.id),
                    "room_name": room.name,
                    "is_direct": room.is_direct,
                    "sender": {"id": str(sender.id), "username": sender.username},
                    "preview": (message.content or "")[:80],
                }},
            )
    except Exception:
        pass

def push_notification(user, payload):
    try:
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f"notifications_{user.id}",
            {"type": "send_notification", "data": payload},
        )
    except Exception:
        pass


class RoomCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = RoomCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        password = None
        for _ in range(10):
            candidate = generate_room_password()
            if not Room.objects.filter(password=candidate).exists():
                password = candidate
                break
        if password is None:
            password = generate_room_password()
        room = Room.objects.create(
            name=serializer.validated_data["name"],
            created_by=request.user,
            password=password,
        )
        participant_ids = serializer.validated_data.get("participants", [])
        for participant_id in participant_ids:
            try:
                participant = User.objects.get(id=participant_id)
                RoomParticipant.objects.create(room=room, user=participant)
                Notification.objects.create(
                    recipient=participant,
                    sender=request.user,
                    notification_type="room_invite",
                    title="New room invite",
                    body=f"{request.user.username} invited you to '{room.name}'.",
                    data={"room_id": str(room.id), "room_name": room.name},
                )
                push_notification(
                    participant,
                    {
                        "type": "room_invite",
                        "title": "New room invite",
                        "body": f"{request.user.username} invited you to '{room.name}'.",
                        "data": {"room_id": str(room.id), "room_name": room.name},
                    },
                )
            except User.DoesNotExist:
                pass
        RoomParticipant.objects.create(room=room, user=request.user)
        room_data = RoomSerializer(room).data
        room_data["participants"] = UserSerializer(room.participants.all(), many=True, context={"request": request}).data
        return Response(room_data, status=status.HTTP_201_CREATED)


class RoomListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        rooms = Room.objects.filter(participants=request.user, is_active=True).prefetch_related("participants")
        data = []
        for room in rooms:
            room_data = RoomSerializer(room).data
            room_data["participants"] = UserSerializer(room.participants.all(), many=True, context={"request": request}).data
            last = room.messages.filter(is_deleted=False).order_by("-timestamp").first()
            if last:
                room_data["last_message"] = last.content[:120]
                room_data["last_message_at"] = last.timestamp.isoformat()
                room_data["last_sender"] = last.sender.username
            else:
                room_data["last_message"] = ""
                room_data["last_message_at"] = None
                room_data["last_sender"] = ""
            data.append(room_data)
        return Response(data)


class RoomDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, room_id):
        try:
            room = Room.objects.get(id=room_id, participants=request.user)
        except Room.DoesNotExist:
            return Response({"detail": "Room not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = RoomSerializer(room)
        data = serializer.data
        data["participants"] = UserSerializer(room.participants.all(), many=True, context={"request": request}).data
        return Response(data)

    def post(self, request, room_id):
        try:
            room = Room.objects.get(id=room_id, is_active=True)
        except Room.DoesNotExist:
            return Response({"detail": "Room not found."}, status=status.HTTP_404_NOT_FOUND)
        RoomParticipant.objects.get_or_create(room=room, user=request.user)
        return Response(RoomSerializer(room).data, status=status.HTTP_200_OK)

    def delete(self, request, room_id):
        try:
            room = Room.objects.get(id=room_id, created_by=request.user)
            room.is_active = False
            room.save()
        except Room.DoesNotExist:
            return Response({"detail": "Room not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class RoomMessagesView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request, room_id):
        try:
            room = Room.objects.get(id=room_id, participants=request.user)
        except Room.DoesNotExist:
            return Response({"detail": "Room not found."}, status=status.HTTP_404_NOT_FOUND)
        messages = RoomMessage.objects.filter(room=room)
        serializer = RoomMessageSerializer(messages, many=True, context={"request": request})
        return Response(serializer.data)

    def post(self, request, room_id):
        try:
            room = Room.objects.get(id=room_id, participants=request.user)
        except Room.DoesNotExist:
            return Response({"detail": "Room not found."}, status=status.HTTP_404_NOT_FOUND)
        content = request.data.get("content", "")
        attachment = request.FILES.get("attachment")
        attachment_type = "none"
        if attachment:
            ctype = getattr(attachment, "content_type", "") or ""
            if ctype.startswith("image/"):
                attachment_type = "image"
            else:
                attachment_type = "file"
        message = RoomMessage.objects.create(
            room=room,
            sender=request.user,
            content=content,
            attachment=attachment,
            attachment_type=attachment_type,
        )
        push_room_message(room, message, request)
        push_message_notification(room, request.user, message)
        data = RoomMessageSerializer(message, context={"request": request}).data
        return Response(data, status=status.HTTP_201_CREATED)


class DirectMessageView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        other_id = request.data.get("user_id")
        try:
            other_user = User.objects.get(id=other_id)
        except (User.DoesNotExist, ValueError, TypeError):
            return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)
        if other_user == request.user:
            return Response({"detail": "Cannot DM yourself."}, status=status.HTTP_400_BAD_REQUEST)

        existing = (
            Room.objects.filter(is_direct=True, participants=request.user)
            .filter(participants=other_user)
            .first()
        )
        if existing:
            room_data = RoomSerializer(existing).data
            room_data["participants"] = UserSerializer(existing.participants.all(), many=True, context={"request": request}).data
            return Response(room_data, status=status.HTTP_200_OK)

        room_name = f"dm-{request.user.username}-{other_user.username}"
        room = Room.objects.create(name=room_name, created_by=request.user, is_direct=True)
        RoomParticipant.objects.create(room=room, user=request.user)
        RoomParticipant.objects.create(room=room, user=other_user)
        room_data = RoomSerializer(room).data
        room_data["participants"] = UserSerializer(room.participants.all(), many=True, context={"request": request}).data
        return Response(room_data, status=status.HTTP_201_CREATED)


class MessageReadView(APIView):
    """Mark all messages in a room as read by the current user."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, room_id):
        try:
            room = Room.objects.get(id=room_id, participants=request.user)
        except Room.DoesNotExist:
            return Response({"detail": "Room not found."}, status=status.HTTP_404_NOT_FOUND)
        messages = RoomMessage.objects.filter(room=room).exclude(sender=request.user)
        for message in messages:
            MessageReadStatus.objects.get_or_create(message=message, user=request.user)
        # Notify read receipts via websocket
        try:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f"chat_{room.id}",
                {
                    "type": "chat_read",
                    "user_id": str(request.user.id),
                    "user": request.user.username,
                    "room_id": str(room.id),
                },
            )
        except Exception:
            pass
        return Response({"detail": "Marked as read."})




class RoomLeaveView(APIView):
    """Remove the current user from a room's participants."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, room_id):
        try:
            room = Room.objects.get(id=room_id, participants=request.user)
        except Room.DoesNotExist:
            return Response({"detail": "Room not found."}, status=status.HTTP_404_NOT_FOUND)
        RoomParticipant.objects.filter(room=room, user=request.user).delete()
        return Response({"detail": "Left the room."}, status=status.HTTP_200_OK)

class RoomJoinByPasswordView(APIView):
    # Find a room by its auto-generated password and join it.
    # Passwords are uppercase letters + digits only, so input is normalized
    # to uppercase before lookup.
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        password = (request.data.get("password") or "").strip().upper()
        if not password:
            return Response({"detail": "Password required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            room = Room.objects.get(password=password, is_active=True, is_direct=False)
        except Room.DoesNotExist:
            return Response({"detail": "No room found for that password."}, status=status.HTTP_404_NOT_FOUND)
        RoomParticipant.objects.get_or_create(room=room, user=request.user)
        room_data = RoomSerializer(room).data
        room_data["participants"] = UserSerializer(room.participants.all(), many=True, context={"request": request}).data
        return Response(room_data, status=status.HTTP_200_OK)
