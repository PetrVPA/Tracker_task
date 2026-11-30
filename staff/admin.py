from django.contrib import admin
from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'position', 'department', 'is_head', 'is_active', 'user')
    list_filter = ('is_head', 'is_active', 'department')
    search_fields = ('full_name', 'position', 'email')
    list_editable = ('is_head', 'is_active')