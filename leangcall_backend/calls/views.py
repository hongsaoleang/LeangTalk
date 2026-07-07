import uuid
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from calls.models import Call
from calls.serializers import CallSerializer
from chat.models import Room, RoomParticipant
from users.models import User
from notifications.models import Notification


class CallInitiateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        receiver_id = request.data.get("receiver")
        call_type = request.data.get("call_type", "video")
        try:
            receiver = User.objects.get(id=receiver_id)
        except (User.DoesNotExist, ValueError, TypeError):
            return Response(
                {"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND
            )
        if receiver == request.user:
            return Response(
                {"detail": "Cannot call yourself."}, status=status.HTTP_400_BAD_REQUEST
            )
        room_name = f"call-{request.user.username}-{receiver.username}"
        room = Room.objects.create(name=room_name, created_by=request.user)
        RoomParticipant.objects.create(room=room, user=request.user)
        RoomParticipant.objects.create(room=room, user=receiver)
        call = Call.objects.create(
            caller=request.user,
            receiver=receiver,
            room=room,
            call_type=call_type,
            call_status="ringing",
        )
        Notification.objects.create(
            recipient=receiver,
            sender=request.user,
            notification_type="call",
            title=f"Incoming {call_type} call",
            body=f"{request.user.username} is calling you.",
            data={"call_id": str(call.id), "room_id": str(room.id), "call_type": call_type},
        )
        return Response(CallSerializer(call).data, status=status.HTTP_201_CREATED)


class CallDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, call_id):
        try:
            call = Call.objects.get(id=call_id)
        except Call.DoesNotExist:
            return Response(
                {"detail": "Call not found."}, status=status.HTTP_404_NOT_FOUND
            )
        if request.user not in (call.caller, call.receiver):
            return Response(
                {"detail": "Not authorized."}, status=status.HTTP_403_FORBIDDEN
            )
        return Response(CallSerializer(call).data)


class CallAcceptView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, call_id):
        try:
            call = Call.objects.get(id=call_id)
        except Call.DoesNotExist:
            return Response(
                {"detail": "Call not found."}, status=status.HTTP_404_NOT_FOUND
            )
        if call.receiver != request.user:
            return Response(
                {"detail": "Not authorized."}, status=status.HTTP_403_FORBIDDEN
            )
        call.call_status = "accepted"
        call.started_at = timezone.now()
        call.save()
        return Response(CallSerializer(call).data)


class CallRejectView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, call_id):
        try:
            call = Call.objects.get(id=call_id)
        except Call.DoesNotExist:
            return Response(
                {"detail": "Call not found."}, status=status.HTTP_404_NOT_FOUND
            )
        if call.receiver != request.user:
            return Response(
                {"detail": "Not authorized."}, status=status.HTTP_403_FORBIDDEN
            )
        call.call_status = "rejected"
        call.ended_at = timezone.now()
        call.save()
        return Response(CallSerializer(call).data)


class CallEndView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, call_id):
        try:
            call = Call.objects.get(id=call_id)
        except Call.DoesNotExist:
            return Response(
                {"detail": "Call not found."}, status=status.HTTP_404_NOT_FOUND
            )
        if request.user not in (call.caller, call.receiver):
            return Response(
                {"detail": "Not authorized."}, status=status.HTTP_403_FORBIDDEN
            )
        call.call_status = "ended"
        call.ended_at = timezone.now()
        call.save()
        return Response(CallSerializer(call).data)


class CallHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        calls = Call.objects.filter(
            caller=request.user
        ) | Call.objects.filter(receiver=request.user)
        calls = calls.order_by("-created_at")
        serializer = CallSerializer(calls, many=True)
        return Response(serializer.data)
