from django.db import models
import uuid
from core.models import TimeStampedModel


class VisitRequest(TimeStampedModel):
    STATUS_PENDING = 'PENDING'
    STATUS_APPROVED = 'APPROVED'
    STATUS_REJECTED = 'REJECTED'
    STATUS_CHECKED_IN = 'CHECKED_IN'
    STATUS_CHECKED_OUT = 'CHECKED_OUT'
    STATUS_CANCELLED = 'CANCELLED'
    STATUS_EXPIRED = 'EXPIRED'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
        (STATUS_CHECKED_IN, 'Checked In'),
        (STATUS_CHECKED_OUT, 'Checked Out'),
        (STATUS_CANCELLED, 'Cancelled'),
        (STATUS_EXPIRED, 'Expired'),
    ]

    request_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    visitor = models.ForeignKey(
        'visitors.Visitor', 
        on_delete=models.CASCADE, 
        related_name='visit_requests'
    )
    host_user = models.ForeignKey(
        'accounts.User', 
        on_delete=models.PROTECT, 
        related_name='hosted_visits'
    )
    purpose = models.CharField(max_length=255)
    visit_date = models.DateField()
    expected_checkin = models.TimeField()
    expected_checkout = models.TimeField()
    status = models.CharField(
        max_length=50, 
        choices=STATUS_CHOICES, 
        default=STATUS_PENDING
    )
    remarks = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(
        'accounts.User', 
        on_delete=models.PROTECT, 
        related_name='created_visit_requests'
    )

    class Meta:
        db_table = 'visit_requests'
        verbose_name = 'Visit Request'
        verbose_name_plural = 'Visit Requests'

    def __str__(self):
        return f"Visit Request for {self.visitor} by {self.host_user} on {self.visit_date} ({self.status})"


class VisitApproval(models.Model):
    approval_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    request = models.ForeignKey(
        VisitRequest, 
        on_delete=models.CASCADE, 
        related_name='approvals'
    )
    approved_by = models.ForeignKey(
        'accounts.User', 
        on_delete=models.PROTECT, 
        related_name='approvals_made'
    )
    approval_status = models.CharField(max_length=50)
    remarks = models.TextField(blank=True, null=True)
    approved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'visit_approvals'
        verbose_name = 'Visit Approval'
        verbose_name_plural = 'Visit Approvals'

    def __str__(self):
        return f"Approval for Request {self.request.request_id} by {self.approved_by} - {self.approval_status}"
