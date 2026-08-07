from django.db import models
import uuid
from core.models import TimeStampedModel
from accounts.models import User
from organization.models import Organization, Department



from django.db import models


class Visitor(models.Model):

    REGISTRATION_TYPE_CHOICES = (
        ("appointment", "Appointment"),
        ("instant", "Instant"),
    )

    REGISTRATION_CHANNEL_CHOICES = (
        ("online", "Online"),
        ("offline", "Offline"),
        ("reception", "Reception"),
    )

    APPROVAL_STATUS_CHOICES = (
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    )

    GATE_PERMISSION_CHOICES = (
        ("pending", "Pending"),
        ("allowed", "Allowed"),
        ("denied", "Denied"),
    )

    visitor_id = models.CharField(
        max_length=20,
        primary_key=True,
        editable= False
    )

    name = models.CharField(max_length=150)
    mobile = models.CharField(max_length=10, default="")
    email = models.EmailField(blank=True, null=True)
    org_id = models.ForeignKey(
        Organization,
        on_delete= models.CASCADE,
        max_length=200
    )

    registration_type = models.CharField(
        max_length=20,
        choices=REGISTRATION_TYPE_CHOICES,
        
    )

    registration_channel = models.CharField(
        max_length=20,
        choices=REGISTRATION_CHANNEL_CHOICES,
        
    )

    host = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="hosted_visitors",
        null=True,
        blank=True
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT
    )

    approval_status = models.CharField(
        max_length=20,
        choices=APPROVAL_STATUS_CHOICES,
        default="pending"
    )

    security_permission = models.CharField(
        max_length=20,
        choices=GATE_PERMISSION_CHOICES,
        default="pending"
    )

    purpose = models.TextField(default="")

    check_in = models.DateTimeField(blank=True, null=True)
    check_out = models.DateTimeField(blank=True, null=True)

    approval_code = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    def save(self, *args, **kwargs):
        print("========== SAVE START ==========")
        print("Current visitor_id:", self.visitor_id)

        if not self.visitor_id:
            last_visitor = (
                Visitor.objects
                .filter(visitor_id__startswith="VIS")
                .order_by("-visitor_id")
                .first()
            )

            print("Last Visitor:", last_visitor)

            if last_visitor:
                print("Last Visitor ID:", last_visitor.visitor_id)

                last_number = int(
                    last_visitor.visitor_id.replace("VIS", "")
                )

                print("Last Number:", last_number)

                new_number = last_number + 1

                print("New Number:", new_number)

            else:
                new_number = 1

            self.visitor_id = f"VIS{new_number:04d}"

            print("Generated Visitor ID:", self.visitor_id)

        print("========== SAVE END ==========")

        super().save(*args, **kwargs)


    class Meta:
        db_table = 'visitors'
        verbose_name = 'Visitor'
        verbose_name_plural = 'Visitors'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class Appointment(models.Model):

    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("in_progress", "In Progress"),
        ("closed", "Closed"),
    )

    appointment_id = models.CharField(
        max_length=20,
        primary_key=True,
        editable= False
    )

    visitor_id = models.ForeignKey(
        Visitor,
        on_delete=models.CASCADE,
        related_name="appointments"
    )

    appointment_date = models.DateField(
        null=True,
        blank=True
    )
    appointment_time = models.TimeField(
        null=True,
        blank=True
    )

    purpose = models.TextField()
    remarks = models.TextField(
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )


    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.appointment_id:
            last_apt = (
                Appointment.objects
                .filter(appointment_id__startswith="APT")
                .order_by("-appointment_id")
                .first()
            )
            if last_apt:
                last_number = int(
                    last_apt.appointment_id.replace("APT", "")
                )
                new_number = last_number + 1
            else:
                new_number = 1
            self.appointment_id = f"APT{new_number:04d}"
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'appointments'
        verbose_name = 'Appointment'
        verbose_name_plural = 'Appointments'

    def __str__(self):
        return f"{self.visitor_id.name} - {self.appointment_date}"






class VisitorDocument(models.Model):
    document_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    visitor = models.ForeignKey(
        Visitor, 
        on_delete=models.CASCADE, 
        related_name='documents'
    )
    document_name = models.CharField(max_length=255)
    document_url = models.URLField(max_length=500)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'visitor_documents'
        verbose_name = 'Visitor Document'
        verbose_name_plural = 'Visitor Documents'

    def __str__(self):
        return f"{self.document_name} - {self.visitor.name}"


class VisitorBlacklist(models.Model):
    blacklist_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    visitor = models.ForeignKey(
        Visitor, 
        on_delete=models.CASCADE, 
        related_name='blacklist_records'
    )
    reason = models.TextField()
    blacklisted_by = models.ForeignKey(
        'accounts.User', 
        on_delete=models.PROTECT, 
        related_name='blacklisted_visitors'
    )
    blacklisted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'visitor_blacklist'
        verbose_name = 'Visitor Blacklist'
        verbose_name_plural = 'Visitor Blacklists'

    def __str__(self):
        return f"Blacklist record for {self.visitor.name}"