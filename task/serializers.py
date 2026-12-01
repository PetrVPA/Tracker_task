from rest_framework import serializers
from .models import Task
from django.utils import timezone
from django.core.exceptions import ValidationError as DjangoValidationError


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = "__all__"

    # Вот эта валидация спасет ситуацию
    def validate_deadline(self, value):
        if value and value < timezone.localdate():
            raise serializers.ValidationError(
                "Срок выполнения не может быть в прошлом."
            )
        return value

    # Перехватываем ошибки модели при создании
    def create(self, validated_data):
        try:
            return super().create(validated_data)
        except DjangoValidationError as e:
            raise serializers.ValidationError(e.message_dict)

    # Перехватываем ошибки модели при обновлении
    def update(self, instance, validated_data):
        try:
            return super().update(instance, validated_data)
        except DjangoValidationError as e:
            raise serializers.ValidationError(e.message_dict)


class ImportantTaskReportSerializer(serializers.Serializer):
    important_task = serializers.CharField(source="title", help_text="Важная задача")
    deadline = serializers.DateField(help_text="Срок", allow_null=True)
    recommended_employee = serializers.CharField(
        source="recommended_assignee.full_name", help_text="ФИО сотрудника"
    )
