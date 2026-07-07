import uuid
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from chat.models import Room, RoomMessage, MessageReaction, MessageReadStatus
from chat.serializers import RoomMessageSerializer


class MessageDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def _get_message(self, request, message_id):
        try:
            return RoomMessage.objects.get(id=message_id)
        except RoomMessage.DoesNotExist:
            return None

    def patch(self, request, message_id):
        message = self._get_message(request, message_id)
        if not message:
            return Response({"detail": "Message not found."}, status=status.HTTP_404_NOT_FOUND)
        if message.sender != request.user:
            return Response({"detail": "Not authorized."}, status=status.HTTP_403_FORBIDDEN)
        if message.is_deleted:
            return Response({"detail": "Cannot edit deleted message."}, status=status.HTTP_400_BAD_REQUEST)
        content = request.data.get("content", "").strip()
        if not content:
            return Response({"detail": "Content cannot be empty."}, status=status.HTTP_400_BAD_REQUEST)
        message.content = content
        message.save()
        from chat.views import push_room_event
        push_room_event(
            str(message.room_id),
            "chat_edit",
            {
                "message_id": str(message.id),
                "content": message.content,
                "sender_id": str(message.sender.id),
                "updated_at": message.updated_at.isoformat() if message.updated_at else None,
            },
        )
        return Response(RoomMessageSerializer(message, context={"request": request}).data)

    def delete(self, request, message_id):
        message = self._get_message(request, message_id)
        if not message:
            return Response({"detail": "Message not found."}, status=status.HTTP_404_NOT_FOUND)
        if message.sender != request.user:
            return Response({"detail": "Not authorized."}, status=status.HTTP_403_FORBIDDEN)
        room_id = str(message.room_id)
        message_id = str(message.id)
        message.is_deleted = True
        message.content = ""
        message.attachment = None
        message.attachment_type = "none"
        message.save()
        from chat.views import push_room_event
        push_room_event(room_id, "chat_delete", {"message_id": message_id})
        return Response(status=status.HTTP_204_NO_CONTENT)


class MessageReactionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, message_id):
        try:
            message = RoomMessage.objects.get(id=message_id)
        except RoomMessage.DoesNotExist:
            return Response({"detail": "Message not found."}, status=status.HTTP_404_NOT_FOUND)
        if message.is_deleted:
            return Response({"detail": "Cannot react to deleted message."}, status=status.HTTP_400_BAD_REQUEST)
        emoji = (request.data.get("emoji") or "").strip()
        if not emoji:
            return Response({"detail": "emoji is required."}, status=status.HTTP_400_BAD_REQUEST)
        reaction, created = MessageReaction.objects.get_or_create(
            message=message, user=request.user, emoji=emoji
        )
        if not created:
            reaction.delete()
            action = "removed"
        else:
            action = "added"
        from chat.views import push_room_event
        push_room_event(
            str(message.room_id),
            "chat_reaction",
            {
                "message_id": str(message.id),
                "user_id": str(request.user.id),
                "username": request.user.username,
                "emoji": emoji,
                "action": action,
            },
        )
        return Response({"action": action, "emoji": emoji})


class UnreadCountsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        rooms = Room.objects.filter(participants=request.user, is_active=True)
        counts = {}
        for room in rooms:
            unread = (
                RoomMessage.objects.filter(room=room, is_deleted=False)
                .exclude(sender=request.user)
                .exclude(read_statuses__user=request.user)
                .count()
            )
            counts[str(room.id)] = unread
        return Response(counts)
