from django.db import transaction 
from rest_framework.exceptions import ValidationError
from rest_framework import status
from ..models import Visitor,Appointment


from .qr_services import QRService
from .email_services import EmailService
from django.utils import timezone

class VisitorService:

    @staticmethod
    @transaction.atomic
    def create_visitor(serializer, organization, created_by):

        # Make a copy of validated data
        validated_data = serializer.validated_data.copy()

        # Remove appointment fields before creating Visitor
        appointment_date = validated_data.pop("appointment_date", None)
        appointment_time = validated_data.pop("appointment_time", None)

        # Remove org_id coming from serializer
        validated_data.pop("org_id", None)
        # print(validated_data)
        # Create Visitor
        visitor = Visitor.objects.create(
            **validated_data,
            org_id=organization
        )

        appointment = None

        if visitor.registration_type == "appointment":
            appointment = Appointment.objects.create(
                visitor_id=visitor,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                purpose=visitor.purpose,
                # created_by=created_by
            )

            EmailService.send_pending_email(visitor)
            
        return visitor, appointment
    

    @staticmethod
    def approve_or_reject(appointment, status):

        if appointment.status != "pending":
            raise ValidationError(
                {"message": "Appointment already processed."}
            )

        appointment.status = status
        appointment.save(update_fields=["status"])

        visitor = appointment.visitor_id

        visitor.approval_status = status
        visitor.save(update_fields=["approval_status"])

        if status == "approved":

            _, qr_image = QRService.generate_qr(visitor)

            EmailService.send_approved_email(
                visitor,
                qr_image
            )

        else:

            EmailService.send_rejected_email(visitor)

        return appointment   
    


    @staticmethod
    def allow_visitor_inside(visitor, approval_code):
        
        try:
            visitor = Visitor.objects.get(approval_code= approval_code)
        except Visitor.DoesNotExist:
            raise ValidationError({"message": "Invalid QR Code"})


        if visitor.approval_status != "approved":
            raise ValidationError(
                {"message": "Visitor is not approved"}
            )

        if visitor.check_in:
            raise ValidationError(
                {"message": "Visitor already checked in"}
            )

        visitor.check_in = timezone.now()
        visitor.security_permission = "allowed"

        visitor.save(
            update_fields=[
                "check_in",
                "security_permission"
            ]
          )

        return visitor 


    @staticmethod
    def checkout_visitor(visitor):

        if not visitor.check_in:
            raise ValidationError({"message": "Visitor has not checked in."})

        if visitor.check_out:
            raise ValidationError({"message": "Visitor has already checked out."})

        visitor.check_out = timezone.now()
        visitor.save(update_fields=["check_out"])

        # Optional cleanup
        # cache.delete(f"visitor:{visitor.visitor_id}:otp")

        return visitor    