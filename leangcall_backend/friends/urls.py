from django.urls import path
from friends.views import (
    SearchUsersView,
    SendFriendRequestView,
    AcceptFriendRequestView,
    RejectFriendRequestView,
    CancelFriendRequestView,
    RemoveFriendView,
    FriendsListView,
    FriendRequestsView,
    FriendshipStatusView,
)

urlpatterns = [
    path("users/search/", SearchUsersView.as_view(), name="search_users"),
    path("requests/send/<uuid:user_id>/", SendFriendRequestView.as_view(), name="send_friend_request"),
    path("requests/accept/<uuid:friendship_id>/", AcceptFriendRequestView.as_view(), name="accept_friend_request"),
    path("requests/reject/<uuid:friendship_id>/", RejectFriendRequestView.as_view(), name="reject_friend_request"),
    path("requests/cancel/<uuid:friendship_id>/", CancelFriendRequestView.as_view(), name="cancel_friend_request"),
    path("remove/<uuid:friendship_id>/", RemoveFriendView.as_view(), name="remove_friend"),
    path("list/", FriendsListView.as_view(), name="friends_list"),
    path("requests/", FriendRequestsView.as_view(), name="friend_requests"),
    path("status/<uuid:user_id>/", FriendshipStatusView.as_view(), name="friendship_status"),
]
