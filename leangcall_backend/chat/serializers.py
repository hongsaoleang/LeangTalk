import os

from rest_framework import serializers

from chat.models import Room, RoomMessage, MessageReadStatus, MessageReaction
from users.serializers import UserSerializer


class RoomSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    participants = UserSerializer(many=True, read_only=True)

    class Meta:
        model = Room
        fields = ["id", "name", "created_by", "participants", "created_at", "is_active", "is_direct", "password"]
        read_only_fields = ["id", "created_at", "created_by", "is_direct"]


class RoomCreateSerializer(serializers.ModelSerializer):
    participants = serializers.ListField(
        child=serializers.UUIDField(),
        write_only=True,
        required=False,
    )

    class Meta:
        model = Room
        fields = ["id", "name", "participants"]
        read_only_fields = ["id"]

    def create(self, validated_data):
        participants_data = validated_data.pop("participants", [])
        room = Room.objects.create(**validated_data)
        return room


class ReactionSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = MessageReaction
        fields = ["id", "user", "emoji", "created_at"]
        read_only_fields = ["id", "user", "created_at"]


class RoomMessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    read_by = serializers.SerializerMethodField()
    reactions = serializers.SerializerMethodField()

    class Meta:
        model = RoomMessage
        fields = [
            "id",
            "room",
            "sender",
            "content",
            "attachment",
            "attachment_type",
            "timestamp",
            "updated_at",
            "is_system_message",
            "is_deleted",
            "read_by",
            "reactions",
        ]
        read_only_fields = ["id", "timestamp", "updated_at", "sender", "read_by", "reactions", "is_deleted"]

    def get_read_by(self, obj):
        return list(obj.read_statuses.values_list("user_id", flat=True))

    def get_reactions(self, obj):
        if obj.is_deleted:
            return []
        result = {}
        for r in obj.reactions.select_related("user"):
            result.setdefault(r.emoji, []).append({"user_id": str(r.user.id), "username": r.user.username})
        return result

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")
        if instance.attachment and request:
            url = instance.attachment.url
            data["attachment"] = request.build_absolute_uri(url) if url.startswith("/") else url
        return data
