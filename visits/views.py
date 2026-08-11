from rest_framework import generics, status
from rest_framework.response import Response

from .models import VisitRequest, VisitApproval
from visitors.models import Appointment
from .serializers import (
    VisitRequestSerializer,
    VisitApprovalSerializer,
)
from .services.visit_service import VisitService


# -------------------------------
# Create Visit Request
# -------------------------------

class VisitRequestCreateView(generics.CreateAPIView):
    queryset = VisitRequest.objects.all()
    serializer_class = VisitRequestSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        visit_request = VisitService.create_visit_request(
            serializer=serializer,
            created_by=request.user,
        )

        return Response(
            {
                "message": "Visit request created successfully.",
                "request_id": visit_request.request_id,
                "status": visit_request.status,
            },
            status=status.HTTP_201_CREATED,
        )


# -------------------------------
# List Visit Requests
# -------------------------------

class VisitRequestListView(generics.ListAPIView):
    queryset = VisitRequest.objects.all().order_by("-created_at")
    serializer_class = VisitRequestSerializer


# -------------------------------
# Create Visit Approval
# -------------------------------

class VisitApprovalCreateView(generics.CreateAPIView):
    queryset = Appointment.objects.all()
    serializer_class = VisitApprovalSerializer

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Service returns BOTH objects
        approval, appointment = VisitService.create_approval(
            serializer=serializer,
            approved_by=request.user,
)

        # Frontend only needs Appointment details
        return Response(
            {
                "message": f"Visit {appointment.status} successfully.",
                "appointment_id": appointment.appointment_id,
                "status": appointment.status,
                "remarks": appointment.remarks,
            },
            status=status.HTTP_200_OK,
        )


# -------------------------------
# List Visit Approvals
# -------------------------------

class VisitApprovalListView(generics.ListAPIView):
    queryset = VisitApproval.objects.all().order_by("-approved_at")
    serializer_class = VisitApprovalSerializer