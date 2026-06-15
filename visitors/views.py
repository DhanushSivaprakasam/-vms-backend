from .serializers import VisitSerializer
from .models import Visitor
from rest_framework import generics,status
from rest_framework.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.http import Http404


from organization.models import Organization

from rest_framework.response import Response 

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

