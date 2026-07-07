from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken

from users.models import User


class AuthService:
    @staticmethod
    def register(username, email, password):
        user = User.objects.create_user(username=username, email=email, password=password)
        return AuthService.build_auth_payload(user)

    @staticmethod
    def login(username=None, email=None, password=None):
        if email:
            user = authenticate(username=email, password=password)
        elif username:
            try:
                user_obj = User.objects.get(username=username)
                user = authenticate(username=user_obj.email, password=password)
            except User.DoesNotExist:
                user = None
        else:
            user = None
        if user is None:
            return None
        return AuthService.build_auth_payload(user)

    @staticmethod
    def build_auth_payload(user):
        from django.utils import timezone
        user.last_seen = timezone.now()
        if user.status == "offline":
            user.status = "online"
        user.save(update_fields=["last_seen", "status"])
        refresh = RefreshToken.for_user(user)
        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": user,
        }

    @staticmethod
    def change_password(user, old_password, new_password):
        if not user.check_password(old_password):
            return False
        user.set_password(new_password)
        user.save()
        return True

    @staticmethod
    def update_profile(user, **kwargs):
        for key, value in kwargs.items():
            setattr(user, key, value)
        user.save()
        return user
