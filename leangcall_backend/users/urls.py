from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from users.views import (
    ChangePasswordView,
    ClearProfileView,
    LoginView,
    ProfileView,
    RegisterView,
    TokenObtainPairView,
    BackgroundUploadView,
    AvatarUploadView,
    QRCodeView,
    AddByQRView,
)
from users.presence_views import HeartbeatView, OnlineFriendsView, ICEServersView
from users.admin_views import AdminStatsView, AdminUsersView, AdminUserActionView

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/change-password/", ChangePasswordView.as_view(), name="change_password"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("profile/clear/", ClearProfileView.as_view(), name="clear_profile"),
    path("profile/avatar/", AvatarUploadView.as_view(), name="avatar_upload"),
    path("profile/qr/", QRCodeView.as_view(), name="profile_qr"),
    path("friends/add-by-qr/", AddByQRView.as_view(), name="add_by_qr"),
    path("presence/", HeartbeatView.as_view(), name="presence"),
    path("friends/online/", OnlineFriendsView.as_view(), name="online_friends"),
    path("calls/ice-servers/", ICEServersView.as_view(), name="ice_servers"),
    path("admin/stats/", AdminStatsView.as_view(), name="admin_stats"),
    path("admin/users/", AdminUsersView.as_view(), name="admin_users"),
    path("admin/users/<uuid:user_id>/", AdminUserActionView.as_view(), name="admin_user_action"),
]
