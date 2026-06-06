from django.db import models
import uuid
from core.models import TimeStampedModel


class Organization(TimeStampedModel):
    org_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    org_name = models.CharField(max_length=255)
    org_code = models.CharField(max_length=100, unique=True)
    email = models.EmailField(max_length=254)
    phone = models.CharField(max_length=20)
    address = models.TextField()

    class Meta:
        db_table = 'organizations'
        verbose_name = 'Organization'
        verbose_name_plural = 'Organizations'

    def __str__(self):
        return f"{self.org_name} ({self.org_code})"


class Department(TimeStampedModel):
    department_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    org = models.ForeignKey(
        Organization, 
        on_delete=models.CASCADE, 
        related_name='departments'
    )
    department_name = models.CharField(max_length=255)
    department_code = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'departments'
        verbose_name = 'Department'
        verbose_name_plural = 'Departments'

    def __str__(self):
        return f"{self.department_name} ({self.department_code}) - {self.org.org_name}"
