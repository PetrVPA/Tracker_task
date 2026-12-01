from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)
from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.contrib import messages

from staff.models import Employee
from staff.serializers import BusyEmployeeSerializer
from .forms import TaskForm
from rest_framework import viewsets

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema
from .serializers import TaskSerializer, ImportantTaskReportSerializer
from .models import Task


class TaskListView(LoginRequiredMixin, ListView):
    model = Task
    template_name = "task/task_list.html"
    context_object_name = "tasks"
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user

        # 1. Если это суперпользователь (Админ) — он видит ВСЕ задачи
        if user.is_superuser:
            return Task.objects.all().select_related("assignee", "parent")

        # 2. Если это начальник отдела — он видит задачи своего отдела
        elif user.is_head:
            return Task.objects.filter(
                assignee__department=user.department
            ).select_related("assignee", "parent")

        # 3. Если это обычный работник — он видит ТОЛЬКО СВОИ задачи
        else:
            return Task.objects.filter(assignee=user).select_related(
                "assignee", "parent"
            )


class TaskDetailView(LoginRequiredMixin, DetailView):
    model = Task
    template_name = "task/task_detail.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["children"] = self.object.children.select_related("assignee")
        return ctx


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = "task/task_form.html"

    def get_initial(self):
        initial = super().get_initial()
        parent_id = self.request.GET.get("parent")
        if parent_id and Task.objects.filter(pk=parent_id).exists():
            initial["parent"] = parent_id
        return initial

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Поручение создано.")
        return response


class TaskUpdateView(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = "task/task_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Поручение обновлено.")
        return response


class TaskDeleteView(LoginRequiredMixin, DeleteView):
    model = Task
    template_name = "task/task_confirm_delete.html"
    success_url = reverse_lazy("task_list")


# Быстрая смена статуса кнопкой из списка
def change_status(request, pk, status):
    if request.method != "POST":
        return redirect("task_list")
    task = Task.objects.filter(pk=pk).first()
    if not task or status not in dict(Task.STATUS_CHOICES):
        messages.error(request, "Недопустимый статус.")
        return redirect("task_list")
    task.status = status
    task.save()
    messages.success(request, f"Статус «{task.get_status_display()}» установлен.")
    return redirect(request.META.get("HTTP_REFERER", "task_list"))


@extend_schema(tags=["Задачи"])
class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    def get_queryset(self):
        user = self.request.user

        if user.is_superuser:
            return Task.objects.all()
        elif user.is_head:
            return Task.objects.filter(assignee__department=user.department)
        return Task.objects.filter(assignee=user)

    @extend_schema(
        summary="Получить список задач",
        description="Возвращает список всех доступных задач",
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(summary="Создать новую задачу")
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(summary="Получить детали задачи")
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(summary="Обновить задачу")
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(summary="Удалить задачу")
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class ImportantTasksView(APIView):
    """
    Специальный эндпоинт: возвращает задачи, которые не взяты в работу,
    но от которых зависят другие задачи, взятые в работу.
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Важные задачи (блокирующие)",
        description="Возвращает родительские задачи в статусе 'Не выполнено', у которых есть дочерние задачи в статусе 'В работе'.",
    )
    def get(self, request):
        # Находим задачи, у которых:
        # 1. Статус — 'Не выполнено' (todo)
        # 2. Есть дочерние задачи (children) со статусом 'В работе' (in_progress)
        important_tasks = Task.objects.filter(
            status=Task.STATUS_TODO, children__status=Task.STATUS_IN_PROGRESS
        ).distinct()  # distinct() нужен, чтобы не было дубликатов, если у задачи несколько детей в работе

        # Применяем вашу логику фильтрации по ролям (чтобы работник не видел чужие задачи)
        user = request.user
        if not user.is_superuser:
            if user.is_head:
                important_tasks = important_tasks.filter(
                    assignee__department=user.department
                )
            else:
                important_tasks = important_tasks.filter(assignee=user)

        serializer = TaskSerializer(important_tasks, many=True)
        return Response(serializer.data)


class SuggestAssigneeView(APIView):
    """
    Специальный эндпоинт: предлагает сотрудника, который может взять задачу.
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Поиск лучшего исполнителя для задачи",
        description="Возвращает наиболее подходящего сотрудника для назначения на задачу.",
    )
    def get(self, request, task_id):
        try:
            task = Task.objects.get(pk=task_id)
        except Task.DoesNotExist:
            return Response({"error": "Задача не найдена"}, status=404)

        active_statuses = [Task.STATUS_TODO, Task.STATUS_IN_PROGRESS]

        # 1. Находим наименее загруженного сотрудника (по всем активным задачам)
        employees_with_load = (
            Employee.objects.filter(is_active=True)
            .annotate(
                active_tasks_count=Count(
                    "assigned_tasks",
                    filter=Q(assigned_tasks__status__in=active_statuses),
                )
            )
            .order_by("active_tasks_count")
        )

        if not employees_with_load.exists():
            return Response({"error": "Нет доступных сотрудников"}, status=404)

        least_loaded_emp = employees_with_load.first()
        min_load = least_loaded_emp.active_tasks_count

        # 2. Проверяем родительскую задачу (если она есть)
        if task.parent and task.parent.assignee:
            parent_assignee = task.parent.assignee
            # Находим его загруженность в нашем списке
            parent_emp_data = employees_with_load.filter(pk=parent_assignee.pk).first()

            if parent_emp_data:
                parent_load = parent_emp_data.active_tasks_count
                # Если разница между его загрузкой и минимальной <= 2, выбираем его
                if parent_load <= min_load + 2:
                    return Response(BusyEmployeeSerializer(parent_emp_data).data)

        # 3. Если родительского исполнителя нет или он перегружен — отдаем наименее загруженного
        return Response(BusyEmployeeSerializer(least_loaded_emp).data)


class ImportantTasksReportView(APIView):
    """
    Возвращает список важных задач, срок и ФИО рекомендованного сотрудника.
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Отчет: Важные задачи и рекомендованные исполнители",
        responses={200: ImportantTaskReportSerializer(many=True)},
    )
    def get(self, request):
        active_statuses = [Task.STATUS_TODO, Task.STATUS_IN_PROGRESS]

        # 1. Находим важные задачи (те, что не взяты в работу, но блокируют другие)
        important_tasks = Task.objects.filter(
            status=Task.STATUS_TODO, children__status=Task.STATUS_IN_PROGRESS
        ).distinct()

        # Применяем фильтрацию по ролям (как мы делали раньше)
        user = request.user
        if not user.is_superuser:
            if user.is_head:
                important_tasks = important_tasks.filter(
                    assignee__department=user.department
                )
            else:
                important_tasks = important_tasks.filter(assignee=user)

        result_data = []

        # 2. Для каждой важной задачи ищем рекомендованного сотрудника
        for task in important_tasks:
            # Получаем список сотрудников с их загрузкой
            employees_with_load = (
                Employee.objects.filter(is_active=True)
                .annotate(
                    active_tasks_count=Count(
                        "assigned_tasks",
                        filter=Q(assigned_tasks__status__in=active_statuses),
                    )
                )
                .order_by("active_tasks_count")
            )

            if not employees_with_load.exists():
                continue

            least_loaded_emp = employees_with_load.first()
            min_load = least_loaded_emp.active_tasks_count
            recommended_emp = least_loaded_emp

            # Логика с родительской задачей
            if task.parent and task.parent.assignee:
                parent_emp = employees_with_load.filter(
                    pk=task.parent.assignee.pk
                ).first()
                if parent_emp and parent_emp.active_tasks_count <= min_load + 2:
                    recommended_emp = parent_emp

            # Добавляем в список результат
            result_data.append(
                {
                    "title": task.title,
                    "deadline": task.deadline,
                    "recommended_assignee": recommended_emp,
                }
            )

        # 3. Отдаем отформатированный JSON
        serializer = ImportantTaskReportSerializer(result_data, many=True)
        return Response(serializer.data)
