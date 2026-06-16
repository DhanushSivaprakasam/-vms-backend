from django.http import Http404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from django.contrib.auth import authenticate
from rest_framework import serializers
from django.utils import timezone
from datetime import timedelta
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import BasePermission
from .permissions import IsAdminRole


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
    permission_classes = [
        IsAuthenticated,
        IsAdminRole
    ]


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
        
class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        token["email"] = user.email
        token["user_id"] = user.user_id

        return token

    username_field = "email"

    def validate(self, attrs):

        email = attrs.get("email")
        password = attrs.get("password")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError(
                {"email": "Invalid email address"}
            )

        # account locked check
        if user.locked_until and user.locked_until > timezone.now():
            raise serializers.ValidationError(
                {
                    "detail":
                    "Account locked. Try again after 5 minutes."
                }
            )

        # wrong password
        if not user.check_password(password):

            user.failed_login_attempts += 1

            if user.failed_login_attempts >= 5:
                user.locked_until = timezone.now() + timedelta(minutes=5)
                user.failed_login_attempts = 0

                user.save()

                raise serializers.ValidationError(
                    {
                        "detail":
                        "Account locked for 5 minutes due to multiple failed login attempts."
                    }
                )

            user.save()

            raise serializers.ValidationError(
                {
                    "password":
                    f"Invalid password. Attempt {user.failed_login_attempts}/5"
                }
            )

        # success login
        user.failed_login_attempts = 0
        user.locked_until = None
        user.save()

        data = super().validate(attrs)

        data["user_id"] = user.user_id
        data["email"] = user.email

        return data


class LoginView(TokenObtainPairView):
    serializer_class = EmailTokenObtainPairSerializer
    
    # def validate(self, attrs):

    #     email = attrs.get("email")
    #     password = attrs.get("password")

    #     try:
    #         user = User.objects.get(email=email)
    #     except User.DoesNotExist:
    #         raise serializers.ValidationError(
    #             {"email": "Invalid email address"}
    #         )

    #     # Account locked check
    #     if user.locked_until and user.locked_until > timezone.now():
    #         raise serializers.ValidationError(
    #             {
    #                 "detail":
    #                 f"Account locked. Try again after {user.locked_until}"
    #             }
    #         )

    #     # Wrong password
    #     if not user.check_password(password):

    #         user.failed_login_attempts += 1

    #         if user.failed_login_attempts >= 5:
    #             user.locked_until = (
    #                 timezone.now() + timedelta(minutes=5)
    #             )

    #             user.failed_login_attempts = 0

    #             user.save()

    #             raise serializers.ValidationError(
    #                 {
    #                     "detail":
    #                     "Account locked for 5 minutes due to multiple failed login attempts."
    #                 }
    #             )

    #         user.save()

    #         raise serializers.ValidationError(
    #             {
    #                 "password":
    #                 f"Invalid password. Attempt {user.failed_login_attempts}/5"
    #             }
    #         )

    #     # Successful login
    #     user.failed_login_attempts = 0
    #     user.locked_until = None
    #     user.save()

    #     data = super().validate(attrs)

    #     data["user_id"] = user.user_id
    #     data["email"] = user.email

    #     return data

class UnlockUserView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):

        try:
            user = User.objects.get(user_id=user_id)

        except User.DoesNotExist:

            return Response(
                {
                    "error": "User not found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        user.failed_login_attempts = 0
        user.locked_until = None
        user.save()

        return Response(
            {
                "message": "User unlocked successfully"
            },
            status=status.HTTP_200_OK
        )

class ChangePasswordView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        user = request.user

        old_password = request.data.get("old_password")
        new_password = request.data.get("new_password")

        if not user.check_password(old_password):
            return Response(
                {"error": "Old password is incorrect"},
                status=400
            )

        user.set_password(new_password)
        user.save()

        return Response(
            {"message": "Password changed successfully"},
            status=200
        )        


class ForgotPasswordView(APIView):

    def post(self, request):

        email = request.data.get("email")

        try:
            User.objects.get(email=email)

            return Response(
                {
                    "message": "Password reset request accepted"
                },
                status=200
            )

        except User.DoesNotExist:

            return Response(
                {
                    "error": "Email not found"
                },
                status=404
            )


class ResetPasswordView(APIView):

    def post(self, request):

        email = request.data.get("email")
        new_password = request.data.get("new_password")

        try:
            user = User.objects.get(email=email)

            user.set_password(new_password)
            user.save()

            return Response(
                {
                    "message": "Password reset successful"
                },
                status=200
            )

        except User.DoesNotExist:

            return Response(
                {
                    "error": "Email not found"
                },
                status=404
            )
     
            
                               
class LogoutView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        try:
            refresh_token = request.data["refresh"]

            token = RefreshToken(refresh_token)

            token.blacklist()

            return Response(
                {
                    "message": "Logout successful"
                },
                status=200
            )

        except Exception:
            return Response(
                {
                    "error": "Invalid token"
                },
                status=400
            )
