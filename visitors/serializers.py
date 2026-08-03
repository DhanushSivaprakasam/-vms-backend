from rest_framework import serializers
from .models import Visitor 




class VisitSerializer(serializers.ModelSerializer):
    appointment_date = serializers.DateField(
        required=False,
        write_only=True
    )

    appointment_time = serializers.TimeField(
        required=False,
        write_only=True
    )

    class Meta:
        model = Visitor
        fields = "__all__"
        read_only_fields = (
            "visitor_id",
            "approval_code",
            "approval_status",
            "org_id",
            "check_in",
            "check_out",
        )
        
    def validate(self, attrs):
      return attrs    
    
class AppointmentApprovalSerializer(serializers.Serializer):

    status = serializers.ChoiceField(
        choices=["pending","approved", "rejected","completed"]
    )
