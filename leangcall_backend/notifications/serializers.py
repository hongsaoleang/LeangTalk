from rest_framework import serializers
from notifications.models import Notification
from users.serializers import UserSerializer


class NotificationSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)

    class Meta:
        model = Notification
        fields = [
            "id",
            "sender",
            "notification_type",
            "title",
            "body",
            "data",
            "is_read",
            "created_at",
        ]
        read_only_fields = ["id", "created_at", "sender"]
