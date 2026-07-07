import uuid
from django.db import models
from django.conf import settings


class Call(models.Model):
    TYPE_CHOICES = (
        ("audio", "Audio"),
        ("video", "Video"),
    )
    STATUS_CHOICES = (
        ("ringing", "Ringing"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
        ("missed", "Missed"),
        ("ended", "Ended"),
        ("cancelled", "Cancelled"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    caller = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="calls_made", on_delete=models.CASCADE
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="calls_received", on_delete=models.CASCADE
    )
    room = models.ForeignKey(
        "chat.Room", related_name="calls", null=True, blank=True, on_delete=models.SET_NULL
    )
    call_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default="video")
    call_status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="ringing")
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.caller} -> {self.receiver} ({self.call_type})"
