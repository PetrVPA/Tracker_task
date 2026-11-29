from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Task(models.Model):
    PRIORITY_CHOICES = [('low', 'Низкий'), ('medium', 'Средний'), ('high', 'Высокий'), ]
    STATUS_CHOICES = [('new', 'Новая'), ('in_progress', 'В работе'), ('done', 'Выполнена'), ('cancelled', 'Отменена'), ]
    title = models.CharField(max_length=200, verbose_name='Название поручения')
    description = models.TextField(blank=True, verbose_name='Описание')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='assigned_tasks', verbose_name='Исполнитель')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_tasks',
                                   verbose_name='Автор поручения')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium', verbose_name='Приоритет')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', verbose_name='Статус')
    deadline = models.DateTimeField(null=True, blank=True, verbose_name='Срок выполнения')
    is_completed = models.BooleanField(default=False, verbose_name='Выполнено')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлено')

    class Meta: ordering = ['-created_at']

    verbose_name = 'Поручение'
    verbose_name_plural = 'Поручения'

    def __str__(self):
        return f'{self.title} ({self.get_status_display()})'

    def mark_as_done(self):
        self.status = 'done'
        self.is_completed = True
        self.save(update_fields=['status', 'is_completed'])