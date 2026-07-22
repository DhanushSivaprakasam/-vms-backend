# from django.db import models
# from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
# import uuid
# from django.utils import timezone

# #     PERMISSION  MODEL
# class Permission(models.Model):

#     permission_id = models.CharField(
#         max_length=20,
#         primary_key=True,
#         editable=False
#     )

#     role = models.OneToOneField(
#         "Role",
#         on_delete=models.CASCADE,
#         related_name="permission"
#     )

#     dashboard = models.BooleanField(default=False)
#     users = models.BooleanField(default=False)
#     visitors = models.BooleanField(default=False)
#     reports = models.BooleanField(default=False)
#     settings = models.BooleanField(default=False)

#     created_at = models.DateTimeField(auto_now_add=True)

#     def save(self, *args, **kwargs):

#         if not self.permission_id:

#             last_perm = (
#                 Permission.objects
#                 .filter(permission_id__startswith="PERM")
#                 .order_by("-permission_id")
#                 .first()
#             )

#             if last_perm:
#                 last_num = int(
#                     last_perm.permission_id.replace("PERM", "")
#                 )
#                 new_num = last_num + 1
#             else:
#                 new_num = 1

#             self.permission_id = f"PERM{new_num:04d}"

#         super().save(*args, **kwargs)

#     class Meta:
#         db_table = "permissions"

#     def __str__(self):
#         return self.role.role_name

# from django.db import models
# from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
# import uuid
# from django.utils import timezone


# class Role(models.Model):
#     role_id = models.CharField(primary_key=True, max_length=20, editable=False)
#     role_name = models.CharField(max_length=50)
#     description = models.TextField(blank=True, null=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
    

#     org_id = models.ForeignKey(
#         'organization.Organization',
#         on_delete=models.CASCADE,
#         related_name='roles',
#         null=True,
#         blank=True
#     )

#     created_by = models.ForeignKey(
#         'accounts.User',
#         on_delete=models.SET_NULL,
#         null=True,
#         related_name='created_roles'
#     )

#     updated_by = models.ForeignKey(
#         'accounts.User',
#         on_delete=models.SET_NULL,
#         null=True,
#         related_name='updated_roles'
#     )
#     # isactive column added 
#     is_active = models.BooleanField(
#         default=True
#     )

#     def save(self, *args, **kwargs):
#         if not self.role_id:
#             last_role = (
#             Role.objects
#             .filter(role_id__startswith="ROLE")
#             .order_by("-role_id")
#             .first()
#             )
#         if last_role:
#             last_num = int(
#                 last_role.role_id.replace("ROLE", "")
#             )
#             new_num = last_num + 1
#         else:
#             new_num = 1

#         self.role_id = f"ROLE{new_num:04d}"
#         super().save(*args, **kwargs)

#     class Meta:
#         db_table = "roles"
#         constraints = [
#             models.UniqueConstraint(
#                 fields=['org_id', 'role_name'],
#                 name='unique_role_per_org'
#             )
#         ]

#     def __str__(self):
#         return f"{self.role_name} ({self.role_id})"


 

# class UserManager(BaseUserManager):
#     def create_user(self, email, password=None, **extra_fields):
#         if not email:
#             raise ValueError('The Email field must be set')
#         email = self.normalize_email(email)
#         user = self.model(email=email, **extra_fields)
#         user.set_password(password)
#         user.save(using=self._db)
#         return user

    
# class User(AbstractBaseUser):
#     user_id = models.CharField(
#     primary_key=True,
#     max_length=20,
#     editable=False
#     )
#     department = models.ForeignKey(
#         'organization.Department',
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name='users'
#     )
#     role = models.ForeignKey(
#         Role,
#         on_delete=models.CASCADE,
#         null=True,
#         blank=True,
#         related_name='users'
#     )
    
#     first_name = models.CharField(max_length=150)
#     last_name = models.CharField(max_length=150)
#     email = models.EmailField(unique=True)
#     mobile_number = models.CharField(max_length=20, blank=True, null=True)
#     is_active = models.BooleanField(default=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     org_id = models.ForeignKey(
#         'organization.Organization',
#         on_delete=models.CASCADE,
#         related_name='users',
#         null=False
#     )
#     def save(self, *args, **kwargs):
        
#         if not self.user_id:
            
#             last_user = (
#             User.objects
#             .filter(user_id__startswith="USER")
#             .order_by("-user_id")
#             .first()
#             )

#             if last_user:
#                 last_number = int(
#                     last_user.user_id.replace("USER", "")
#                 )
#                 new_number = last_number + 1
#             else:
#                 new_number = 1

#             self.user_id = f"USER{new_number:04d}"

#         super().save(*args, **kwargs)


#     objects = UserManager()

#     USERNAME_FIELD = 'email'
#     REQUIRED_FIELDS = ['first_name', 'last_name']
    
    
#     # failed login attempts65 and account lockout fields added

#     failed_login_attempts = models.IntegerField(default=0)

#     locked_until = models.DateTimeField(
#         null=True,
#         blank=True
#     )    

#     class Meta:
#         db_table = 'users'
#         verbose_name = 'User'
#         verbose_name_plural = 'Users'
        

#     def __str__(self):
#         return f"{self.first_name} {self.last_name} ({self.email})"
    


# #     PERMISSION  MODEL 



# class Permission(models.Model):

#     permission_id = models.CharField(
#         max_length=20,
#         primary_key=True
#     )

#     role = models.OneToOneField(
#         "Role",
#         on_delete=models.CASCADE,
#         related_name="permission"
#     )

#     dashboard = models.BooleanField(default=False)
#     visitors = models.BooleanField(default=False)
#     reports = models.BooleanField(default=False)
#     settings = models.BooleanField(default=False)

#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         db_table = "permissions"

#     def __str__(self):
#         return self.role.role_name


from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
import uuid
from django.utils import timezone


class Role(models.Model):
    role_id = models.CharField(primary_key=True, max_length=20, editable=False)
    role_name = models.CharField(max_length=50)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    org_id = models.ForeignKey(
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

    # isactive column added
    is_active = models.BooleanField(
        default=True
    )

    def save(self, *args, **kwargs):

        is_new = not self.role_id  # role first time create aaguthaa nu check pannurom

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

        # Role puthusa create aana matum, adhukku permission automatic ah create pannurom
        if is_new:
            is_admin = self.role_name.strip().upper() == "ADMIN"

            Permission.objects.get_or_create(
                role=self,
                defaults={
                    "dashboard": True,
                    "users": True,
                    "visitors": True,
                    "reports": True,
                    "settings": is_admin,  # Admin ku mattum True, marra role ku False
                }
            )

    class Meta:
        db_table = "roles"
        constraints = [
            models.UniqueConstraint(
                fields=['org_id', 'role_name'],
                name='unique_role_per_org'
            )
        ]

    def __str__(self):
        return f"{self.role_name} ({self.role_id})"


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user


class User(AbstractBaseUser):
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

    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    mobile_number = models.CharField(max_length=20, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    org_id = models.ForeignKey(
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
        ordering = ['-created_at']
        

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"


#     PERMISSION  MODEL


class Permission(models.Model):

    permission_id = models.CharField(
        max_length=20,
        primary_key=True,
        editable=False
    )

    role = models.OneToOneField(
        "Role",
        on_delete=models.CASCADE,
        related_name="permission"
    )

    dashboard = models.BooleanField(default=False)
    users = models.BooleanField(default=False)
    visitors = models.BooleanField(default=False)
    reports = models.BooleanField(default=False)
    settings = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):

        if not self.permission_id:

            last_perm = (
                Permission.objects
                .filter(permission_id__startswith="PERM")
                .order_by("-permission_id")
                .first()
            )

            if last_perm:
                last_num = int(
                    last_perm.permission_id.replace("PERM", "")
                )
                new_num = last_num + 1
            else:
                new_num = 1

            self.permission_id = f"PERM{new_num:04d}"

        super().save(*args, **kwargs)

    class Meta:
        db_table = "permissions"

    def __str__(self):
        return self.role.role_name