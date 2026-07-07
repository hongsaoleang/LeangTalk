from django.urls import path
from calls.views import (
    CallInitiateView,
    CallDetailView,
    CallAcceptView,
    CallRejectView,
    CallEndView,
    CallHistoryView,
)

urlpatterns = [
    path("initiate/", CallInitiateView.as_view(), name="call-initiate"),
    path("<uuid:call_id>/", CallDetailView.as_view(), name="call-detail"),
    path("<uuid:call_id>/accept/", CallAcceptView.as_view(), name="call-accept"),
    path("<uuid:call_id>/reject/", CallRejectView.as_view(), name="call-reject"),
    path("<uuid:call_id>/end/", CallEndView.as_view(), name="call-end"),
    path("history/", CallHistoryView.as_view(), name="call-history"),
]
