from django.contrib import admin
from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "assignee",
        "parent",
        "deadline",
        "status",
        "is_overdue",
        "created_at",
    )
    list_filter = ("status", "priority", "assignee")
    search_fields = ("title", "description", "assignee__full_name")
    autocomplete_fields = ("parent", "assignee", "author")
    readonly_fields = ("created_at", "updated_at", "completed_at")

    def is_overdue(self, obj):
        return obj.is_overdue

    is_overdue.boolean = True
    is_overdue.short_description = "Просрочено?"
