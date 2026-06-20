from django.urls import path, include

from organization.views import (
    OrganizationListCreateView,
    OrganizationDetailView,
    DepartmentListCreateAPIView,
    DepartmentRetrieveUpdateDestroyAPIView
    )

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView
)


from accounts.views import(RoleListCreateView,RoleDetailView,UserListCreateView,UserDetailView)
from visitors.views import( VisitorListCreateView , VisitorRetrieveUpdateDestroyAPIView)
from visitors.views import TotalVisitorsView, TotalAppointmentsView, CompletedVisitsView, MostVisitedUserView, LeastVisitedUserView, TotalUsersVisitedView
urlpatterns = [


    # API Schema
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),

    # Swagger UI
    path(
        'api/docs/',
        SpectacularSwaggerView.as_view(url_name='schema'),
        name='swagger-ui'
    ),

    # ReDoc
    path(
        'api/redoc/',
        SpectacularRedocView.as_view(url_name='schema'),
        name='redoc'
    ),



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
    
    path("api/auth/", include("accounts.urls")),







    path('total-visitors/', TotalVisitorsView.as_view(), name='total-visitors'),
    path('total-appointments/', TotalAppointmentsView.as_view(), name='total-appointments'),
    path('completed-visits/', CompletedVisitsView.as_view(), name='completed-visits'),
    path('most-visited-user/', MostVisitedUserView.as_view(), name='most-visited-user'),
    path('least-visited-user/', LeastVisitedUserView.as_view(), name='least-visited-user'),
    path('total-users-visited/', TotalUsersVisitedView.as_view(), name='total-users-visited')
    
    
]
    
    
    
    
    
    
    
    
    
    
    

