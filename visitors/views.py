from .serializers import VisitSerializer,AppointmentApprovalSerializer
from .models import Visitor,Appointment
from rest_framework import generics,status
from rest_framework.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.http import Http404


from organization.models import Organization

from rest_framework.response import Response 

from visits.models import VisitRequest,VisitApproval
from django.db.models import Count
from rest_framework.generics import GenericAPIView
from rest_framework.views import APIView
from .services.visitor_service import VisitorService 
from .services.otp_services import OTPService

class VisitorListCreateView(generics.ListCreateAPIView):
    queryset = Visitor.objects.all()
    serializer_class = VisitSerializer
    

    def create(self, request, *args, **kwargs):
    
        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        organization = get_object_or_404(
            Organization,
            org_id=self.kwargs["org_id"]
        )

        visitor, appointment = VisitorService.create_visitor(
            serializer=serializer,
            organization=organization,
            created_by=request.user
        )

        response = {
            "message": "Visitor created successfully.",
            "visitor_id": visitor.visitor_id,
            "registration_type": visitor.registration_type,
        }

        if appointment:
            response["appointment_id"] = appointment.appointment_id

        return Response(
            response,
            status=status.HTTP_201_CREATED
        )



class VisitorRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Visitor.objects.all()
    serializer_class = VisitSerializer  
    lookup_field ="visitor_id"


    def get_queryset(self):
        return Visitor.objects.filter( 
             org_id=self.kwargs["org_id"],
             is_active=True 
        )

    def destroy(self,request,*args,**kwargs):
        try:
            visitor  = self.get_object()
        except Http404:
            return Response(
                {
                    "message": "visitor not found"
                },status = status.HTTP_404_NOT_FOUND
            )

        if visitor.approval_status == "approved":
            raise  ValidationError("cannot delete approved visitor")
        visitor.is_active = False 
        visitor.save()

        return Response({
            "msg":"Visitor deleted successfully"
        }, status = 200
        )





class AppointmentApprovalAPIView(APIView):

    def patch(self, request, appointment_id, action):

        action = action.lower()

        if action not in ["approved", "rejected"]:
            return Response(
                {
                    "error": "Status must be either 'approved' or 'rejected'."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        appointment = get_object_or_404(
            Appointment,
            appointment_id=appointment_id
        )

        VisitorService.approve_or_reject(
            appointment=appointment,
            status=action
        )

      

        return Response(
            {
                "message": f"Appointment {action} successfully."
            },
            status=status.HTTP_200_OK
        )
    


class CheckInAPIView(APIView):
    def patch(self, request,org_id, visitor_id):
        approval_code = request.data.get("approval_code")

        if not approval_code:
            return Response(
                {
                    "message": "approval code is required"
                }, status= status.HTTP_400_BAD_REQUEST
            )

        visitor = get_object_or_404(
            Visitor,
            visitor_id=visitor_id,
            org_id=org_id
        )

        VisitorService.allow_visitor_inside(visitor,approval_code)
        
        return Response(
            {
                "message": f"visitor {visitor.visitor_id} Successfully checkedin "
            },
            status= status.HTTP_201_CREATED
        )



class CheckOutAPIView(APIView):

    def patch(self, request, org_id, visitor_id):

        visitor = get_object_or_404(
            Visitor,
            visitor_id=visitor_id,
            org_id=org_id
        )

        visitor = VisitorService.checkout_visitor(visitor)

        return Response(
            {
                "message": f"Visitor {visitor.visitor_id} successfully checked out."
            },
            status=status.HTTP_200_OK
        )
class TotalVisitorsView(APIView):
    def get(self, request):
        try :
            vister = Visitor.objects.all()
            totalVisitors = 0
            totalReject = 0
            for i in vister :
                if i.approval_status == 'approved' :
                    totalVisitors += 1
                elif i.approval_status == 'pending' :
                    totalReject += 1
            return Response({
                "totalVisitors": totalVisitors,
                "totalReject": totalReject
                })
        except Exception as e:
            raise ValidationError({"message": str(e)})

class TotalAppointmentsView(APIView):
    def get(self, request):
        return Response({'total_appointments': VisitRequest.objects.count()})


class CompletedVisitsView(APIView):
    def get(self, request):
        completed = VisitApproval.objects.filter(status='APPROVED').count()
        return Response({'completed_visits': completed})


class MostVisitedUserView(APIView):
    def get(self, request):
        result = (
            Visitor.objects
            .values('host', 'host__first_name', 'host__last_name')
            .annotate(total_visits=Count('visitor_id'))
            .order_by('-total_visits')
            .first()
        )
        return Response(result)


class LeastVisitedUserView(APIView):
    def get(self, request):
        result = (
            Visitor.objects
            .values('host', 'host__first_name', 'host__last_name')
            .annotate(total_visits=Count('visitor_id'))
            .order_by('total_visits')
            .first()
        )
        return Response(result)


class TotalUsersVisitedView(APIView):
    def get(self, request):
        total = Visitor.objects.values('host').distinct().count()
        return Response({'total_users_visited': total})