from django.contrib import admin
from .models import Organization, Department


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('org_name', 'org_code', 'email', 'phone', 'created_at')
    search_fields = ('org_name', 'org_code', 'email')
    ordering = ('org_name',)
    readonly_fields = ('org_id', 'created_at', 'updated_at')


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('department_name', 'department_code', 'org', 'created_at')
    search_fields = ('department_name', 'department_code', 'org__org_name')
    list_filter = ('org',)
    ordering = ('department_name',)
    readonly_fields = ('department_id', 'created_at', 'updated_at')
