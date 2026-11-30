from django.urls import path, include
from rest_framework.routers import DefaultRouter
from staff.views import EmployeeViewSet
from task.views import TaskViewSet

router = DefaultRouter()
router.register(r'employees', EmployeeViewSet)
router.register(r'tasks', TaskViewSet)

urlpatterns = [
    path('', include(router.urls)),
]