from django.urls import path

from organization.views import (
    OrganizationListCreateView,
    OrganizationDetailView,
    DepartmentListCreateAPIView,
    DepartmentRetrieveUpdateDestroyAPIView
    )
from accounts.views import(RoleListCreateView,RoleDetailView,UserListCreateView,UserDetailView)

urlpatterns = [

    path(
        "organizations/",
        OrganizationListCreateView.as_view()
    ),

    path(
        "organizations/<str:org_id>/",
        OrganizationDetailView.as_view()
    ),

    # ROLE
    path(
        "roles/<str:org_id>/",
        RoleListCreateView.as_view(),
        name="role-list-create"
    ),

    path(
        "roles/<str:org_id>/<str:role_id>/",
        RoleDetailView.as_view(),
        name="role-detail"
    ),

    # USER
    path(
        "users/<str:org_id>/",
        UserListCreateView.as_view(),
        name="user-list-create"
    ),

    path(
        "users/<str:org_id>/<str:user_id>/",
        UserDetailView.as_view(),
        name="user-detail"
    ),

    #Department

    path(
        "department/",
        DepartmentListCreateAPIView.as_view(),
        name="department-create"
    ),

    path(
        "department/<str:department_id>/",
        DepartmentRetrieveUpdateDestroyAPIView.as_view(),
        name="department-detail"
    ),


]
