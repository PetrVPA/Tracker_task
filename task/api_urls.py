from django.urls import path, include
from rest_framework.routers import DefaultRouter
from staff.views import EmployeeViewSet, BusyEmployeesView
from task.views import (
    TaskViewSet,
    SuggestAssigneeView,
    ImportantTasksReportView,
    ImportantTasksView,
)

router = DefaultRouter()
router.register(r"employees", EmployeeViewSet)
router.register(r"tasks", TaskViewSet)

urlpatterns = [
    path("stats/busy-employees/", BusyEmployeesView.as_view(), name="busy_employees"),
    # ВОТ ЭТОТ ПУТЬ ДОЛЖЕН БЫТЬ:
    path(
        "stats/important-tasks/", ImportantTasksView.as_view(), name="important_tasks"
    ),
    path(
        "stats/suggest-assignee/<int:task_id>/",
        SuggestAssigneeView.as_view(),
        name="suggest_assignee",
    ),
    path(
        "stats/important-report/",
        ImportantTasksReportView.as_view(),
        name="important_report",
    ),
    path("", include(router.urls)),
]
