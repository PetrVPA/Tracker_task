from django.urls import path

from staff.views import BusyEmployeesView
from . import views

urlpatterns = [
    path("", views.TaskListView.as_view(), name="task_list"),
    path("create/", views.TaskCreateView.as_view(), name="task_create"),
    path("<int:pk>/", views.TaskDetailView.as_view(), name="task_detail"),
    path("<int:pk>/edit/", views.TaskUpdateView.as_view(), name="task_update"),
    path("<int:pk>/delete/", views.TaskDeleteView.as_view(), name="task_delete"),
    path(
        "<int:pk>/status/<str:status>/", views.change_status, name="task_change_status"
    ),
    path("stats/busy-employees/", BusyEmployeesView.as_view(), name="busy_employees"),
]
