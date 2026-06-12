from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter

from django_filters.rest_framework import DjangoFilterBackend

from .models import Organization ,Department
from .serializers import OrganizationSerializer ,DepartmentSerializer


class OrganizationListCreateView(generics.ListCreateAPIView):

    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer

    filter_backends = [
        SearchFilter,
        OrderingFilter
    ]

    search_fields = [
        "org_name",
        "org_code",
        "email",
        "phone"
    ]

    ordering_fields = [
        "org_name",
        "org_code",
        "created_at"
    ]


class OrganizationDetailView(
    generics.RetrieveUpdateDestroyAPIView
):

    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer
    lookup_field = "org_id"

    def destroy(self, request, *args, **kwargs):

        instance = self.get_object()
        self.perform_destroy(instance)

        return Response(
            {
                "message": "Organization deleted successfully"
            },
            status=status.HTTP_200_OK
        )




class DepartmentListCreateAPIView(generics.ListCreateAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status']
    search_fields = ['department_name', 'department_code']
    ordering_fields = ['department_name', 'created_at']


class DepartmentRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    lookup_field = 'department_id'

    def destroy(self, request, *args, **kwargs):
        department = self.get_object()

        if department.users.exists():
            return Response(
                {
                    "message": "Cannot delete department; users are assigned to this department."
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        department.status = 'INACTIVE'
        department.save()
        return Response(
            {
                "message": "Department deactivated successfully."
            },
            status=status.HTTP_200_OK
        )
