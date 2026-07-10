from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from visits.views import VisitRequestCreateView, VisitApprovalCreateView
from organization.views import (
    OrganizationListCreateView,
    OrganizationDetailView,
    DepartmentListCreateAPIView,
    DepartmentRetrieveUpdateDestroyAPIView
    )
from accounts.views import(RoleListCreateView,RoleDetailView,UserListCreateView,UserDetailView)
from visitors.views import (
    VisitorListCreateView,
    VisitorRetrieveUpdateDestroyAPIView,
    
    AppointmentApprovalAPIView,
    CheckInAPIView,
    CheckOutAPIView,
    TotalAppointmentsView,
    DashboardView,
    # MostVisitedUserView,
    # LeastVisitedUserView,
    # TotalUsersVisitedView,

    ReportSearchAPIView,
    ReportTypeAPIView,
    DepartmentReportAPIView,
    DateRangeReportAPIView,
    VisitorStatusAPIView

    
)
from django.urls import path
from visitors.export_views import (
    TodayPDFReportAPIView,
    TodayCSVReportAPIView,
    TodayExcelReportAPIView,

    WeekPDFReportAPIView,
    WeekCSVReportAPIView,
    WeekExcelReportAPIView,

    MonthPDFReportAPIView,
    MonthCSVReportAPIView,
    MonthExcelReportAPIView,

    YearPDFReportAPIView,
    YearCSVReportAPIView,
    YearExcelReportAPIView,
)
from django.urls import path
from visits.views import (
    VisitRequestCreateView,
    VisitRequestListView,
    VisitApprovalCreateView,
    VisitApprovalListView,
)

urlpatterns = [
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),

    path(
        "organizations/create/",
        OrganizationListCreateView.as_view(),
        name = "organization-create"
    ),

    path(
        "organizations/getAll/",
        OrganizationListCreateView.as_view(),
        name="organization-create"
    ),

    path(
        "organizations/getbyId/<str:org_id>/",
        OrganizationDetailView.as_view(),
        name="organization-list"    
    ),

    path(
        "organizations/update/<str:org_id>/",
        OrganizationDetailView.as_view(),
        name = "organization-update"
    ),

    path(
        "organizations/delete/<str:org_id>/",
        OrganizationDetailView.as_view(),
        name = "organization-delete"
    ),

    # ROLE
    path(
        "roles/<str:org_id>/create/",
        RoleListCreateView.as_view(),
        name="role-create"
    ),
    path(
        "roles/<str:org_id>/getAll/",
        RoleListCreateView.as_view(),
        name="role-list"
    ),


    path(
        "roles/<str:org_id>/getbyId/<str:role_id>/",
        RoleDetailView.as_view(),
        name="role-retrive"
    ),

    path(
        "roles/<str:org_id>/update/<str:role_id>/",
        RoleDetailView.as_view(),
        name="role-update"
    ),

    path(
        "roles/<str:org_id>/delete/<str:role_id>/",
        RoleDetailView.as_view(),
        name="role-delete"
    ),


    # USER
    path(
        "users/<str:org_id>/create/",
        UserListCreateView.as_view(),
        name="user-create"
    ),

    path(
        "users/<str:org_id>/getAll/",
        UserListCreateView.as_view(),
        name="user-list"
    ),


    path(
        "users/<str:org_id>/getbyId/<str:user_id>/",
        UserDetailView.as_view(),
        name="user-retrive"
    ),

    path(
        "users/<str:org_id>/update/<str:user_id>/",
        UserDetailView.as_view(),
        name="user-update"
    ),

    path(
        "users/<str:org_id>/delete/<str:user_id>/",
        UserDetailView.as_view(),
        name="user-delete"
    ),
    

    #Department

    path(
        "department/<str:org_id>/create/",
        DepartmentListCreateAPIView.as_view(),
        name="department-create"
    ),

    path(
        "department/<str:org_id>/getAll/",
        DepartmentListCreateAPIView.as_view(),
        name="department-list"
    ),

    path(
        "department/<str:org_id>/getbyId/<str:department_id>/",
        DepartmentRetrieveUpdateDestroyAPIView.as_view(),
        name="department-retrive"
    ),
    path(
        "department/<str:org_id>/update/<str:department_id>/",
        DepartmentRetrieveUpdateDestroyAPIView.as_view(),
        name="department-update"
    ),
    path(
        "department/<str:org_id>/delete/<str:department_id>/",
        DepartmentRetrieveUpdateDestroyAPIView.as_view(),
        name="department-delete"
    ),

    #Visitors 
    path(
        "visitors/<str:org_id>/create/",
        VisitorListCreateView.as_view(),
        # name="visitor-create"
    ),
    path(
        "visitors/<str:org_id>/getAll/",
        VisitorListCreateView.as_view(),
        name = "visitor-list"
    ),
    path(
        "visitors/<str:org_id>/getbyId/<str:visitor_id>/",
        VisitorRetrieveUpdateDestroyAPIView.as_view(),
        name = "visitor-retrive"
    ),
    path(
        "visitors/<str:org_id>/update/<str:visitor_id>/",
        VisitorRetrieveUpdateDestroyAPIView.as_view(),
        name= "visitor-update"
    ),
    path(
        "visitors/<str:org_id>/delete/<str:visitor_id>/",
        VisitorRetrieveUpdateDestroyAPIView.as_view(),
        name= "visitor-delete"

    ),

#EXPORTS BUTTON


    
    #appoinment
    path(
        "appointments/<str:appointment_id>/<str:action>/",
        AppointmentApprovalAPIView.as_view(),
        name = "appoinment-approval"

    ),

    #check-In
    path(
        "visitor/<str:org_id>/<str:visitor_id>/checked_in/",
        CheckInAPIView.as_view(),
        name = "security-gate-approval"

    ),
    
    #check - out
    path(
        "visitor/<str:org_id>/<str:visitor_id>/checked_out/",
        CheckOutAPIView.as_view(),
        name="visitor-checkout"
    ),
    path("api/auth/", include("accounts.urls")),
    path("api/notifications/", include("notifications.urls")),

    #KPI 
    # path(
    #     "kpi/<str:org_id>/",
    #     TotalVisitorsView.as_view(),
    #     name="total-visitors"
    # ),

    # path('total-visitors/', TotalVisitorsView.as_view(), name='total-visitors'),
    # path('total-appointments/', TotalAppointmentsView.as_view(), name='total-appointments'),
    # path('completed-visits/', CompletedVisitsView.as_view(), name='completed-visits'),
    # path('most-visited-user/', MostVisitedUserView.as_view(), name='most-visited-user'),
    # path('least-visited-user/', LeastVisitedUserView.as_view(), name='least-visited-user'),
    # path('total-users-visited/', TotalUsersVisitedView.as_view(), name='total-users-visited'),

    #reports 

    # Report filter endpoints
   path(
        "reports/filter/search/",
        ReportSearchAPIView.as_view(),
        name="report-search",
    ),
    path(
        "reports/filter/report-type/",
        ReportTypeAPIView.as_view(),
        name="report-type",
    ),
    path(
        "reports/filter/department/",
        DepartmentReportAPIView.as_view(),
        name="department-report",
    ),
    path(
        "reports/filter/date-range/",
        DateRangeReportAPIView.as_view(),
        name="report-date-range",
    ),
    path(
        "reports/filter/status/",
        VisitorStatusAPIView.as_view(),
        name="visitor-status",
    ),
    # path(
    #     "kpi/<str:org_id>/",
    #     TotalVisitorsView.as_view(),
    #     name="total-visitors"
    
path(
        "export-pdf/today/",
        TodayPDFReportAPIView.as_view(),
        name="visitor-export-pdf-today",
    ),
path(
        "export-csv/today/",
        TodayCSVReportAPIView.as_view(),
        name="visitor-export-csv-today",
    ),
path(
        "export-excel/today/",
        TodayExcelReportAPIView.as_view(),
        name="visitor-export-excel-today",
    ),

    # ---------------- WEEK ----------------
    path(
        "export-pdf/week/",
        WeekPDFReportAPIView.as_view(),
        name="visitor-export-pdf-week",
    ),
    path(
        "export-csv/week/",
        WeekCSVReportAPIView.as_view(),
        name="visitor-export-csv-week",
    ),
    path(
        "export-excel/week/",
        WeekExcelReportAPIView.as_view(),
        name="visitor-export-excel-week",
    ),

    # ---------------- MONTH ----------------
    path(
        "export-pdf/month/",
        MonthPDFReportAPIView.as_view(),
        name="visitor-export-pdf-month",
    ),
    path(
        "export-csv/month/",
        MonthCSVReportAPIView.as_view(),
        name="visitor-export-csv-month",
    ),
    path(
        "export-excel/month/",
        MonthExcelReportAPIView.as_view(),
        name="visitor-export-excel-month",
    ),

    # ---------------- YEAR ----------------
    path(
        "export-pdf/year/",
        YearPDFReportAPIView.as_view(),
        name="visitor-export-pdf-year",
    ),
    path(
        "export-csv/year/",
        YearCSVReportAPIView.as_view(),
        name="visitor-export-csv-year",
    ),
    path(
        "export-excel/year/",
        YearExcelReportAPIView.as_view(),
        name="visitor-export-excel-year",
    ),

    # Visit Request
    path(
        "visit-requests/create/",
        VisitRequestCreateView.as_view(),
        name="visit-request-create",
    ),

    path(
        "visit-requests/",
        VisitRequestListView.as_view(),
        name="visit-request-list",
    ),

    
    # Visit Approval
    path(
        "visit-approvals/create/",
        VisitApprovalCreateView.as_view(),
        name="visit-approval-create",
    ),

    path(
        "visit-approvals/",
        VisitApprovalListView.as_view(),
        name="visit-approval-list",
    ),

    # path('total-visitors/', TotalVisitorsView.as_view(), name='total-visitors'),
    # path('total-appointments/', TotalAppointmentsView.as_view(), name='total-appointments'),
    # path('incomplete-visits/', IncompletevisitorsView.as_view(), name='incomplete-visits'),
    path('api/dashboard/', DashboardView.as_view(), name='dashboard-data'),
    # path('most-visited-user/', MostVisitedUserView.as_view(), name='most-visited-user'),
    # path('least-visited-user/', LeastVisitedUserView.as_view(), name='least-visited-user'),
    # path('total-users-visited/', TotalUsersVisitedView.as_view(), name='total-users-visited'),


    # path('api/visitor-stats/', VisitorStatisticsView.as_view(), name='visitor_stats'),
    # path("top-visited-hosts/",TopVisitedHostsView.as_view(),name="top-visited-hosts"),
    # path("recent-activities/",RecentActivitiesView.as_view(),name="recent-activities",)
]
