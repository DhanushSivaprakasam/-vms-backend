from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Organization
from .serializers import OrganizationSerializer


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