from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from chat.models import Room, RoomMessage
from chat.serializers import RoomMessageSerializer
from users.models import User


class MessageSearchView(APIView):
    """Search messages across all rooms the user belongs to."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        query = request.query_params.get("q", "").strip()
        if not query:
            return Response([])
        rooms = Room.objects.filter(participants=request.user, is_active=True)
        messages = (
            RoomMessage.objects.filter(room__in=rooms, is_deleted=False, content__icontains=query)
            .select_related("sender", "room")[:50]
        )
        result = []
        for m in messages:
            result.append({
                "id": str(m.id),
                "content": m.content,
                "timestamp": m.timestamp.isoformat(),
                "sender": {"id": str(m.sender.id), "username": m.sender.username},
                "room": {"id": str(m.room.id), "name": m.room.name, "is_direct": m.room.is_direct},
            })
        return Response(result)
