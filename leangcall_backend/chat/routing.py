from django.urls import re_path
from chat.consumers import ChatRoomConsumer, NotificationConsumer

websocket_urlpatterns = [
    re_path(r"ws/chat/(?P<room_id>[^/]+)/$", ChatRoomConsumer.as_asgi()),
    re_path(r"ws/notifications/$", NotificationConsumer.as_asgi()),
]
