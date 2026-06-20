from .serializers import VisitSerializer
from .models import Visitor
from rest_framework import generics,status
from rest_framework.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.http import Http404


from organization.models import Organization

from rest_framework.response import Response 

from visits.models import VisitRequest,VisitApproval
from django.db.models import Count
from rest_framework.generics import GenericAPIView

class VisitorListCreateView(generics.ListCreateAPIView):
    queryset = Visitor.objects.all()
    serializer_class = VisitSerializer

    def perform_create(self, serializer):
        organization = get_object_or_404(
            Organization,
            org_id=self.kwargs["org_id"]
        )

        serializer.save(org=organization)



class VisitorRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Visitor.objects.all()
    serializer_class = VisitSerializer  
    lookup_field ="visitor_id"


    def get_queryset(self):
        return Visitor.objects.filter( 
             org__org_id=self.kwargs["org_id"],
              is_deleted=False 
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

        if visitor.status == "Onboard":
            raise  ValidationError("cannot delete visitor")
        visitor.is_deleted = True 
        visitor.save()

        return Response({
            "msg":"Visitor deleted successfully"
        }, status = 200
        )






class TotalVisitorsView(GenericAPIView):
    queryset = Visitor.objects.all()
    serializer_class = VisitSerializer

    def get(self, request, *args, **kwargs):
        total_visitors = self.get_queryset().count()
        return Response({'total_visitors': total_visitors})


class TotalAppointmentsView(GenericAPIView):
    queryset = VisitRequest.objects.all()
    serializer_class = VisitSerializer

    def get(self, request, *args, **kwargs):
        total_appointments = self.get_queryset().count()
        return Response({'total_appointments': total_appointments})


class CompletedVisitsView(GenericAPIView):
    queryset = Visitor.objects.all()
    serializer_class = VisitSerializer

    def get(self, request, *args, **kwargs):
        completed_visits = self.get_queryset().filter(status='Complete').count()
        return Response({'completed_visits': completed_visits})




class MostVisitedUserView(GenericAPIView):

    def get(self, request):

        most_visited_user = (
            Visitor.objects
            .values(
                'to_meet',
                'to_meet__first_name',
                'to_meet__last_name'
            )
            .annotate(total_visits=Count('visitor_id'))
            .order_by('-total_visits')
            .first()
        )

        return Response(most_visited_user)
    


class LeastVisitedUserView(GenericAPIView):

    def get(self, request, *args, **kwargs):

        least_visited_user = (
            Visitor.objects
            .values(
                'to_meet',
                'to_meet__first_name',
                'to_meet__last_name'
            )
            .annotate(total_visits=Count('visitor_id'))
            .order_by('total_visits')
            .first()
        )

        return Response({
            "user_id": least_visited_user["to_meet"],
            "name": f"{least_visited_user['to_meet__first_name']} {least_visited_user['to_meet__last_name']}",
            "total_visits": least_visited_user["total_visits"]
        })

class TotalUsersVisitedView(GenericAPIView):
    queryset = Visitor.objects.all()
    serializer_class = VisitSerializer

    def get(self, request, *args, **kwargs):

        total_users_visited = (
            self.get_queryset()
            .values('to_meet')
            .distinct()
            .count()
        )

        return Response({
            "total_users_visited": total_users_visited
        })