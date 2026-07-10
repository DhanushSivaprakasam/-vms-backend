from .serializers import VisitSerializer,AppointmentApprovalSerializer
from .models import Visitor,Appointment
from rest_framework import generics,status
from rest_framework.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.http import Http404
from django.db.models import Q
from rest_framework.views import APIView
from datetime import date, timedelta


from organization.models import Organization

from rest_framework.response import Response 

from visits.models import VisitRequest,VisitApproval
from django.db.models import Count
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import GenericAPIView
from rest_framework.views import APIView
from .services.visitor_service import VisitorService 
from .services.otp_services import OTPService

class VisitorListCreateView(generics.ListCreateAPIView):
    serializer_class = VisitSerializer

    def get_queryset(self):
        return Visitor.objects.filter(org_id=self.kwargs["org_id"])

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
            # created_by=request.user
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
    serializer_class = VisitSerializer  
    lookup_field ="visitor_id"
    def get_queryset(self):
        return Visitor.objects.filter(org_id=self.kwargs["org_id"])
   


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
    

# REPORTS FILTER

#report
class ReportSearchAPIView(APIView):

    @extend_schema(
        summary="Search Visitors",
        description="Search visitors by name, mobile, organization, or security permission.",
        parameters=[
            OpenApiParameter(
                name="search",
                description="Search by name, mobile, organization ID, or security permission",
                required=False,
                type=str,
            ),
        ],
        responses={200: VisitSerializer(many=True)},
    )

    def get(self, request):
        search = request.GET.get("search")

        queryset = Visitor.objects.all()

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(mobile=search) |
                Q(org_id=search) | 
                Q(security_permission__icontains=search) 
            )

        serializer = VisitSerializer(queryset, many=True)
        return Response(serializer.data)
    
class ReportTypeAPIView(APIView):
    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="reporttype",
                description="Filter by yearly,monthly,weekly & daily",
                required=False,
                location=OpenApiParameter.QUERY,
                type=str
            )
        ]
    )

    def get(self, request):
        report_type = request.GET.get("report_type")

        queryset = Visitor.objects.all()

        today = date.today()

        if report_type == "daily":
            queryset = queryset.filter(created_at__date=today)

        elif report_type == "weekly":
            queryset = queryset.filter(
                created_at__date__gte=today - timedelta(days=7)
            )

        elif report_type == "monthly":
            queryset = queryset.filter(
                created_at__month=today.month,
                created_at__year=today.year
            )

        elif report_type == "yearly":
            queryset = queryset.filter(
                created_at__year=today.year
            )

        serializer = VisitSerializer(queryset, many=True)
        return Response(serializer.data)

class DepartmentReportAPIView(APIView):
    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="department",
                description="Filter by department",
                required=False,
                location=OpenApiParameter.QUERY,
                type=str
            )
        ]
    )

    def get(self, request):
        department = request.GET.get("department")

        queryset = Visitor.objects.all()

        if department:
            queryset = queryset.filter(
                department__department_name__iexact=department
            )

        serializer = VisitSerializer(queryset, many=True)
        return Response(serializer.data)
    
class DateRangeReportAPIView(APIView):
    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="daterange",
                description="Filter by from & to,from only, to only",
                required=False,
                location=OpenApiParameter.QUERY,
                type=date
            )
        ]
    )

    def get(self, request):
        from_date = request.GET.get("from_date")
        to_date = request.GET.get("to_date")

        queryset = Visitor.objects.all()

        if from_date and to_date:
            queryset = queryset.filter(
                created_at__date__range=[from_date, to_date]
            )

        elif from_date:
            queryset = queryset.filter(
                created_at__date__gte=from_date
            )

        elif to_date:
            queryset = queryset.filter(
                created_at__date__lte=to_date
            )

        serializer = VisitSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class VisitorStatusAPIView(APIView):
    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="status",
                description="Filter by status",
                required=False,
                location=OpenApiParameter.QUERY,
                type=str
            )
        ]
    )

    def get(self, request):
        status_name = request.GET.get("status")

        if not status_name:
            return Response(
                {"error": "status query parameter is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        queryset = Visitor.objects.filter(approval_status__iexact=status_name)

        serializer = VisitSerializer(queryset, many=True)

        return Response(
            {
                "count": queryset.count(),
                "results": serializer.data
            },
            status=status.HTTP_200_OK
        )