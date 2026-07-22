# from django.http import Http404
# from rest_framework import generics, status
# from rest_framework.response import Response
# from rest_framework.filters import SearchFilter, OrderingFilter
# from rest_framework.exceptions import ValidationError
# from rest_framework_simplejwt.views import TokenObtainPairView
# from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
# from rest_framework_simplejwt.tokens import RefreshToken

# from django.contrib.auth import authenticate
# from rest_framework import serializers
# from django.utils import timezone
# from datetime import timedelta
# from rest_framework.permissions import IsAuthenticated
# from rest_framework.views import APIView
# from rest_framework_simplejwt.tokens import RefreshToken
# from rest_framework.permissions import BasePermission
# from .permissions import IsAdminRole
# from .utils import generate_otp, save_otp, verify_otp, send_otp_email

# from .models import Role, User
# from .serializers import RoleSerializer, UserSerializer
# from organization.models import Organization
# from rest_framework import generics
# from rest_framework.permissions import IsAuthenticated

# from .models import Permission
# from .serializers import PermissionSerializer


# # ROLE LIST & CREATE
# class RoleListCreateView(generics.ListCreateAPIView):

#     serializer_class = RoleSerializer

#     filter_backends = [
#         SearchFilter,
#         OrderingFilter
#     ]

#     search_fields = [
#         "role_name"
#     ]

#     ordering_fields = [
#         "role_name",
#         "created_at"
#     ]

#     def get_queryset(self):

#         org_id = self.kwargs["org_id"]

#         return Role.objects.filter(
#             org_id__org_id=org_id
#         )

#     def perform_create(self, serializer):

#         org_id = self.kwargs["org_id"]

#         try:
#             organization = Organization.objects.get(
#                 org_id=org_id
#             )
#         except Organization.DoesNotExist:
#             raise ValidationError(
#                 "Organization not found."
#             )

#         serializer.save(
#             org_id=organization
#         )


# # ROLE DETAIL
# class RoleDetailView(
#     generics.RetrieveUpdateDestroyAPIView
# ):

#     serializer_class = RoleSerializer
#     lookup_field = "role_id"

#     def get_queryset(self):

#         org_id = self.kwargs["org_id"]

#         return Role.objects.filter(
#             org_id__org_id=org_id
#         )

#     def destroy(self, request, *args, **kwargs):
        
#         try :
#             instance = self.get_object()
#         except Http404:
#             return Response({
#                 "message": "No role found"
#             },status=status.HTTP_404_NOT_FOUND)    

#         self.perform_destroy(instance)

#         return Response(
#             {
#                 "message": "Role deleted successfully"
#             },
#             status=status.HTTP_200_OK
#         )


# # USER LIST & CREATE
# class UserListCreateView(
#     generics.ListCreateAPIView
# ):
#     permission_classes = [
#         IsAuthenticated,
#         IsAdminRole
#     ]


#     serializer_class = UserSerializer

#     filter_backends = [
#         SearchFilter,          
#         OrderingFilter
#     ]

#     search_fields = [
#         "first_name",
#         "last_name",
#         "email",
        
#     ]

#     ordering_fields = [
#         "first_name",
#         "email",
#         "created_at"
#     ]

#     def get_queryset(self):
#         org_id = self.kwargs["org_id"]

#         return User.objects.filter(
#             org_id__org_id=org_id,
#             is_active = True
#         )

#     def perform_create(self, serializer):

#         org_id = self.kwargs["org_id"]

#         try:
#             organization = Organization.objects.get(
#                 org_id=org_id
#             )
#         except Organization.DoesNotExist:
#             raise ValidationError(
#                 "Organization not found."
#             )

#         role = serializer.validated_data.get(
#             "role"
#         )

#         if not role:
#             raise ValidationError(
#                 "Role is required."
#             )

#         if str(role.org_id_id )!= org_id:
#             raise ValidationError(
#                 "Selected role does not belong to this organization."
#             )

#         serializer.save(
#             org_id=organization
#         )


# # USER DETAIL
# class UserDetailView(
#     generics.RetrieveUpdateDestroyAPIView
# ):

#     serializer_class = UserSerializer
#     lookup_field = "user_id"

#     def get_queryset(self):

#         org_id = self.kwargs["org_id"]

#         return User.objects.filter(
#             org_id__org_id=org_id,
#             is_active = True  
#         )

#     def destroy(self, request, *args, **kwargs):
#         try:
#             user = self.get_object()
#         except Http404:
#             return Response(
#                 {"message": "No user found"},
#                 status=status.HTTP_404_NOT_FOUND
#             )

#         user.is_active = False
#         user.save()

#         return Response(
#         {
#             "message": "User deactivated successfully"
#         },
#         status=status.HTTP_200_OK
#     )
        
# class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):

#     @classmethod
#     def get_token(cls, user):
#         token = super().get_token(user)

#         token["email"] = user.email
#         token["user_id"] = user.user_id
#         token["org_id"] = user.org_id.org_id 

#         return token

#     username_field = "email"
    
    
#     def validate(self, attrs):

#         email = attrs.get("email")
#         password = attrs.get("password")

#         try:
#             user = User.objects.get(email=email)
#         except User.DoesNotExist:
#             raise serializers.ValidationError(
#                 {"email": "Invalid email address"}
#             )

#         # account locked check
#         if user.locked_until and user.locked_until > timezone.now():
#             raise serializers.ValidationError(
#                 {
#                     "detail":
#                     "Account locked. Try again after 5 minutes."
#                 }
#             )

#         # wrong password
#         if not user.check_password(password):

#             user.failed_login_attempts += 1

#             if user.failed_login_attempts >= 5:
#                 user.locked_until = timezone.now() + timedelta(minutes=5)
#                 user.failed_login_attempts = 0

#                 user.save()

#                 raise serializers.ValidationError(
#                     {
#                         "detail":
#                         "Account locked for 5 minutes due to multiple failed login attempts."
#                     }
#                 )

#             user.save()

#             raise serializers.ValidationError(
#                 {
#                     "password":
#                     f"Invalid password. Attempt {user.failed_login_attempts}/5"
#                 }
#             )

#         # success login
#         user.failed_login_attempts = 0
#         user.locked_until = None
#         user.save()

#         data = super().validate(attrs)

#         data["user_id"] = user.user_id
#         data["email"] = user.email
#         data["org_id"] = user.org_id.org_id
#         data["role"] = user.role.role_name
#         permission = getattr(user.role, "permission", None)
#         if permission:
#             data["permissions"] = {
#                 "dashboard": permission.dashboard,
#                 "visitors": permission.visitors,
#                 "users": permission.users,
#                 "reports": permission.reports,
#                 "settings": permission.settings,
#             }
#         else:
#             data["permissions"] = {}

#         return data
    


# class LoginView(TokenObtainPairView):
#     serializer_class = EmailTokenObtainPairSerializer
    
    
# class UnlockUserView(APIView):

#     permission_classes = [IsAuthenticated]

#     def post(self, request, user_id):

#         try:
#             user = User.objects.get(user_id=user_id)

#         except User.DoesNotExist:

#             return Response(
#                 {
#                     "error": "User not found"
#                 },
#                 status=status.HTTP_404_NOT_FOUND
#             )

#         user.failed_login_attempts = 0
#         user.locked_until = None
#         user.save()

#         return Response(
#             {
#                 "message": "User unlocked successfully"
#             },
#             status=status.HTTP_200_OK
#         )

# class ChangePasswordView(APIView):

#     permission_classes = [IsAuthenticated]

#     def post(self, request):

#         user = request.user

#         current_password = request.data.get("current_password")
#         new_password = request.data.get("new_password")

#         if not user.check_password(current_password):
#             return Response(
#                 {"error": "current password is incorrect"},
#                 status=400
#             )

#         user.set_password(new_password)
#         user.save()

#         return Response(
#             {"message": "Password changed successfully"},
#             status=200
#         )        


# class ForgotPasswordView(APIView):

#     def post(self, request):

#         email = request.data.get("email")

#         try:
#             user = User.objects.get(email=email)
#         except User.DoesNotExist:
#             return Response(
#                 {"error": "Email not found"},
#                 status=status.HTTP_404_NOT_FOUND
#             )

#         otp = generate_otp()
#         save_otp(email, otp)
#         send_otp_email(user.email, otp)  # ← DB la irukka user email ku போகும்

#         return Response(
#             {"message": "OTP sent to your registered email."},
#             status=status.HTTP_200_OK
#         )
        
        
# class ResetPasswordView(APIView):

#     def post(self, request):

#         email = request.data.get("email")
#         otp = request.data.get("otp")
#         new_password = request.data.get("new_password")
#         confirm_password = request.data.get("confirm_password")

#         if not email or not otp or not new_password or not confirm_password:
#             return Response(
#                 {"error": "email, otp, new_password and confirm_password are required"},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         if new_password != confirm_password:
#             return Response(
#                 {"error": "Passwords do not match"},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         if not verify_otp(email, otp):
#             return Response(
#                 {"error": "Invalid or expired OTP"},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         try:
#             user = User.objects.get(email=email)
#         except User.DoesNotExist:
#             return Response(
#                 {"error": "Email not found"},
#                 status=status.HTTP_404_NOT_FOUND
#             )

#         user.set_password(new_password)
#         user.save()

#         return Response(
#             {"message": "Password reset successful"},
#             status=status.HTTP_200_OK
#         )
     
            
                               
# class LogoutView(APIView):

#     permission_classes = [IsAuthenticated]

#     def post(self, request):

#         try:
#             refresh_token = request.data["refresh"]

#             token = RefreshToken(refresh_token)

#             token.blacklist()

#             return Response(
#                 {
#                     "message": "Logout successful"
#                 },
#                 status=200
#             )

#         except Exception:
#             return Response(
#                 {
#                     "error": "Invalid token"
#                 },
#                 status=400
#             )


# # Roles&permission

# class PermissionListCreateView(
#     generics.ListCreateAPIView
# ):

#     queryset = Permission.objects.all()
#     serializer_class = PermissionSerializer
#     permission_classes = [IsAuthenticated]


# class PermissionDetailView(
#     generics.RetrieveUpdateDestroyAPIView
# ):

#     queryset = Permission.objects.all()
#     serializer_class = PermissionSerializer
#     lookup_field = "permission_id"
#     permission_classes = [IsAuthenticated]

# class RolePermissionView(generics.RetrieveUpdateAPIView):

#     serializer_class = PermissionSerializer
#     permission_classes = [IsAuthenticated]

#     def get_object(self):

#         org_id = self.kwargs["org_id"]
#         role_id = self.kwargs["role_id"]

#         try:
#             role = Role.objects.get(
#                 role_id=role_id,
#                 org_id__org_id=org_id
#             )
#         except Role.DoesNotExist:
#             raise Http404

#         permission, created = Permission.objects.get_or_create(
#             role=role,
#             defaults={
#                 "dashboard": True,
#                 "users": True,
#                 "visitors": True,
#                 "reports": True,
#                 "settings": False,
#             }
#         )

#         return permission


from django.http import Http404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.exceptions import ValidationError
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from django.contrib.auth import authenticate
from rest_framework import serializers
from django.utils import timezone
from datetime import timedelta
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import BasePermission
from .permissions import IsAdminRole
from .utils import generate_otp, save_otp, verify_otp, send_otp_email

from .models import Role, User
from .serializers import RoleSerializer, UserSerializer
from organization.models import Organization
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Permission
from .serializers import PermissionSerializer


class PermissionListCreateView(
    generics.ListCreateAPIView
):

    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthenticated]


class PermissionDetailView(
    generics.RetrieveUpdateDestroyAPIView
):

    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    lookup_field = "permission_id"
    permission_classes = [IsAuthenticated]


# GET / PATCH permissions for a specific role (used by Settings -> Roles & Permissions)
class RolePermissionView(generics.RetrieveUpdateAPIView):

    serializer_class = PermissionSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):

        org_id = self.kwargs["org_id"]
        role_id = self.kwargs["role_id"]

        try:
            role = Role.objects.get(
                role_id=role_id,
                org_id__org_id=org_id
            )
        except Role.DoesNotExist:
            raise Http404("Role not found.")

        # role ku already permission row irundha adha kudukurom,
        # illana default values vachi puthusa create pannurom
        permission, created = Permission.objects.get_or_create(
            role=role,
            defaults={
                "dashboard": True,
                "users": True,
                "visitors": True,
                "reports": True,
                "settings": False,
            }
        )

        return permission


# ROLE LIST & CREATE
class RoleListCreateView(generics.ListCreateAPIView):

    serializer_class = RoleSerializer

    filter_backends = [
        SearchFilter,
        OrderingFilter
    ]

    search_fields = [
        "role_name"
    ]

    ordering_fields = [
        "role_name",
        "created_at"
    ]

    def get_queryset(self):

        org_id = self.kwargs["org_id"]

        return Role.objects.filter(
            org_id__org_id=org_id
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
            org_id=organization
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
            org_id__org_id=org_id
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
        
    ]

    ordering_fields = [
        "first_name",
        "email",
        "created_at"
    ]

    def get_queryset(self):
        org_id = self.kwargs["org_id"]

        return User.objects.filter(
            org_id__org_id=org_id,
            is_active = True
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

        if str(role.org_id_id )!= org_id:
            raise ValidationError(
                "Selected role does not belong to this organization."
            )

        serializer.save(
            org_id=organization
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
            org_id__org_id=org_id,
            is_active = True  
        )

    def destroy(self, request, *args, **kwargs):
        try:
            user = self.get_object()
        except Http404:
            return Response(
                {"message": "No user found"},
                status=status.HTTP_404_NOT_FOUND
            )

        user.is_active = False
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
        token["org_id"] = user.org_id.org_id 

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
        data["org_id"] = user.org_id.org_id
        data["role"] = user.role.role_name

        permission, created = Permission.objects.get_or_create(
            role=user.role,
            defaults={
                "dashboard": True,
                "visitors": True,
                "users": True,
                "reports": True,
                "settings": True,
            }
        )

        data["permissions"] = {
            "dashboard": permission.dashboard,
            "visitors": permission.visitors,
            "users": permission.users,
            "reports": permission.reports,
            "settings": permission.settings,
        }

        return data


class LoginView(TokenObtainPairView):
    serializer_class = EmailTokenObtainPairSerializer
    
    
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

        current_password = request.data.get("current_password")
        new_password = request.data.get("new_password")

        if not user.check_password(current_password):
            return Response(
                {"error": "current password is incorrect"},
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
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {"error": "Email not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        otp = generate_otp()
        save_otp(email, otp)
        send_otp_email(user.email, otp)  # ← DB la irukka user email ku போகும்

        return Response(
            {"message": "OTP sent to your registered email."},
            status=status.HTTP_200_OK
        )
        
        
class ResetPasswordView(APIView):

    def post(self, request):

        email = request.data.get("email")
        otp = request.data.get("otp")
        new_password = request.data.get("new_password")
        confirm_password = request.data.get("confirm_password")

        if not email or not otp or not new_password or not confirm_password:
            return Response(
                {"error": "email, otp, new_password and confirm_password are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_password != confirm_password:
            return Response(
                {"error": "Passwords do not match"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not verify_otp(email, otp):
            return Response(
                {"error": "Invalid or expired OTP"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {"error": "Email not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        user.set_password(new_password)
        user.save()

        return Response(
            {"message": "Password reset successful"},
            status=status.HTTP_200_OK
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
