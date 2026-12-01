from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(UserAdmin):
    list_display = ("username", "full_name", "position", "department", "is_head")
    list_filter = ("is_head", "department", "is_staff")
    search_fields = ("username", "full_name", "position")

    # Добавляем наши кастомные поля в форму редактирования в админке
    fieldsets = UserAdmin.fieldsets + (
        (
            "Дополнительно",
            {
                "fields": (
                    "full_name",
                    "position",
                    "department",
                    "is_head",
                    "phone",
                    "hired_at",
                    "is_active_staff",
                )
            },
        ),
    )
    # И в форму создания
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Дополнительно",
            {"fields": ("full_name", "position", "department", "is_head")},
        ),
    )
