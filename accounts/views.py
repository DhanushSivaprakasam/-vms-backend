from django.http import Http404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.exceptions import ValidationError

from .models import Role, User
from .serializers import RoleSerializer, UserSerializer
from organization.models import Organization


# ROLE LIST & CREATE
class RoleListCreateView(generics.ListCreateAPIView):

    serializer_class = RoleSerializer

    filter_backends = [
        SearchFilter,
        OrderingFilter
    ]

    search_fields = [
        "role_name",
        "role_code"
    ]

    ordering_fields = [
        "role_name",
        "created_at"
    ]

    def get_queryset(self):

        org_id = self.kwargs["org_id"]

        return Role.objects.filter(
            organization__org_id=org_id
        )

    def perform_create(self, serializer):

        org_id = self.kwargs["org_id"]

        try:
            organization = Organization.objects.get(
                org_id=org_id
            )
        except Organization.DoesNotExist:
            raise ValidationError(
                "Organization not found."
            )

        serializer.save(
            organization=organization
        )


# ROLE DETAIL
class RoleDetailView(
    generics.RetrieveUpdateDestroyAPIView
):

    serializer_class = RoleSerializer
    lookup_field = "role_id"

    def get_queryset(self):

        org_id = self.kwargs["org_id"]

        return Role.objects.filter(
            organization__org_id=org_id
        )

    def destroy(self, request, *args, **kwargs):
        
        try :
            instance = self.get_object()
        except Http404:
            return Response({
                "message": "No role found"
            },status=status.HTTP_404_NOT_FOUND)    

        self.perform_destroy(instance)

        return Response(
            {
                "message": "Role deleted successfully"
            },
            status=status.HTTP_200_OK
        )


# USER LIST & CREATE
class UserListCreateView(
    generics.ListCreateAPIView
):

    serializer_class = UserSerializer

    filter_backends = [
        SearchFilter,
        OrderingFilter
    ]

    search_fields = [
        "first_name",
        "last_name",
        "email",
        "employee_code"
    ]

    ordering_fields = [
        "first_name",
        "email",
        "created_at"
    ]

    def get_queryset(self):
        org_id = self.kwargs["org_id"]

        return User.objects.filter(
            organization__org_id=org_id,
            is_deleted= False
        )

    def perform_create(self, serializer):

        org_id = self.kwargs["org_id"]

        try:
            organization = Organization.objects.get(
                org_id=org_id
            )
        except Organization.DoesNotExist:
            raise ValidationError(
                "Organization not found."
            )

        role = serializer.validated_data.get(
            "role"
        )

        if not role:
            raise ValidationError(
                "Role is required."
            )

        if role.organization.org_id != org_id:
            raise ValidationError(
                "Selected role does not belong to this organization."
            )

        serializer.save(
            organization=organization
        )


# USER DETAIL
class UserDetailView(
    generics.RetrieveUpdateDestroyAPIView
):

    serializer_class = UserSerializer
    lookup_field = "user_id"

    def get_queryset(self):

        org_id = self.kwargs["org_id"]

        return User.objects.filter(
            organization__org_id=org_id,
            is_deleted = False  
        )

    def destroy(self, request, *args, **kwargs):
        try:
            user = self.get_object()
        except Http404:
            return Response(
                {"message": "No user found"},
                status=status.HTTP_404_NOT_FOUND
            )

        user.is_deleted = True
        user.save()

        return Response(
            {
                "message": "User deactivated successfully"
            },
            status=status.HTTP_200_OK
        )