from django.db import models
import uuid
from core.models import TimeStampedModel


class Visitor(TimeStampedModel):
    visitor_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    mobile_number = models.CharField(max_length=20)
    email = models.EmailField(max_length=254)
    company_name = models.CharField(max_length=255, blank=True, null=True)
    photo_url = models.URLField(max_length=500, blank=True, null=True)
    id_proof_type = models.CharField(max_length=100)
    id_proof_number = models.CharField(max_length=100)
    is_blacklisted = models.BooleanField(default=False)

    class Meta:
        db_table = 'visitors'
        verbose_name = 'Visitor'
        verbose_name_plural = 'Visitors'

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.company_name or 'No Company'})"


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
        return f"{self.document_name} - {self.visitor.first_name} {self.visitor.last_name}"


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
        return f"Blacklist record for {self.visitor.first_name} {self.visitor.last_name}"
