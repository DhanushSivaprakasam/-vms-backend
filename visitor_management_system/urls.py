from django.urls import path

from organization.views import (
    OrganizationListCreateView,
    OrganizationDetailView,
)

urlpatterns = [

    path(
        "organizations/",
        OrganizationListCreateView.as_view()
    ),

    path(
        "organizations/<str:org_id>/",
        OrganizationDetailView.as_view()
    ),
]