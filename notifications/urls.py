from django.urls import path
from .views import (
    NotificationPreferenceView,
    NotificationListCreateView,
    NotificationDetailView,
    MarkAllNotificationsReadView,
    UnreadNotificationCountView,
    NotificationTemplateListCreateView,
    NotificationTemplateDetailView,
    NotificationLogListView,
)

urlpatterns = [
    # Settings > Notifications Preferences
    path("preferences/", NotificationPreferenceView.as_view(), name="notification-preferences"),

    # Notification Feed
    path("unread-count/", UnreadNotificationCountView.as_view(), name="notification-unread-count"),
    path("mark-all-read/", MarkAllNotificationsReadView.as_view(), name="notification-mark-all-read"),

    # Notification Templates
    path("templates/", NotificationTemplateListCreateView.as_view(), name="notification-template-list-create"),
    path("templates/<int:template_id>/", NotificationTemplateDetailView.as_view(), name="notification-template-detail"),

    # Notification Logs
    path("logs/", NotificationLogListView.as_view(), name="notification-log-list"),

    # Notifications
    path("", NotificationListCreateView.as_view(), name="notification-list-create"),
    path("<int:notification_id>/", NotificationDetailView.as_view(), name="notification-detail"),
]
