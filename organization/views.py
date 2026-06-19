from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter

from django_filters.rest_framework import DjangoFilterBackend
from django.http import Http404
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
        "email",
        "phone"
    ]

    ordering_fields = [
        "org_name",
        "created_at"
    ]
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)

        if not serializer.is_valid():
            print(serializer.errors)
            return Response(serializer.errors, status=400)

        self.perform_create(serializer)

        return Response(serializer.data, status=201)

class OrganizationDetailView(
    generics.RetrieveUpdateDestroyAPIView
):

    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer
    lookup_field = "org_id"


    def get_object(self):

        try :
            organization = Organization.objects.get(
                org_id= self.kwargs['org_id']
            )
        except organization.DoesNotExist:
            return Response(
                {
                    "message":"Organization with the given ID does not exist."
                },status = status.HTTP_404_NOT_FOUND
            )    

    def destroy(self, request, *args, **kwargs):
        
        try :
            instance = self.get_object()
        except Http404:
            return Response({
                "message": "No organization Found"
            }, status= status.HTTP_404_NOT_FOUND)    

        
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
    filterset_fields = ['is_active']
    search_fields = ['department_name', 'department_code']
    ordering_fields = ['department_name', 'created_at']


class DepartmentRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    lookup_field = 'department_id'

    def destroy(self, request, *args, **kwargs):
        department = self.get_object()

        if department.is_active == "False":
            return Response(
                {"message": "No department found"},
                status=status.HTTP_404_NOT_FOUND
            )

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
