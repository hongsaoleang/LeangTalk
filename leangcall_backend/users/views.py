import base64
import io

import qrcode
from rest_framework import permissions, status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView

from users.models import User
from users.serializers import (
    ChangePasswordSerializer,
    CustomTokenObtainPairSerializer,
    LoginSerializer,
    RegisterSerializer,
    UserSerializer,
)
from users.services import AuthService


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = AuthService.register(
            username=serializer.validated_data["username"],
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
        )
        return Response(
            {
                "refresh": result["refresh"],
                "access": result["access"],
                "user": UserSerializer(result["user"], context={"request": request}).data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = AuthService.login(
            username=serializer.validated_data.get("username"),
            email=serializer.validated_data.get("email"),
            password=serializer.validated_data["password"],
        )
        if result is None:
            return Response(
                {"detail": "Invalid credentials."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(
            {
                "refresh": result["refresh"],
                "access": result["access"],
                "user": UserSerializer(result["user"], context={"request": request}).data,
            }
        )


class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        serializer = UserSerializer(request.user, context={"request": request})
        return Response(serializer.data)

    def patch(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        AuthService.update_profile(request.user, **serializer.validated_data)
        return Response(UserSerializer(request.user, context={"request": request}).data)

    def delete(self, request):
        """Delete the authenticated user's account and all associated data."""
        request.user.delete()
        return Response({"detail": "Account deleted."}, status=status.HTTP_204_NO_CONTENT)


class ClearProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request):
        """Clear profile fields but keep the account (email, password)."""
        u = request.user
        if u.avatar:
            u.avatar.delete(save=False)
        if u.background_image:
            u.background_image.delete(save=False)
        u.avatar = None
        u.background_image = None
        u.background_color = ""
        u.bio = ""
        u.status = "offline"
        u.save()
        return Response(UserSerializer(u, context={"request": request}).data)


class BackgroundUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request):
        if request.data.get("clear"):
            request.user.background_image = None
            request.user.save(update_fields=["background_image"])
            return Response(UserSerializer(request.user, context={"request": request}).data)
        img = request.FILES.get("background")
        if not img:
            return Response({"detail": "No background file provided."}, status=status.HTTP_400_BAD_REQUEST)
        request.user.background_image = img
        request.user.save(update_fields=["background_image"])
        return Response(UserSerializer(request.user, context={"request": request}).data, status=status.HTTP_200_OK)


class AvatarUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        avatar = request.FILES.get("avatar")
        if not avatar:
            return Response(
                {"detail": "No avatar file provided."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.avatar = avatar
        request.user.save()
        return Response(UserSerializer(request.user, context={"request": request}).data, status=status.HTTP_200_OK)


class QRCodeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """Generate a QR code containing this user's add-friend payload."""
        payload = {
            "type": "leangtalk_add",
            "user_id": str(request.user.id),
            "username": request.user.username,
        }
        import json
        qr = qrcode.QRCode(version=None, box_size=10, border=2)
        qr.add_data(json.dumps(payload))
        qr.make(fit=True)
        img = qr.make_image(fill_color="#0085ff", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        data_url = "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()
        return Response(
            {
                "qr": data_url,
                "user_id": str(request.user.id),
                "username": request.user.username,
                "payload": payload,
            }
        )


class AddByQRView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """Add a friend by scanning a QR code (accepts user_id or raw payload)."""
        user_id = request.data.get("user_id")
        if not user_id:
            return Response(
                {"detail": "user_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            to_user = User.objects.get(id=user_id)
        except (User.DoesNotExist, ValueError, TypeError):
            return Response(
                {"detail": "User not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        if to_user == request.user:
            return Response(
                {"detail": "Cannot add yourself."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        from friends.services import FriendService
        try:
            friendship = FriendService.send_friend_request(request.user, to_user)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        from friends.serializers import FriendshipSerializer
        return Response(FriendshipSerializer(friendship, context={"request": request}).data, status=status.HTTP_201_CREATED)






class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        success = AuthService.change_password(
            request.user,
            old_password=serializer.validated_data["old_password"],
            new_password=serializer.validated_data["new_password"],
        )
        if not success:
            return Response(
                {"detail": "Invalid old password."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(status=status.HTTP_200_OK)


class TokenObtainPairView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = CustomTokenObtainPairSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data)

