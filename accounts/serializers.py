from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Role, User, Permission

class PermissionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Permission
        fields = "__all__"


class RoleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Role
        fields = "__all__"
        read_only_fields = ("role_id",)


class UserSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
        allow_null=True
    )

    class Meta:
        model = User
        fields = "__all__"
        read_only_fields = ("user_id", "org_id")

    def create(self, validated_data):

        password = validated_data.pop("password", None)

        user = User(**validated_data)

        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()

        user.save()

        return user

    def update(self, instance, validated_data):

        password = validated_data.pop(
            "password",
            None
        )

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if password:
            instance.set_password(password)

        instance.save()

        return instance

# LOGIN
class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = "email"
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"] = serializers.CharField()
        del self.fields["username"]


# PERMISSION MODEL


# from .models import Permission


# class PermissionSerializer(serializers.ModelSerializer):

#     class Meta:
#         model = Permission
#         fields = [
#             "permission_id",
#             "role",
#             "dashboard",
#             "visitors",
#             "reports",
#             "settings"
#         ]
