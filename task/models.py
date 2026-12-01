from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone
from django.db import models
from staff.models import Employee


class Task(models.Model):
    STATUS_TODO = "todo"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_DONE = "done"
    STATUS_CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (STATUS_TODO, "Не выполнено"),
        (STATUS_IN_PROGRESS, "В работе"),
        (STATUS_DONE, "Выполнено"),
        (STATUS_CANCELLED, "Отменено"),
    ]
    PRIORITY_CHOICES = [
        ("low", "Низкий"),
        ("medium", "Средний"),
        ("high", "Высокий"),
    ]

    title = models.CharField("Наименование", max_length=250)
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children",
        verbose_name="Родительская задача",
    )
    assignee = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        related_name="assigned_tasks",
        verbose_name="Исполнитель",
    )
    author = models.ForeignKey(
        Employee,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="authored_tasks",
        verbose_name="Постановщик",
    )
    deadline = models.DateField("Срок выполнения", null=True, blank=True)
    status = models.CharField(
        "Статус", max_length=20, choices=STATUS_CHOICES, default=STATUS_TODO
    )

    # дополнительные поля
    description = models.TextField("Описание", blank=True)
    priority = models.CharField(
        "Приоритет", max_length=10, choices=PRIORITY_CHOICES, default="medium"
    )
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)
    completed_at = models.DateTimeField("Выполнено в", null=True, blank=True)

    class Meta:
        verbose_name = "Поручение"
        verbose_name_plural = "Поручения"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["deadline"]),
            models.Index(fields=["assignee"]),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("task_detail", args=[self.pk])

    # ---------- Валидация ----------
    def clean(self):
        super().clean()
        errors = {}

        if self.parent_id and self.pk and self.parent_id == self.pk:
            errors["parent"] = "Поручение не может быть родителем само себе."

        if self.deadline and self.deadline < timezone.localdate():
            errors["deadline"] = "Срок выполнения не может быть в прошлом."

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        # защита от цикла через цепочку родителей
        if self.parent_id and self.pk:
            node = self.parent
            seen = set()
            while node:
                if node.pk == self.pk:
                    raise ValidationError({"parent": "Обнаружен цикл зависимостей."})
                if node.pk in seen:
                    break
                seen.add(node.pk)
                node = node.parent

        # автоcompleted_at
        if self.status == self.STATUS_DONE and not self.completed_at:
            self.completed_at = timezone.now()
        elif self.status != self.STATUS_DONE:
            self.completed_at = None

        self.full_clean()
        super().save(*args, **kwargs)

    # ---------- Свойства ----------
    @property
    def is_overdue(self) -> bool:
        if (
            self.status in (self.STATUS_DONE, self.STATUS_CANCELLED)
            or not self.deadline
        ):
            return False
        return self.deadline < timezone.localdate()

    @property
    def status_color(self) -> str:
        return {
            self.STATUS_TODO: "#e74c3c",
            self.STATUS_IN_PROGRESS: "#f39c12",
            self.STATUS_DONE: "#27ae60",
            self.STATUS_CANCELLED: "#95a5a6",
        }.get(self.status, "#7f8c8d")
