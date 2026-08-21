from .serializers import VisitSerializer,AppointmentApprovalSerializer, QRScanSerializer
from .models import Visitor,Appointment
from rest_framework import generics,status
from rest_framework.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.http import Http404
from django.db.models import Q
from rest_framework.views import APIView
from datetime import timedelta
from django.utils import timezone


from organization.models import Organization
from rest_framework.response import Response 

from visits.models import VisitRequest,VisitApproval

from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import GenericAPIView
# from rest_framework.views import APIView
from .services.visitor_service import VisitorService 
from .services.otp_services import OTPService





# from rest_framework.views import APIView
from rest_framework.response import Response

from django.db.models.functions import (
    TruncDate,
    TruncWeek,
    TruncMonth,
    TruncYear,
    TruncHour,
    ExtractMonth
)
from django.utils import timezone
from datetime import date,datetime, timedelta, time
import calendar
from .models import Visitor,Appointment


from django.db.models import Count
from rest_framework import status

from visits.models import VisitRequest   # Change according to your app name



from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from visitors.models import Visitor

# //QR Scanner


def _is_admin_user(user):
    """
    True for admin-level users (Permission.settings flag) who should see
    every visitor in the org. Everyone else (a regular host) should only
    see/count visitors they are personally hosting.
    """
    return bool(
        user
        and getattr(user, "is_authenticated", False)
        and getattr(user, "role", None)
        and getattr(user.role, "permission", None)
        and user.role.permission.settings
    )


def _scope_visitors_to_user(queryset, user):
    """
    Restricts a Visitor queryset to the requesting user's own hosted
    visitors, unless they're an admin (who sees everything).
    """
    if _is_admin_user(user):
        return queryset
    return queryset.filter(host=user)

class QRScannerAPIView(APIView):

    def post(self, request):

        qr_code = request.data.get("qr_code")

        if not qr_code:
            return Response(
                {
                    "message": "QR Code is required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:

            visitor = Visitor.objects.get(
                approval_code=qr_code
            )


            # ==========================
            # CHECK-IN
            # ==========================
            if not visitor.check_in:

                visitor = VisitorService.allow_visitor_inside(
                    visitor,
                    qr_code
                )

                appointment = Appointment.objects.filter(
                    visitor_id=visitor
                ).first()

                if appointment:
                    appointment.status = "in_progress"
                    appointment.save(
                        update_fields=["status"]
                    )


                return Response(
                    {
                        "action": "checkin",
                        "visitor_id": visitor.visitor_id,
                        "visitor_name": visitor.name,
                        "check_in": visitor.check_in,
                        "status": "in_progress"
                    },
                    status=status.HTTP_200_OK
                )


            # ==========================
            # CHECK-OUT
            # ==========================
            elif visitor.check_in and not visitor.check_out:


                elapsed_time = (
                    timezone.now() - visitor.check_in
                )


                # Wait 10 seconds before checkout
                if elapsed_time < timedelta(seconds=10):

                    remaining = 10 - int(
                        elapsed_time.total_seconds()
                    )

                    return Response(
                        {
                            "message": f"Please wait {remaining} seconds before checkout."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )


                visitor = VisitorService.checkout_visitor(
                    visitor
                )


                appointment = Appointment.objects.filter(
                    visitor_id=visitor
                ).first()


                if appointment:
                    appointment.status = "closed"
                    appointment.save(
                        update_fields=["status"]
                    )


                return Response(
                    {
                        "action": "checkout",
                        "visitor_id": visitor.visitor_id,
                        "visitor_name": visitor.name,
                        "check_out": visitor.check_out,
                        "status": "closed"
                    },
                    status=status.HTTP_200_OK
                )


            # ==========================
            # ALREADY COMPLETED
            # ==========================
            return Response(
                {
                    "message": "Visitor already checked out"
                },
                status=status.HTTP_400_BAD_REQUEST
            )


        except Visitor.DoesNotExist:

            return Response(
                {
                    "message": "Invalid QR Code"
                },
                status=status.HTTP_404_NOT_FOUND
            )

class VisitorListCreateView(generics.ListCreateAPIView):
    serializer_class = VisitSerializer

    def get_queryset(self):
        queryset = Visitor.objects.filter(org_id=self.kwargs["org_id"])
        return _scope_visitors_to_user(queryset, self.request.user)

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
             created_by=request.user,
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
        queryset = Visitor.objects.filter(org_id=self.kwargs["org_id"])
        return _scope_visitors_to_user(queryset, self.request.user)
   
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
        visitor.delete()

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

        # NOTE: VisitorService.approve_or_reject() already sends the
        # host their "approved"/"rejected" notification internally
        # (it updates the same bell-icon entry that was created when the
        # visitor was requested). Do NOT send another notification here —
        # that was creating a second, duplicate row for the same action
        # and is why a host was getting two notifications per approval.
        appointment = VisitorService.approve_or_reject(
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
        queryset = _scope_visitors_to_user(Visitor.objects.all(), request.user)
        totalVisitors = queryset.filter(approval_status='approved').count()
        return Response({
            "totalVisitors": totalVisitors,
        })

class TotalAppointmentsView(APIView):
    def get(self, request):
        queryset = Appointment.objects.all()
        if not _is_admin_user(request.user):
            queryset = queryset.filter(visitor_id__host=request.user)
        return Response({'total_appointments': queryset.count()})


class IncompletevisitorsView(APIView):
    def get(self, request):
        queryset = _scope_visitors_to_user(Visitor.objects.all(), request.user)
        Incompleted = queryset.filter(approval_status='pending').count()
        return Response({'incomplete_visits': Incompleted})


class DashboardView(APIView):
    def get(self, request, *args, **kwargs):
        import calendar
        import datetime
        from django.utils import timezone
        from django.db.models import Count
        from django.db.models.functions import TruncHour, TruncDate, TruncMonth

        # 1. Parse Query Parameters
        filter_type = request.query_params.get("filter", "daily").lower()
        date_str = request.query_params.get("date", None)
        org_id = request.query_params.get("org_id", None) or request.query_params.get("organization", None)

        # Handle optional month/year parameters passed directly (e.g. from React monthly/yearly selectors)
        month_param = request.query_params.get("month", None)
        year_param = request.query_params.get("year", None)

        # Get timezone-aware local today or use specified date
        today_local = timezone.localdate()
        parsed_date = today_local

        if date_str:
            try:
                parsed_date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                pass

        # 2. Determine target start and end dates based on filter
        if filter_type == "daily":
            start_date = parsed_date
            end_date = parsed_date
            
        elif filter_type == "weekly":
            # Monday is 0, Sunday is 6 in python weekday()
            start_date = parsed_date - datetime.timedelta(days=parsed_date.weekday())
            end_date = start_date + datetime.timedelta(days=6)
            
        elif filter_type == "monthly":
            target_year = parsed_date.year
            target_month = parsed_date.month
            if year_param:
                try:
                    target_year = int(year_param)
                except ValueError:
                    pass
            if month_param:
                try:
                    target_month = int(month_param)
                except ValueError:
                    pass
            
            _, num_days = calendar.monthrange(target_year, target_month)
            start_date = datetime.date(target_year, target_month, 1)
            end_date = datetime.date(target_year, target_month, num_days)
            
        elif filter_type == "yearly":
            target_year = parsed_date.year
            if year_param:
                try:
                    target_year = int(year_param)
                except ValueError:
                    pass
            start_date = datetime.date(target_year, 1, 1)
            end_date = datetime.date(target_year, 12, 31)
            
        else:
            filter_type = "daily"
            start_date = parsed_date
            end_date = parsed_date

        # Construct timezone-aware datetime ranges safely
        start_naive = datetime.datetime.combine(start_date, datetime.time.min)
        end_naive = datetime.datetime.combine(end_date, datetime.time.max)

        if timezone.is_naive(start_naive):
            start_datetime = timezone.make_aware(start_naive)
        else:
            start_datetime = start_naive

        if timezone.is_naive(end_naive):
            end_datetime = timezone.make_aware(end_naive)
        else:
            end_datetime = end_naive

        # Base Querysets
        visitor_qs = Visitor.objects.filter(created_at__range=(start_datetime, end_datetime))
        appointment_qs = Appointment.objects.filter(appointment_date__range=(start_date, end_date))
        recent_qs = Visitor.objects.all()

        if org_id:
            visitor_qs = visitor_qs.filter(org_id=org_id)
            appointment_qs = appointment_qs.filter(visitor_id__org_id=org_id)
            recent_qs = recent_qs.filter(org_id=org_id)

        # Non-admins only see stats for visitors they're personally hosting.
        if not _is_admin_user(request.user):
            visitor_qs = visitor_qs.filter(host=request.user)
            appointment_qs = appointment_qs.filter(visitor_id__host=request.user)
            recent_qs = recent_qs.filter(host=request.user)

        # 3. Calculate Cards / KPIs
        all_visitor_qs = Visitor.objects.filter(org_id=org_id) if org_id else Visitor.objects.all()
        all_appointment_qs = Appointment.objects.filter(visitor_id__org_id=org_id) if org_id else Appointment.objects.all()

        if not _is_admin_user(request.user):
            all_visitor_qs = all_visitor_qs.filter(host=request.user)
            all_appointment_qs = all_appointment_qs.filter(visitor_id__host=request.user)

        overall_total_visitors = all_visitor_qs.filter(approval_status="approved").count()
        overall_total_reject = all_visitor_qs.filter(approval_status="rejected").count()
        overall_total_appointments = all_appointment_qs.count()
        overall_completed_visits = all_visitor_qs.filter(check_out__isnull=False).count()
        overall_incomplete_visits = all_visitor_qs.filter(approval_status="pending").count()

        tf_total_visitors = visitor_qs.filter(approval_status="approved").count()
        tf_total_reject = visitor_qs.filter(approval_status="rejected").count()
        tf_total_appointments = appointment_qs.count()
        tf_completed_visits = visitor_qs.filter(check_out__isnull=False).count()
        tf_incomplete_visits = visitor_qs.filter(approval_status="pending").count()

        # 4. Generate Visitor Statistics (Bar Chart data)
        labels = []
        data = []

        if filter_type == "daily":
            # Hourly statistics 0-23
            stats = (
                visitor_qs.annotate(hour_val=TruncHour("created_at"))
                .values("hour_val")
                .annotate(count=Count("visitor_id"))
            )
            hour_counts = {h: 0 for h in range(24)}
            for item in stats:
                dt = item["hour_val"]
                if dt:
                    local_dt = timezone.localtime(dt)
                    hour_counts[local_dt.hour] = item["count"]
            
            def get_hour_label(h):
                if h == 0:
                    return "12 AM"
                elif h < 12:
                    return f"{h} AM"
                elif h == 12:
                    return "12 PM"
                else:
                    return f"{h-12} PM"
            
            labels = [get_hour_label(h) for h in range(24)]
            data = [hour_counts[h] for h in range(24)]

        elif filter_type == "weekly":
            # Day of week statistics (Monday-Sunday)
            stats = (
                visitor_qs.annotate(date_val=TruncDate("created_at"))
                .values("date_val")
                .annotate(count=Count("visitor_id"))
            )
            labels = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            day_counts = {start_date + datetime.timedelta(days=i): 0 for i in range(7)}
            for item in stats:
                date_val = item["date_val"]
                if isinstance(date_val, datetime.datetime):
                    date_val = date_val.date()
                if date_val in day_counts:
                    day_counts[date_val] = item["count"]
            
            data = [day_counts[start_date + datetime.timedelta(days=i)] for i in range(7)]

        elif filter_type == "monthly":
            # Every day in the selected month
            stats = (
                visitor_qs.annotate(date_val=TruncDate("created_at"))
                .values("date_val")
                .annotate(count=Count("visitor_id"))
            )
            num_days = (end_date - start_date).days + 1
            labels = [str(d) for d in range(1, num_days + 1)]
            day_counts = {start_date + datetime.timedelta(days=i): 0 for i in range(num_days)}
            for item in stats:
                date_val = item["date_val"]
                if isinstance(date_val, datetime.datetime):
                    date_val = date_val.date()
                if date_val in day_counts:
                    day_counts[date_val] = item["count"]
            
            data = [day_counts[start_date + datetime.timedelta(days=i)] for i in range(num_days)]

        elif filter_type == "yearly":
            # Every month in the year (Jan-Dec)
            stats = (
                visitor_qs.annotate(month_val=TruncMonth("created_at"))
                .values("month_val")
                .annotate(count=Count("visitor_id"))
            )
            labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            month_counts = {m: 0 for m in range(1, 13)}
            for item in stats:
                dt = item["month_val"]
                if dt:
                    month_counts[dt.month] = item["count"]
            
            data = [month_counts[m] for m in range(1, 13)]

        # 5. Top 5 Visited Users (Pie Chart)
        top_hosts = list(
            all_visitor_qs.filter(host__isnull=False)
            .values("host__user_id", "host__first_name", "host__last_name", "host__email")
            .annotate(visitor_count=Count("visitor_id"))
            .order_by("-visitor_count")[:5]
        )
        if not top_hosts:
            top_hosts = list(
                all_visitor_qs.filter(department__isnull=False)
                .values("department__name")
                .annotate(visitor_count=Count("visitor_id"))
                .order_by("-visitor_count")[:5]
            )
        if not top_hosts:
            top_hosts = list(
                all_visitor_qs.values("name")
                .annotate(visitor_count=Count("visitor_id"))
                .order_by("-visitor_count")[:5]
            )

        sum_of_top_5 = sum(item["visitor_count"] for item in top_hosts)
        
        top_users = []
        top_visited_hosts = []
        for item in top_hosts:
            host_id = item.get("host__user_id", "")
            first = item.get("host__first_name") or ""
            last = item.get("host__last_name") or ""
            dept_name = item.get("department__name") or ""
            fallback_name = item.get("name") or ""
            name = f"{first} {last}".strip() or item.get("host__email") or dept_name or fallback_name or "Unknown"
            count = item["visitor_count"]
            
            percentage = 0
            if sum_of_top_5 > 0:
                percentage = round((count / sum_of_top_5) * 100)
                
            top_users.append({
                "host": host_id,
                "name": name,
                "count": count,
                "percentage": int(percentage)
            })
            top_visited_hosts.append({
                "username": name,
                "visitor_count": count
            })

        # 6. Recent Activities
        visitors = recent_qs.order_by("-created_at")[:5]
        activities = []
        for visitor in visitors:
            if visitor.check_out:
                status = "Complete"
                activity = f"{visitor.name} completed the visit"
            elif visitor.check_in:
                status = "Onboard"
                activity = f"{visitor.name} checked in"
            elif visitor.approval_status == "approved":
                status = "Appointed"
                activity = f"{visitor.name} appointment confirmed"
            elif visitor.approval_status == "rejected":
                status = "Rejected"
                activity = f"{visitor.name} appointment rejected"
            else:
                status = "Pending"
                activity = f"{visitor.name} appointment is pending"

            to_meet = ""
            if visitor.host:
                to_meet = f"{visitor.host.first_name} {visitor.host.last_name}".strip() or visitor.host.email

            activities.append({
                "visitor_id": visitor.visitor_id,
                "visitor_name": visitor.name,
                "activity": activity,
                "status": status,
                "to_meet": to_meet,
                "time": visitor.created_at.strftime("%d-%m-%Y %I:%M %p")
            })

        return Response({
            "filter": filter_type,
            "labels": labels,
            "data": data,
            # "cards": {
            #     "total_visitors": tf_total_visitors,
            #     "appointments": tf_total_appointments,
            #     "completed_visits": tf_completed_visits
            # },
            "kpis": {
                "total_visitors": tf_total_visitors,
                "total_reject": tf_total_reject,
                "total_appointments": tf_total_appointments,
                "completed_visits": tf_completed_visits,
                "incomplete_visits": tf_incomplete_visits
            },
            "top_users": top_users,
            "top_visited_hosts": top_visited_hosts,
            "recent_activities": activities
        })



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



class VisitorStatisticsView(APIView):
    """
    GET /api/visitor-stats/?period=daily
    GET /api/visitor-stats/?period=weekly
    GET /api/visitor-stats/?period=monthly
    GET /api/visitor-stats/?period=yearly
    """

    def get(self, request, *args, **kwargs):

        period = request.GET.get("period", "daily").lower()

        today = timezone.now()

        if period == "monthly":
            since_date = today.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
            queryset = (
                Visitor.objects.filter(
                    created_at__gte=since_date,
                    created_at__year=today.year
                )
                .annotate(period=TruncMonth("created_at"))
                .values("period")
                .annotate(total=Count("visitor_id"))
                .order_by("period")
            )
            labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            data_dict = {i: 0 for i in range(1, 13)}
            for item in queryset:
                month_num = item["period"].month
                data_dict[month_num] = item["total"]
            data = [data_dict[i] for i in range(1, 13)]

            return Response({
                "period": period,
                "labels": labels,
                "data": data,
                "total_records": Visitor.objects.count(),
                "filtered_records": queryset.count()
            })

        if period == "daily":
            since_date = today - timedelta(days=6)
            trunc = TruncDate("created_at")
            label_format = "%d-%b"

        elif period == "weekly":
            since_date = today - timedelta(weeks=7)
            trunc = TruncWeek("created_at")
            label_format = "week"

        elif period == "yearly":
            since_date = today - timedelta(days=365 * 5)
            trunc = TruncYear("created_at")
            label_format = "%Y"

        else:
            return Response(
                {
                    "message": "Invalid period. Use daily, weekly, monthly or yearly."
                },
                status=400
            )

        queryset = (
            Visitor.objects.filter(
                created_at__gte=since_date
            )
            .annotate(period=trunc)
            .values("period")
            .annotate(total=Count("visitor_id"))
            .order_by("period")
        )

        labels = []
        data = []

        for item in queryset:

            if label_format == "week":
                labels.append(
                    f"Week {item['period'].isocalendar()[1]}"
                )
            else:
                labels.append(
                    item["period"].strftime(label_format)
                )

            data.append(item["total"])

        return Response({
            "period": period,
            "labels": labels,
            "data": data,
            "total_records": Visitor.objects.count(),
            "filtered_records": queryset.count()
        })





class RecentActivitiesView(GenericAPIView):

    def get(self, request, *args, **kwargs):

        visitors = _scope_visitors_to_user(
            Visitor.objects.all(), request.user
        ).order_by("-created_at")[:5]

        activities = []

        for visitor in visitors:
            if visitor.check_out:
                status = "Complete"
                activity = f"{visitor.name} completed the visit"
            elif visitor.check_in:
                status = "Onboard"
                activity = f"{visitor.name} checked in"
            elif visitor.approval_status == "approved":
                status = "Appointed"
                activity = f"{visitor.name} appointment confirmed"
            elif visitor.approval_status == "rejected":
                status = "Rejected"
                activity = f"{visitor.name} appointment rejected"
            else:
                status = "Pending"
                activity = f"{visitor.name} appointment is pending"

            to_meet = ""
            if visitor.host:
                to_meet = f"{visitor.host.first_name} {visitor.host.last_name}".strip() or visitor.host.email

            activities.append({
                "visitor_id": visitor.visitor_id,
                "visitor_name": visitor.name,
                "activity": activity,
                "status": status,
                "to_meet": to_meet,
                "time": visitor.created_at.strftime("%d-%m-%Y %I:%M %p")
            })

        return Response({
            "recent_activities": activities
        })


class TopVisitedHostsView(GenericAPIView):
    def get(self, request, *args, **kwargs):
        top_hosts = list(
            Visitor.objects.filter(host__isnull=False)
            .values('host__first_name', 'host__last_name', 'host__email')
            .annotate(visitor_count=Count('visitor_id'))
            .order_by('-visitor_count')[:5]
        )
        if not top_hosts:
            top_hosts = list(
                Visitor.objects.filter(department__isnull=False)
                .values('department__name')
                .annotate(visitor_count=Count('visitor_id'))
                .order_by('-visitor_count')[:5]
            )
        if not top_hosts:
            top_hosts = list(
                Visitor.objects.values('name')
                .annotate(visitor_count=Count('visitor_id'))
                .order_by('-visitor_count')[:5]
            )

        response_data = []
        for item in top_hosts:
            first = item.get('host__first_name') or ""
            last = item.get('host__last_name') or ""
            dept_name = item.get('department__name') or ""
            fallback_name = item.get('name') or ""
            name = f"{first} {last}".strip() or item.get('host__email') or dept_name or fallback_name or "Unknown"
            count = item['visitor_count']

            response_data.append({
                "username": name,
                "visitor_count": count
            })

        return Response(response_data)