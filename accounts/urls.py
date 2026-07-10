from django.urls import path
from .views import LoginView,UnlockUserView,ChangePasswordView,ForgotPasswordView,ResetPasswordView
from .views import LogoutView ,RolePermissionView

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("users/forgot-password/",ForgotPasswordView.as_view(),name="forgot-password"),
    path("users/reset-password/",ResetPasswordView.as_view(),name="reset-password"),
    path("users/change-password/",ChangePasswordView.as_view(),name="change-password"),
    path("users/unlock/<str:user_id>/",UnlockUserView.as_view(),name="unlock-user"),
    path("users/logout/",LogoutView.as_view(),name="logout"),
    path("role-permissions/",RolePermissionView.as_view()),
]   
    


