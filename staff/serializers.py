from rest_framework import serializers
from .models import Employee


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = [
            "id",
            "username",
            "full_name",
            "position",
            "department",
            "is_head",
            "email",
        ]
        # Пароль мы не выводим в API из соображений безопасности


# Новый сериализатор для эндпоинта статистики
class BusyEmployeeSerializer(serializers.ModelSerializer):
    # Создаем поле, которое будет брать значение из аннотации в QuerySet
    active_tasks_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Employee
        fields = ["id", "full_name", "position", "department", "active_tasks_count"]
