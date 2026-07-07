from rest_framework import serializers
from users.serializers import UserSerializer

from friends.models import Friendship


class FriendshipSerializer(serializers.ModelSerializer):
    requester = UserSerializer(read_only=True)
    receiver = UserSerializer(read_only=True)

    class Meta:
        model = Friendship
        fields = ["id", "requester", "receiver", "status", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]
