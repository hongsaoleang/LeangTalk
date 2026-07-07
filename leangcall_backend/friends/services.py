from django.contrib.auth import get_user_model
from django.db.models import Q

from friends.models import Friendship

User = get_user_model()


class FriendService:
    @staticmethod
    def search_users(query, current_user):
        return User.objects.filter(
            Q(username__icontains=query) | Q(email__icontains=query)
        ).exclude(id=current_user.id)

    @staticmethod
    def send_friend_request(from_user, to_user):
        if Friendship.objects.filter(
            Q(requester=from_user, receiver=to_user) | Q(requester=to_user, receiver=from_user)
        ).exists():
            raise ValueError("Friend request already exists.")
        return Friendship.objects.create(requester=from_user, receiver=to_user)

    @staticmethod
    def accept_friend_request(friendship_id, user):
        friendship = Friendship.objects.get(id=friendship_id)
        if friendship.receiver != user:
            raise PermissionError("Not authorized.")
        friendship.status = "accepted"
        friendship.save()
        return friendship

    @staticmethod
    def reject_friend_request(friendship_id, user):
        friendship = Friendship.objects.get(id=friendship_id)
        if friendship.receiver != user:
            raise PermissionError("Not authorized.")
        friendship.status = "rejected"
        friendship.save()
        return friendship

    @staticmethod
    def cancel_friend_request(friendship_id, user):
        friendship = Friendship.objects.get(id=friendship_id)
        if friendship.requester != user:
            raise PermissionError("Not authorized.")
        friendship.delete()
        return None

    @staticmethod
    def remove_friend(friendship_id, user):
        friendship = Friendship.objects.get(id=friendship_id)
        if friendship.requester != user and friendship.receiver != user:
            raise PermissionError("Not authorized.")
        friendship.delete()
        return None

    @staticmethod
    def get_friends(user):
        friendships = Friendship.objects.filter(
            Q(requester=user) | Q(receiver=user), status="accepted"
        )
        friends = []
        for friendship in friendships:
            friend = friendship.receiver if friendship.requester == user else friendship.requester
            friends.append(friend)
        return friends

    @staticmethod
    def get_friend_requests(user, status="pending"):
        if status == "all":
            return Friendship.objects.filter(Q(requester=user) | Q(receiver=user))
        if status == "sent":
            return Friendship.objects.filter(requester=user, status="pending")
        if status == "received" or status == "pending":
            return Friendship.objects.filter(receiver=user, status="pending")
        return Friendship.objects.filter(requester=user, status=status)

    @staticmethod
    def is_friend(user1, user2):
        return Friendship.objects.filter(
            Q(requester=user1, receiver=user2) | Q(requester=user2, receiver=user1),
            status="accepted",
        ).exists()

    @staticmethod
    def get_friendship_status(user1, user2):
        friendship = Friendship.objects.filter(
            Q(requester=user1, receiver=user2) | Q(requester=user2, receiver=user1)
        ).first()
        if not friendship:
            return "none"
        if friendship.status == "accepted":
            return "accepted"
        if friendship.status == "rejected":
            return "rejected"
        if friendship.requester == user1:
            return "sent"
        if friendship.status == "pending":
            return "received"
        return friendship.status
