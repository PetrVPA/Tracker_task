from rest_framework import serializers
from django.utils import timezone
from .models import Task
from staff.serializers import EmployeeSerializer


class TaskSerializer(serializers.ModelSerializer):
    # Чтобы вместо ID исполнителя показывать его имя (вложенный сериализатор)
    assignee_details = EmployeeSerializer(source='assignee', read_only=True)

    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'parent', 'assignee', 'assignee_details',
                  'deadline', 'status', 'priority', 'created_at']

        # 1. Валидация конкретного поля (например, срока)
        def validate_deadline(self, value):
            if value and value < timezone.localdate():
                raise serializers.ValidationError("Срок выполнения не может быть в прошлом.")
            return value

        # 2. Общая валидация (проверка связи нескольких полей)
        def validate(self, data):
            # Проверяем, что исполнитель не является автором (если это запрещено)
            # В API мы берем данные из data, если их нет — из существующего объекта (при обновлении)
            author = data.get('author', self.instance.author if self.instance else None)
            assignee = data.get('assignee', self.instance.assignee if self.instance else None)

            if author and assignee and author == assignee:
                raise serializers.ValidationError(
                    {"assignee": "Нельзя поставить поручение самому себе."}
                )

            return data