from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Department(models.Model):
    """Отдел компании"""
    name = models.CharField(max_length=100, unique=True, verbose_name='Название отдела')

    class Meta:
        verbose_name = 'Отдел'
        verbose_name_plural = 'Отделы'
        ordering = ['name']

    def __str__(self):
        return self.name


class Position(models.Model):
    """Должность сотрудника"""
    POSITION_LEVELS = [
        ('director', 'Директор'),
        ('head_department', 'Начальник отдела'),
        ('employee', 'Сотрудник'),
    ]

    title = models.CharField(max_length=100, unique=True, verbose_name='Название должности')
    level = models.CharField(
        max_length=20,
        choices=POSITION_LEVELS,
        default='employee',
        verbose_name='Уровень должности'
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name='positions',
        verbose_name='Отдел'
    )

    class Meta:
        verbose_name = 'Должность'
        verbose_name_plural = 'Должности'
        ordering = ['title']
        unique_together = ['title', 'department']

    def __str__(self):
        return f'{self.title} ({self.get_level_display()})'


class Employee(models.Model):
    """Модель сотрудника"""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name='employee_profile',
        verbose_name='Пользователь'
    )
    position = models.ForeignKey(
        Position,
        on_delete=models.PROTECT,
        related_name='employees',
        verbose_name='Должность'
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name='employees',
        verbose_name='Отдел'
    )
    supervisor = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='subordinates',
        verbose_name='Руководитель'
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Телефон'
    )
    hire_date = models.DateField(
        auto_now_add=True,
        verbose_name='Дата приёма на работу'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активен'
    )

    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'
        ordering = ['user__last_name', 'user__first_name']

    def __str__(self):
        return f'{self.user.get_full_name()} - {self.position}'

    @property
    def is_director(self):
        return self.position.level == 'director'

    @property
    def is_head(self):
        return self.position.level == 'head'

    def get_subordinates(self):
        """Возвращает всех подчинённых (рекурсивно)"""
        subordinates = list(self.subordinates.all())
        for subordinate in self.subordinates.all():
            subordinates.extend(subordinate.get_subordinates())
        return subordinates