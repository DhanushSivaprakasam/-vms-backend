from django.db import models
import uuid
from core.models import TimeStampedModel
from accounts.models import User
from organization.models import Organization

class Visitor(TimeStampedModel):
    visitor_id = models.CharField(
        max_length=20,
        primary_key=True,
        editable= False
    )
    org = models.ForeignKey(
        Organization,
        on_delete= models.CASCADE,
        editable= False
    )
    name = models.CharField(max_length=150)
    mobile_number = models.CharField(max_length=20)
    to_meet = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
    )
    address = models.CharField(max_length=150, blank=True, null=True)
    check_in = models.DateTimeField(null=True, blank=True)
    check_out = models.DateTimeField(null=True, blank=True)
    date = models.DateTimeField()
    Appointment_time = models.TimeField()
    remarks = models.CharField(max_length=255)
    status = models.CharField(
        max_length=15,
        choices=[
            ("Appointed", "Appointed"),
            ("Rescheduled", "Rescheduled"),
            ("Pending", "Pending"),
            ("Onboard", "Onboard"),
            ("Complete", "Complete")
        ]
    )
    id_proof_type = models.CharField(max_length=100)
    id_proof_number = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    def save(self, *args, **kwargs):
        if not self.visitor_id:

            last_visitor = (
                Visitor.objects
                .filter(visitor_id__startswith="VIS")
                .order_by("-visitor_id")
                .first()
            )

            if last_visitor:
                last_number = int(
                    last_visitor.visitor_id.replace("VIS", "")
                )
                new_number = last_number + 1
            else:
                new_number = 1

            self.visitor_id = f"VIS{new_number:04d}"

        super().save(*args, **kwargs)

    class Meta:
        db_table = 'visitors'
        verbose_name = 'Visitor'
        verbose_name_plural = 'Visitors'

    def __str__(self):
        return f"{self.name}"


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
