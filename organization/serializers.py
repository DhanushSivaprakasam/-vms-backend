from rest_framework import serializers

import re

import organization
from .models import Organization , Department
from accounts.models import Role, User
from django.db import transaction




def validate_password_strength(password):
    if len(password) < 8:
        raise serializers.ValidationError(
            "Password must be at least 8 characters long."
        )

    if not re.search(r"[A-Z]", password):
        raise serializers.ValidationError(
            "Password must contain at least one uppercase letter."
        )

    if not re.search(r"[a-z]", password):
        raise serializers.ValidationError(
            "Password must contain at least one lowercase letter."
        )

    if not re.search(r"\d", password):
        raise serializers.ValidationError(
            "Password must contain at least one number."
        )

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        raise serializers.ValidationError(
            "Password must contain at least one special character."
        )

class OrganizationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Organization
        fields = "__all__"
        read_only_fields = ("org_id",)

    def validate(self, data):

        if data.get("password") != data.get("confirm_password"):
            raise serializers.ValidationError({
                "confirm_password": "Passwords do not match."
            })

        return data

    @transaction.atomic
    def create(self, validated_data):

        validated_data.pop("confirm_password", None)

        organization = Organization.objects.create(
            **validated_data
        )

        role = Role.objects.create(
            role_name="Admin",
            org_id=organization
        )

        user = User(
            first_name="Admin",
            last_name=organization.org_name,
            email=organization.email,
            mobile_number=organization.phone, 
            role=role,
            org_id=organization
        )

        user.set_password(organization.password)
        user.save()

        return organization
class DepartmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Department
        fields = "__all__"     
        read_only_fields = (
            "department_id", 
            "created_at", 
            "updated_at"
        )   

        