from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from users.models import User
from users.serializers import UserSerializer
from friends.models import Friendship
from friends.serializers import FriendshipSerializer
from friends.services import FriendService
from notifications.models import Notification
from users.presence_views import is_user_online


def push_notification(user, payload):
    try:
        from asgiref.sync import async_to_sync
        from channels.layers import get_channel_layer
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f"notifications_{user.id}",
            {"type": "send_notification", "data": payload},
        )
    except Exception:
        pass


class SearchUsersView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        query = request.query_params.get("q", "")
        if not query:
            return Response([], status=status.HTTP_200_OK)
        users = list(FriendService.search_users(query, request.user))
        data = UserSerializer(users, many=True, context={"request": request}).data
        for user_data, user in zip(data, users):
            user_data["friendship_status"] = FriendService.get_friendship_status(request.user, user)
        return Response(data)


class SendFriendRequestView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, user_id):
        try:
            to_user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)
        try:
            friendship = FriendService.send_friend_request(request.user, to_user)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        Notification.objects.create(
            recipient=to_user,
            sender=request.user,
            notification_type="friend_request",
            title="New friend request",
            body=f"{request.user.username} wants to be your friend.",
            data={"friendship_id": str(friendship.id), "user_id": str(request.user.id)},
        )
        push_notification(
            to_user,
            {
                "type": "friend_request",
                "title": "New friend request",
                "body": f"{request.user.username} wants to be your friend.",
                "data": {"friendship_id": str(friendship.id), "user_id": str(request.user.id)},
            },
        )
        serializer = FriendshipSerializer(friendship, context={"request": request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class AcceptFriendRequestView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, friendship_id):
        try:
            friendship = FriendService.accept_friend_request(friendship_id, request.user)
        except Friendship.DoesNotExist:
            return Response({"detail": "Friend request not found."}, status=status.HTTP_404_NOT_FOUND)
        except PermissionError:
            return Response({"detail": "Not authorized."}, status=status.HTTP_403_FORBIDDEN)
        Notification.objects.create(
            recipient=friendship.requester,
            sender=request.user,
            notification_type="friend_accepted",
            title="Friend request accepted",
            body=f"{request.user.username} accepted your friend request.",
            data={"user_id": str(request.user.id)},
        )
        push_notification(
            friendship.requester,
            {
                "type": "friend_accepted",
                "title": "Friend request accepted",
                "body": f"{request.user.username} accepted your friend request.",
                "data": {"user_id": str(request.user.id)},
            },
        )
        serializer = FriendshipSerializer(friendship, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class RejectFriendRequestView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, friendship_id):
        try:
            friendship = FriendService.reject_friend_request(friendship_id, request.user)
        except Friendship.DoesNotExist:
            return Response({"detail": "Friend request not found."}, status=status.HTTP_404_NOT_FOUND)
        except PermissionError:
            return Response({"detail": "Not authorized."}, status=status.HTTP_403_FORBIDDEN)
        serializer = FriendshipSerializer(friendship, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class CancelFriendRequestView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, friendship_id):
        try:
            FriendService.cancel_friend_request(friendship_id, request.user)
        except Friendship.DoesNotExist:
            return Response({"detail": "Friend request not found."}, status=status.HTTP_404_NOT_FOUND)
        except PermissionError:
            return Response({"detail": "Not authorized."}, status=status.HTTP_403_FORBIDDEN)
        return Response(status=status.HTTP_204_NO_CONTENT)


class RemoveFriendView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, friendship_id):
        try:
            FriendService.remove_friend(friendship_id, request.user)
        except Friendship.DoesNotExist:
            return Response({"detail": "Friendship not found."}, status=status.HTTP_404_NOT_FOUND)
        except PermissionError:
            return Response({"detail": "Not authorized."}, status=status.HTTP_403_FORBIDDEN)
        return Response(status=status.HTTP_204_NO_CONTENT)


class FriendsListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        friends = FriendService.get_friends(request.user)
        data = UserSerializer(friends, many=True).data
        for fdata, friend in zip(data, friends):
            fdata["is_online"] = is_user_online(friend)
        return Response(data, status=status.HTTP_200_OK)


class FriendRequestsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        requests_type = request.query_params.get("type", "received")
        friendships = FriendService.get_friend_requests(request.user, status=requests_type)
        serializer = FriendshipSerializer(friendships, many=True, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class FriendshipStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, user_id):
        try:
            other_user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)
        status = FriendService.get_friendship_status(request.user, other_user)
        return Response({"status": status}, status=status.HTTP_200_OK)
