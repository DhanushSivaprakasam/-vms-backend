from django.db import models
import uuid
from core.models import TimeStampedModel


class Organization(TimeStampedModel):
    org_id = models.CharField(
            primary_key=True,
            max_length=20,
            editable=False)
    org_name = models.CharField(max_length=255)
    org_code = models.CharField(max_length=100, unique=True)
    email = models.EmailField(max_length=254)
    phone = models.CharField(max_length=20)
    username= models.CharField(max_length=100, unique=False,default="")
    password = models.CharField(
            max_length=128,
            blank=True,
            default="")

    class Meta:
        db_table = 'organizations'
        verbose_name = 'Organization'
        verbose_name_plural = 'Organizations'
    def save(self, *args, **kwargs):

     if not self.org_id:

        last_org = (
            Organization.objects
            .filter(org_id__startswith="ORG")
            .order_by("-org_id")
            .first()
        )

        if last_org:
            last_number = int(
                last_org.org_id.replace("ORG", "")
            )
            new_number = last_number + 1
        else:
            new_number = 1

        self.org_id = f"ORG{new_number:04d}"

     super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.org_name} ({self.org_code})"


class Department(TimeStampedModel):
    department_id = models.CharField(
    primary_key=True,
    max_length=20,
    editable=False)
    org = models.ForeignKey(
        Organization, 
        on_delete=models.CASCADE, 
        related_name='departments'
    )
    department_name = models.CharField(max_length=255)
    department_code = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    is_deleted = models.BooleanField(default=False)
    status=models.CharField(
        max_length=10,
        choices=[
            ('ACTIVE', 'Active'),
            ('INACTIVE', 'Inactive'),
        ],
        default='ACTIVE'
    )
    def save(self, *args, **kwargs):
     if not self.department_id:
        last_dept = (
            Department.objects
            .filter(department_id__startswith="DEPT")
            .order_by("-department_id")
            .first()
        )

        if last_dept:
            last_num = int(last_dept.department_id.replace("DEPT", ""))
            new_num = last_num + 1
        else:
            new_num = 1

        self.department_id = f"DEPT{new_num:04d}"

     super().save(*args, **kwargs)

    class Meta:
        db_table = 'departments'
        verbose_name = 'Department'
        verbose_name_plural = 'Departments'

    def __str__(self):
        return f"{self.department_name} ({self.department_code}) - {self.org.org_name}"