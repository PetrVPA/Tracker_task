from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import (ListView, DetailView, CreateView,
                                  UpdateView, DeleteView)
from django.urls import reverse_lazy
from django.db.models import Q
from django.shortcuts import redirect
from django.contrib import messages
from drf_spectacular.utils import extend_schema

from .forms import TaskForm
from rest_framework import viewsets
from .models import Task
from .serializers import TaskSerializer

class TaskListView(LoginRequiredMixin, ListView):
    model = Task
    template_name = 'task/task_list.html'
    context_object_name = 'tasks'
    paginate_by = 20

    def get_queryset(self):
        qs = Task.objects.select_related('assignee', 'parent').all()
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        q = self.request.GET.get('q')
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        overdue = self.request.GET.get('overdue')
        if overdue == '1':
            qs = qs.filter(deadline__lt=__import__('django.utils.timezone', fromlist=['localdate']).localdate(),
                           status__in=[Task.STATUS_TODO, Task.STATUS_IN_PROGRESS])
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['status_choices'] = Task.STATUS_CHOICES
        return ctx


class TaskDetailView(LoginRequiredMixin, DetailView):
    model = Task
    template_name = 'task/task_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['children'] = self.object.children.select_related('assignee')
        return ctx


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'task/task_form.html'

    def get_initial(self):
        initial = super().get_initial()
        parent_id = self.request.GET.get('parent')
        if parent_id and Task.objects.filter(pk=parent_id).exists():
            initial['parent'] = parent_id
        return initial

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Поручение создано.')
        return response


class TaskUpdateView(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'task/task_form.html'

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Поручение обновлено.')
        return response


class TaskDeleteView(LoginRequiredMixin, DeleteView):
    model = Task
    template_name = 'task/task_confirm_delete.html'
    success_url = reverse_lazy('task_list')


# Быстрая смена статуса кнопкой из списка
def change_status(request, pk, status):
    if request.method != 'POST':
        return redirect('task_list')
    task = Task.objects.filter(pk=pk).first()
    if not task or status not in dict(Task.STATUS_CHOICES):
        messages.error(request, 'Недопустимый статус.')
        return redirect('task_list')
    task.status = status
    task.save()
    messages.success(request, f'Статус «{task.get_status_display()}» установлен.')
    return redirect(request.META.get('HTTP_REFERER', 'task_list'))

@extend_schema(tags=['Задачи'])
class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    def get_queryset(self):
        user = self.request.user
        # Если это начальник — показываем задачи его отдела
        if user.is_head:
            return Task.objects.filter(department=user.department)
        # Если работник — только его задачи
        return Task.objects.filter(assignee=user)

    @extend_schema(summary="Получить список задач", description="Возвращает список всех доступных задач")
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
