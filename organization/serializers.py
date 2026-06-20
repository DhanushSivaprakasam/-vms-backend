from rest_framework import serializers
from .models import Organization , Department
from accounts.models import Role, User


class OrganizationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Organization
        fields = "__all__"
        read_only_fields = ("org_id",)

    def create(self, validated_data):

        organization = Organization.objects.create(
            **validated_data
        )

        role = Role.objects.create(
        role_name="Admin",
        role_code=f"ADMIN_{organization.org_code}",
        organization=organization
)

        user = User(
            first_name="Admin",
            last_name=organization.org_name,
            email=organization.email,
            role=role,
            organization=organization
        )

        user.set_password(
            organization.password
        )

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

        