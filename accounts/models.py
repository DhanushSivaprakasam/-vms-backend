from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
import uuid
from django.utils import timezone


class Role(models.Model):
    role_id = models.CharField(primary_key=True, max_length=20, editable=False)
    role_name = models.CharField(max_length=50)
    role_code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    organization = models.ForeignKey(
        'organization.Organization',
        on_delete=models.CASCADE,
        related_name='roles',
        null=True,
        blank=True
    )

    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_roles'
    )

    updated_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='updated_roles'
    )

    def save(self, *args, **kwargs):

     if not self.role_id:

        last_role = (
            Role.objects
            .filter(role_id__startswith="ROLE")
            .order_by("-role_id")
            .first()
        )

        if last_role:
            last_num = int(
                last_role.role_id.replace("ROLE", "")
            )
            new_num = last_num + 1
        else:
            new_num = 1

        self.role_id = f"ROLE{new_num:04d}"

     super().save(*args, **kwargs)

    class Meta:
        db_table = "roles"
        verbose_name = "Role"
        verbose_name_plural = "Roles"

    def __str__(self):
        return f"{self.role_name} ({self.role_code})"



# isactive column added 
    is_active = models.BooleanField(
        default=True
    )
    # added foreign key 
    organization = models.ForeignKey(
    'organization.Organization',
    on_delete=models.CASCADE,
    related_name='roles',
    null=True,
    blank=True
)
# created_by and updated_by added 
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_roles'
    )

    updated_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='updated_roles'
    )
    # models.py



    class Meta:
        db_table = 'roles'
        verbose_name = 'Role'
        verbose_name_plural = 'Roles'

    def __str__(self):
        return f"{self.role_name} ({self.role_code})"


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    user_id = models.CharField(
    primary_key=True,
    max_length=20,
    editable=False
)
    department = models.ForeignKey(
        'organization.Department',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users'
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='users'
    )
    employee_code = models.CharField(max_length=50, unique=True, null=True, blank=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    mobile_number = models.CharField(max_length=20, blank=True, null=True)
    is_deleted = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    organization = models.ForeignKey(
        'organization.Organization',
        on_delete=models.CASCADE,
        related_name='users',
        null=False
    )
    def save(self, *args, **kwargs):

     if not self.user_id:

        last_user = (
            User.objects
            .filter(user_id__startswith="USER")
            .order_by("-user_id")
            .first()
        )

        if last_user:
            last_number = int(
                last_user.user_id.replace("USER", "")
            )
            new_number = last_number + 1
        else:
            new_number = 1

        self.user_id = f"USER{new_number:04d}"

     super().save(*args, **kwargs)


    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    
    # failed login attempts and account lockout fields added

    failed_login_attempts = models.IntegerField(default=0)

    locked_until = models.DateTimeField(
        null=True,
        blank=True
    )    

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
