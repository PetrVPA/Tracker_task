from rest_framework import serializers
from .models import Task
from staff.serializers import EmployeeSerializer


class TaskSerializer(serializers.ModelSerializer):
    # Чтобы вместо ID исполнителя показывать его имя (вложенный сериализатор)
    assignee_details = EmployeeSerializer(source='assignee', read_only=True)

    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'parent', 'assignee', 'assignee_details',
                  'deadline', 'status', 'priority', 'created_at']
