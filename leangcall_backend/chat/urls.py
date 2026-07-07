from django.urls import path

from chat.views import (
    RoomCreateView,
    RoomListView,
    RoomDetailView,
    RoomMessagesView,
    DirectMessageView,
    MessageReadView,
    RoomJoinByPasswordView,
    RoomLeaveView,
)
from chat.search_views import MessageSearchView
from chat.message_views import (
    MessageDetailView,
    MessageReactionView,
    UnreadCountsView,
)

urlpatterns = [
    path("rooms/", RoomCreateView.as_view(), name="room-create"),
    path("rooms/join-by-password/", RoomJoinByPasswordView.as_view(), name="room-join-by-password"),
    path("rooms/<uuid:room_id>/leave/", RoomLeaveView.as_view(), name="room-leave"),
    path("rooms/list/", RoomListView.as_view(), name="room-list"),
    path("rooms/<uuid:room_id>/", RoomDetailView.as_view(), name="room-detail"),
    path("rooms/<uuid:room_id>/messages/", RoomMessagesView.as_view(), name="room-messages"),
    path("rooms/<uuid:room_id>/read/", MessageReadView.as_view(), name="room-read"),
    path("dm/", DirectMessageView.as_view(), name="dm-create"),
    path("messages/<uuid:message_id>/", MessageDetailView.as_view(), name="message-detail"),
    path("messages/<uuid:message_id>/react/", MessageReactionView.as_view(), name="message-react"),
    path("unread-counts/", UnreadCountsView.as_view(), name="unread-counts"),
    path("messages/search/", MessageSearchView.as_view(), name="message-search"),
]
