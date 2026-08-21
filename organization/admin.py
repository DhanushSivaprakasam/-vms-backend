from django.contrib import admin
from .models import Organization, Department


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('org_name', 'email', 'phone', 'created_at')
    search_fields = ('org_name', 'email')
    ordering = ('org_name',)
    readonly_fields = ('org_id', 'created_at', 'updated_at')


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('department_name', 'org', 'created_at')
    search_fields = ('department_name',  'org__org_name')
    list_filter = ('org',)
    ordering = ('department_name',)
    readonly_fields = ('department_id', 'created_at', 'updated_at')
