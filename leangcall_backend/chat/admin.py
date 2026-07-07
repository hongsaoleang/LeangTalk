from django.contrib import admin
from chat.models import Room, RoomParticipant, RoomMessage, MessageReadStatus, MessageReaction
admin.site.register(Room)
admin.site.register(RoomParticipant)
admin.site.register(RoomMessage)
admin.site.register(MessageReadStatus)
admin.site.register(MessageReaction)
