from rest_framework import serializers
from .models import Organization, Department
from accounts.models import Role, User
from django.db import transaction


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

        