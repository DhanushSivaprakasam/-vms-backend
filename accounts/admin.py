from django.contrib import admin
from .models import Role, User


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('role_name', 'role_code', 'created_at')
    search_fields = ('role_name', 'role_code')
    ordering = ('role_name',)
    readonly_fields = ('role_id', 'created_at')


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = (
        'email', 
        'first_name', 
        'last_name', 
        'employee_code', 
        'role', 
        'department', 
        'is_active', 
        'is_staff'
    )
    search_fields = ('email', 'first_name', 'last_name', 'employee_code')
    list_filter = ('is_active', 'is_staff', 'role', 'department')
    ordering = ('email',)
    readonly_fields = ('user_id', 'created_at', 'updated_at')

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'mobile_number')}),
        ('Professional Info', {'fields': ('employee_code', 'role', 'department')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('created_at', 'updated_at')}),
    )

    def save_model(self, request, obj, form, change):
        # Hash password securely if it's new or modified
        if not change or 'password' in form.changed_data:
            obj.set_password(obj.password)
        super().save_model(request, obj, form, change)
