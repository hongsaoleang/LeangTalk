from rest_framework import serializers
from calls.models import Call
from users.serializers import UserSerializer


class CallSerializer(serializers.ModelSerializer):
    caller = UserSerializer(read_only=True)
    receiver = UserSerializer(read_only=True)

    class Meta:
        model = Call
        fields = [
            "id",
            "caller",
            "receiver",
            "room",
            "call_type",
            "call_status",
            "started_at",
            "ended_at",
            "created_at",
        ]
        read_only_fields = ["id", "caller", "started_at", "ended_at", "created_at"]
