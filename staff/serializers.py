from rest_framework import serializers
from .models import Employee

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ['id', 'username', 'full_name', 'position', 'department', 'is_head', 'email']
        # Пароль мы не выводим в API из соображений безопасности