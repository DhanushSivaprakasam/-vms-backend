from django.db import models
import uuid


class VisitorPass(models.Model):
    STATUS_ACTIVE = 'ACTIVE'
    STATUS_EXPIRED = 'EXPIRED'
    STATUS_REVOKED = 'REVOKED'

    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Active'),
        (STATUS_EXPIRED, 'Expired'),
        (STATUS_REVOKED, 'Revoked'),
    ]

    pass_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    request = models.ForeignKey(
        'visits.VisitRequest', 
        on_delete=models.CASCADE, 
        related_name='passes'
    )
    pass_number = models.CharField(max_length=100, unique=True)
    qr_code = models.TextField(blank=True, null=True)
    issued_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    status = models.CharField(
        max_length=50, 
        choices=STATUS_CHOICES, 
        default=STATUS_ACTIVE
    )

    class Meta:
        db_table = 'visitor_passes'
        verbose_name = 'Visitor Pass'
        verbose_name_plural = 'Visitor Passes'

    def __str__(self):
        return f"Pass {self.pass_number} ({self.status})"


class VisitorEntry(models.Model):
    entry_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    request = models.ForeignKey(
        'visits.VisitRequest', 
        on_delete=models.CASCADE, 
        related_name='entries'
    )
    gate_name = models.CharField(max_length=100)
    checkin_time = models.DateTimeField()
    checkout_time = models.DateTimeField(blank=True, null=True)
    duration_minutes = models.IntegerField(blank=True, null=True)
    checked_in_by = models.ForeignKey(
        'accounts.User', 
        on_delete=models.PROTECT, 
        related_name='checkins_handled'
    )
    checked_out_by = models.ForeignKey(
        'accounts.User', 
        on_delete=models.PROTECT, 
        null=True, 
        blank=True, 
        related_name='checkouts_handled'
    )

    class Meta:
        db_table = 'visitor_entries'
        verbose_name = 'Visitor Entry'
        verbose_name_plural = 'Visitor Entries'

    def __str__(self):
        return f"Entry {self.entry_id} at {self.gate_name}"
