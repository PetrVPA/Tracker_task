from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('task.api_urls')), # <-- Наш API
    path('', include('staff.urls')),
    path('tasks/', include('task.urls')),
]