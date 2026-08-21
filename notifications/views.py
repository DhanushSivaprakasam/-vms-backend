from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination

from .models import Notification, NotificationTemplate, NotificationPreference, NotificationLog
from .serializers import (
    NotificationPreferenceSerializer,
    NotificationSerializer,
    NotificationUpdateSerializer,
    NotificationTemplateSerializer,
    NotificationCreateSerializer,
    NotificationLogSerializer,
)
from .permissions import IsAdminRole
from .services import NotificationService



def _notification_not_found():
    return Response({"error": "Notification not found."}, status=status.HTTP_404_NOT_FOUND)
# Notification Preferences


class NotificationPreferenceView(APIView):
    permission_classes = [IsAuthenticated]

    def get_preference(self, user):
        preference, _ = NotificationPreference.objects.get_or_create(
            user=user, defaults={"organization": user.org_id},
        )
        return preference

    def get(self, request):
        serializer = NotificationPreferenceSerializer(self.get_preference(request.user))
        return Response(serializer.data)

    def patch(self, request):
        serializer = NotificationPreferenceSerializer(
            self.get_preference(request.user), data=request.data, partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    # A "Save Preferences" button on a settings screen is naturally a
    # full-form submit, so PUT is supported as well as PATCH.
    def put(self, request):
        return self.patch(request)


# In-app Notifications
class NotificationCursorPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class NotificationListCreateView(generics.ListCreateAPIView):

    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer
    pagination_class = NotificationCursorPagination

    def get_queryset(self):
        queryset = Notification.objects.filter(user=self.request.user).order_by("-created_at")

        is_read = self.request.query_params.get("is_read")
        if is_read is not None:
            queryset = queryset.filter(is_read=is_read.lower() == "true")

        return queryset

    def post(self, request):
        if not IsAdminRole().has_permission(request, self):
            return Response(
                {"error": "Only admins can send notifications."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = NotificationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        target_user = serializer.validated_data["user"]

        notification = NotificationService.send(
    user=target_user,
    organization=target_user.org_id,
    visitor=serializer.validated_data.get("visitor"),
    appointment=serializer.validated_data.get("appointment"),
    title=serializer.validated_data["title"],
    message=serializer.validated_data["message"],
)

        return Response(NotificationSerializer(notification).data, status=status.HTTP_201_CREATED)

    def get_queryset(self):
        print("Logged User:", self.request.user.user_id)
        print("Logged Email:", self.request.user.email)

        queryset = Notification.objects.filter(user=self.request.user)

        print("Notifications:", queryset.values(
            "notification_id",
            "user_id",
            "visitor_id"
        ))

        return queryset.order_by("-created_at")


# Notification Detail

class NotificationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, notification_id):
        return Notification.objects.filter(
            notification_id=notification_id, user=request.user,
        ).first()

    def get(self, request, notification_id):
        notification = self.get_object(request, notification_id)
        if notification is None:
            return _notification_not_found()
        return Response(NotificationSerializer(notification).data)

    @extend_schema(
    request=NotificationUpdateSerializer,
    responses=NotificationSerializer,
)
    def patch(self, request, notification_id):
        notification = self.get_object(request, notification_id)
        if notification is None:
            return _notification_not_found()

        serializer = NotificationUpdateSerializer(notification, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(NotificationSerializer(notification).data)

    def delete(self, request, notification_id):
        notification = self.get_object(request, notification_id)
        if notification is None:
            return _notification_not_found()

        notification.delete()
        # A 204 response must not carry a body.
        return Response(status=status.HTTP_204_NO_CONTENT)


# Mark All Notifications Read

class MarkAllNotificationsReadView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        updated_count = Notification.objects.filter(
            user=request.user, is_read=False,
        ).update(is_read=True)

        return Response({"message": f"{updated_count} notification(s) marked as read."})


# Unread Notification Count

class UnreadNotificationCountView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        count = Notification.objects.filter(user=request.user, is_read=False).count()
        return Response({"unread_count": count})


# Notification Templates (org-scoped)

class NotificationTemplateListCreateView(generics.ListCreateAPIView):
    serializer_class = NotificationTemplateSerializer
    permission_classes = [IsAdminRole]

    def get_queryset(self):
        
        return NotificationTemplate.objects.filter(
            organization=self.request.user.org_id
        ).order_by("template_name")

    def perform_create(self, serializer):
        serializer.save(organization=self.request.user.org_id)


class NotificationTemplateDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = NotificationTemplateSerializer
    permission_classes = [IsAdminRole]
    lookup_field = "template_id"

    def get_queryset(self):
        
        return NotificationTemplate.objects.filter(organization=self.request.user.org_id)

# Notification Logs (read-only, org-scoped)
class NotificationLogListView(generics.ListAPIView):
    serializer_class = NotificationLogSerializer
    permission_classes = [IsAdminRole]
    pagination_class = NotificationCursorPagination

    def get_queryset(self):
        return NotificationLog.objects.filter(
            notification__organization=self.request.user.org_id
        ).select_related("notification").order_by("-sent_at")
