import uuid
from django.db import models
from django.db.models import Q
from users.models import User


class Friendship(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    requester = models.ForeignKey(User, related_name="friend_requests_sent", on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name="friend_requests_received", on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["requester", "receiver"]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.requester} -> {self.receiver} ({self.status})"
