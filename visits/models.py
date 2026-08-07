from django.db import models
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

    request_id = models.CharField(
    primary_key=True,
    max_length=20,
    editable=False
)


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
    expected_checkin = models.TimeField(null=True, blank=True)
    expected_checkout = models.TimeField(null=True, blank=True)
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
    def save(self, *args, **kwargs):
        if not self.request_id:
            last = VisitRequest.objects.order_by("-request_id").first()
            if last:
                last_num = int(last.request_id.replace("VR", ""))
                self.request_id = f"VR{last_num + 1:04d}"
            else:
                self.request_id = "VR0001"
        super().save(*args, **kwargs)   

    class Meta:
        db_table = 'visit_requests'
        verbose_name = 'Visit Request'
        verbose_name_plural = 'Visit Requests'

    def __str__(self):
        return f"Visit Request for {self.visitor} by {self.host_user} on {self.visit_date} ({self.status})"


class VisitApproval(models.Model):

    approval_id = models.CharField(
        primary_key=True,
        max_length=20,
        editable=False
    )

    appointment = models.ForeignKey(
        'visitors.Appointment',
        on_delete=models.CASCADE,
        related_name='approvals'
    )

    approved_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.PROTECT,
        related_name='approvals_made'
    )

    approval_status = models.CharField(
        max_length=50
    )

    remarks = models.TextField(
        blank=True,
        null=True
    )

    approved_at = models.DateTimeField(
        auto_now_add=True
    )


    def save(self, *args, **kwargs):

        if not self.approval_id:

            last = (
                VisitApproval.objects
                .filter(approval_id__startswith="VA")
                .order_by("-approval_id")
                .first()
            )

            if last:
                last_num = int(
                    last.approval_id.replace("VA", "")
                )
                new_num = last_num + 1

            else:
                new_num = 1

            self.approval_id = f"VA{new_num:04d}"

        super().save(*args, **kwargs)


    class Meta:
        db_table = 'visit_approvals'
        verbose_name = 'Visit Approval'
        verbose_name_plural = 'Visit Approvals'


    def __str__(self):
        return (
            f"Approval for Appointment "
            f"{self.appointment.appointment_id} "
            f"- {self.approval_status}"
        )