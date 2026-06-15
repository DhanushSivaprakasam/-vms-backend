from rest_framework import serializers
from .models import Visitor 




class VisitSerializer(serializers.ModelSerializer):

    class Meta:
        model = Visitor
        fields = "__all__"
        read_only_fields = (
            "visitor_id",
        )
        