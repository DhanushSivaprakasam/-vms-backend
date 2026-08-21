from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.permissions import AllowAny, IsAuthenticated

from django_filters.rest_framework import DjangoFilterBackend
from django.http import Http404
from django.shortcuts import get_object_or_404
from .models import Organization ,Department
from .serializers import OrganizationSerializer ,DepartmentSerializer
from rest_framework.permissions import AllowAny


class OrganizationListCreateView(generics.ListCreateAPIView):

    permission_classes = [AllowAny]
    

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
        print("CREATE API HIT")

        serializer = self.get_serializer(data=request.data)

        if not serializer.is_valid():
            print(serializer.errors)
            return Response(serializer.errors, status=400)
        
        print("SAVING...")

        self.perform_create(serializer)

        return Response(serializer.data, status=201)

    
class OrganizationDetailView(
    generics.RetrieveUpdateDestroyAPIView
):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer
    lookup_field = "org_id"

    def get_object(self):
        try:
            return Organization.objects.get(
                org_id=self.kwargs["org_id"]
            )
        except Organization.DoesNotExist:
            raise Http404

    def destroy(self, request, *args, **kwargs):

        try:
            instance = self.get_object()
        except Http404:
            return Response(
                {
                    "message": "No organization found"
                },
                status=status.HTTP_404_NOT_FOUND
            )

        self.perform_destroy(instance)

        return Response(
            {
                "message": "Organization deleted successfully"
            },
            status=status.HTTP_200_OK
        )



class DepartmentListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = DepartmentSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['department_name', 'department_code']
    ordering_fields = ['department_name', 'created_at']

    def get_queryset(self):
        return Department.objects.filter(org_id=self.kwargs["org_id"])

    def create(self, request, *args, **kwargs):
        organization = get_object_or_404(
            Organization,
            org_id=self.kwargs["org_id"]
        )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        serializer.save(org=organization)

        headers = self.get_success_headers(serializer.data)
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers,
        )


class DepartmentRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = DepartmentSerializer
    lookup_field = 'department_id'

    def get_queryset(self):
        return Department.objects.filter(org_id=self.kwargs["org_id"])

    def destroy(self, request, *args, **kwargs):
        ...