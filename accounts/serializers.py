from rest_framework import serializers

from .models import Organization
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

        # Auto creates ROLE0001, ROLE0002...
        role = Role.objects.create(
            role_name="Admin",
            organization=organization
        )

        # Auto creates USER0001, USER0002...
        user = User(
            first_name="Admin",
            last_name=organization.org_name,
            email=organization.email,
            role=role
        )

        user.set_password(
            organization.password
        )

        user.save()

        return organization