import json
import time
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from django.contrib.auth import get_user_model

User = get_user_model()


# room_id -> { user_id: username } of currently connected users (in-memory, dev).
ONLINE_USERS = {}


# (room_id, user_id) -> monotonic time of last "joined" system message (dedupe reconnects).
LAST_JOIN = {}


async def get_user_from_token(token):
    try:
        access = AccessToken(token)
        user_id = access["user_id"]
        return await database_sync_to_async(User.objects.get)(id=user_id)
    except (InvalidToken, TokenError, User.DoesNotExist, KeyError):
        return None


class ChatRoomConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        token = self.scope.get("query_string", b"").decode()
        token = token.split("=")[1] if "token=" in token else ""
        self.user = await get_user_from_token(token)
        if not self.user:
            await self.close()
            return
        self.room_id = self.scope["url_route"]["kwargs"]["room_id"]
        self.user_id = str(self.user.id)
        self.room_group_name = f"chat_{self.room_id}"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()
        # Register this user as online, then tell the newcomer who is already here
        # so existing members show as "online" immediately (not just future joiners).
        existing = dict(ONLINE_USERS.get(self.room_id, {}))
        ONLINE_USERS.setdefault(self.room_id, {})[self.user_id] = self.user.username
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_presence",
                "user": self.user.username,
                "user_id": self.user_id,
                "status": "online",
            },
        )
        for uid, uname in existing.items():
            await self.send(text_data=json.dumps({
                "type": "presence",
                "user": uname,
                "user_id": uid,
                "status": "online",
            }))
        # Broadcast a "joined the room" system message (dedupe rapid reconnects).
        key = (self.room_id, self.user_id)
        now = time.monotonic()
        if now - LAST_JOIN.get(key, 0) > 30:
            LAST_JOIN[key] = now
            msg = await database_sync_to_async(self._create_join_message)()
            if msg:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        "type": "chat_message",
                        "message": msg.content,
                        "sender": self.user.username,
                        "sender_id": self.user_id,
                        "timestamp": msg.timestamp.isoformat() if msg.timestamp else None,
                        "attachment": None,
                        "attachment_type": "none",
                        "message_id": str(msg.id),
                        "is_system_message": True,
                    },
                )

    def _create_join_message(self):
        from chat.models import Room, RoomMessage
        try:
            room = Room.objects.get(id=self.room_id)
        except Room.DoesNotExist:
            return None
        return RoomMessage.objects.create(
            room=room,
            sender=self.user,
            content=f"{self.user.username} joined the room",
            is_system_message=True,
        )

    async def disconnect(self, close_code):
        if hasattr(self, "room_group_name") and hasattr(self, "user"):
            ONLINE_USERS.get(self.room_id, {}).pop(self.user_id, None)
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat_presence",
                    "user": self.user.username,
                    "user_id": self.user_id,
                    "status": "offline",
                },
            )
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        try:
            data = json.loads(text_data)
        except (TypeError, ValueError):
            return
        msg_type = data.get("type", "message")
        if msg_type == "signal":
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat_signal",
                    "signal": data.get("signal"),
                    "candidate": data.get("candidate"),
                    "sender_id": self.user_id,
                    "target_id": data.get("target_id"),
                },
            )
        elif msg_type == "voice":
            # Voice-room presence: who is currently in the live audio channel.
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat_voice",
                    "user": self.user.username,
                    "user_id": self.user_id,
                    "is_active": data.get("is_active", True),
                },
            )
        elif msg_type == "presence":
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat_presence",
                    "user": data.get("user", self.user.username),
                    "user_id": self.user_id,
                    "status": data.get("status", "online"),
                },
            )
        elif msg_type == "typing":
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat_typing",
                    "user": self.user.username,
                    "user_id": self.user_id,
                    "is_typing": data.get("is_typing", True),
                },
            )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            "type": "message",
            "message": event.get("message", ""),
            "sender": event.get("sender"),
            "sender_id": event.get("sender_id"),
            "timestamp": event.get("timestamp"),
            "attachment": event.get("attachment"),
            "attachment_type": event.get("attachment_type"),
            "message_id": event.get("message_id"),
            "is_system_message": event.get("is_system_message", False),
            "is_deleted": event.get("is_deleted", False),
        }))

    async def chat_signal(self, event):
        await self.send(text_data=json.dumps({
            "type": "signal",
            "signal": event.get("signal"),
            "candidate": event.get("candidate"),
            "sender_id": event.get("sender_id"),
            "target_id": event.get("target_id"),
        }))

    async def chat_voice(self, event):
        await self.send(text_data=json.dumps({
            "type": "voice",
            "user": event.get("user"),
            "user_id": event.get("user_id"),
            "is_active": event.get("is_active"),
        }))

    async def chat_presence(self, event):
        await self.send(text_data=json.dumps({
            "type": "presence",
            "user": event.get("user"),
            "user_id": event.get("user_id"),
            "status": event.get("status"),
        }))

    async def chat_typing(self, event):
        await self.send(text_data=json.dumps({
            "type": "typing",
            "user": event.get("user"),
            "user_id": event.get("user_id"),
            "is_typing": event.get("is_typing"),
        }))

    async def chat_edit(self, event):
        await self.send(text_data=json.dumps({
            "type": "edit",
            "message_id": event.get("message_id"),
            "content": event.get("content"),
            "sender_id": event.get("sender_id"),
            "updated_at": event.get("updated_at"),
        }))

    async def chat_delete(self, event):
        await self.send(text_data=json.dumps({
            "type": "delete",
            "message_id": event.get("message_id"),
        }))

    async def chat_reaction(self, event):
        await self.send(text_data=json.dumps({
            "type": "reaction",
            "message_id": event.get("message_id"),
            "user_id": event.get("user_id"),
            "username": event.get("username"),
            "emoji": event.get("emoji"),
            "action": event.get("action"),
        }))
    async def chat_read(self, event):
        await self.send(text_data=json.dumps({
            "type": "read",
            "user": event.get("user"),
            "user_id": event.get("user_id"),
            "room_id": event.get("room_id"),
        }))


class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        token = self.scope.get("query_string", b"").decode()
        token = token.split("=")[1] if "token=" in token else ""
        self.user = await get_user_from_token(token)
        if not self.user:
            await self.close()
            return
        self.user_group = f"notifications_{self.user.id}"
        await self.channel_layer.group_add(self.user_group, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "user_group"):
            await self.channel_layer.group_discard(self.user_group, self.channel_name)

    async def send_notification(self, event):
        await self.send(text_data=json.dumps(event["data"]))
