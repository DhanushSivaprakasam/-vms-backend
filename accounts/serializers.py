from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Role, User
from .models import RolePermission


class RoleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Role
        fields = "__all__"
        read_only_fields = ("role_id",)


class UserSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=False
    )

    class Meta:
        model = User
        fields = "__all__"
        read_only_fields = ("user_id", "org_id")

    def create(self, validated_data):

        password = validated_data.pop("password")

        user = User(**validated_data)

        user.set_password(password)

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


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = "email"
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"] = serializers.CharField()
        del self.fields["username"]


# ROLE & PERMISSION

class RolePermissionSerializer(serializers.ModelSerializer):

    class Meta:
        model = RolePermission
        fields = [
            "id",
            "role",
            "dashboard",
            "visitors",
            "reports",
            "settings"
        ]