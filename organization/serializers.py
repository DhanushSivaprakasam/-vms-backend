from rest_framework import serializers

import organization
from .models import Organization , Department
from accounts.models import Role, User
from django.db import transaction

class OrganizationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Organization
        fields = "__all__"
        read_only_fields = ("org_id",)


    @transaction.atomic
    def create(self, validated_data):
        print("INSIDE SERIALIZER CREATE")
        organization = Organization.objects.create(
            **validated_data
        )

        role = Role.objects.create(
        role_name="Admin",
        org_id =organization
)


        user = User(
            first_name="Admin",
            last_name=organization.org_name,
            email=organization.email,
            mobile_number=organization.phone, 
            role=role,
            org_id=organization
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

        