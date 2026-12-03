from django.db import models
from django.contrib.auth.models import AbstractUser
from django.urls import reverse


class Employee(AbstractUser):
    # Поля username, password, email, first_name, last_name, is_staff, is_superuser
    # уже встроены в AbstractUser и скрыты от нас.

    full_name = models.CharField("ФИО", max_length=200, blank=True)
    position = models.CharField("Должность", max_length=150, blank=True)

    # Дополнительные поля
    department = models.CharField("Отдел", max_length=150, blank=True)
    is_head = models.BooleanField("Начальник отдела", default=False)
    phone = models.CharField("Телефон", max_length=32, blank=True)
    hired_at = models.DateField("Дата приёма", null=True, blank=True)
    is_active_staff = models.BooleanField("Активен (сотрудник)", default=True)

    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        ordering = ["full_name"]

    def __str__(self):
        return f"{self.full_name or self.username} - {self.position}"

    @property
    def short_name(self):
        parts = self.full_name.split()
        if len(parts) >= 2:
            return f"{parts[0]} {parts[1][0]}."
        return self.full_name

    @property
    def is_department_head(self) -> bool:
        return self.is_head and self.is_active

    def get_absolute_url(self):
        return reverse('employee_detail', kwargs={'pk': self.pk})
