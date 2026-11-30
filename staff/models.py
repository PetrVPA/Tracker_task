from django.db import models
from django.contrib.auth.models import User


class Employee(models.Model):
    full_name = models.CharField('ФИО', max_length=200)
    position = models.CharField('Должность', max_length=150)

    # дополнительные поля
    department = models.CharField('Отдел', max_length=150, blank=True)
    is_head = models.BooleanField('Начальник отдела', default=False)
    email = models.EmailField('Email', blank=True)
    phone = models.CharField('Телефон', max_length=32, blank=True)
    hired_at = models.DateField('Дата приёма', null=True, blank=True)
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    # опциональная связь с аккаунтом Django
    user = models.OneToOneField(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='employee', verbose_name='Аккаунт'
    )

    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'
        ordering = ['full_name']
        indexes = [models.Index(fields=['department']),
                   models.Index(fields=['is_head'])]

    def __str__(self):
        return f'{self.full_name} — {self.position}'

    @property
    def short_name(self):
        parts = self.full_name.split()
        if len(parts) >= 2:
            return f'{parts[0]} {parts[1][0]}.'
        return self.full_name

    @property
    def is_department_head(self) -> bool:
        return self.is_head and self.is_active