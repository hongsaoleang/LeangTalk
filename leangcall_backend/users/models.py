import uuid

from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    STATUS_CHOICES = (
        ("online", "Online"),
        ("offline", "Offline"),
        ("busy", "Busy"),
        ("away", "Away"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(
        _("username"),
        max_length=150,
        unique=True,
        help_text=_("Required. 150 characters or fewer. Spaces and any characters allowed."),
        error_messages={
            "unique": _("A user with that username already exists."),
        },
        validators=[
            RegexValidator(
                regex=r"^.+$",
                message=_("Username cannot be empty."),
                code="invalid_username",
            ),
        ],
    )
    email = models.EmailField(unique=True)
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True)
    background_image = models.ImageField(upload_to="backgrounds/", null=True, blank=True)
    background_color = models.CharField(max_length=7, blank=True, default="")
    bio = models.TextField(max_length=500, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="offline")
    last_seen = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        ordering = ["username"]

    def __str__(self):
        return self.username
