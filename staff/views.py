from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import (ListView, DetailView,
                                  CreateView, UpdateView, DeleteView)
from django.urls import reverse_lazy
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Count, Q
from task.models import Task
from .forms import EmployeeForm
from rest_framework import viewsets
from .models import Employee
from .serializers import EmployeeSerializer, BusyEmployeeSerializer
from drf_spectacular.utils import extend_schema


class EmployeeListView(LoginRequiredMixin, ListView):
    model = Employee
    template_name = 'staff/employee_list.html'
    context_object_name = 'employees'
    paginate_by = 20

    def get_queryset(self):
        qs = Employee.objects.all()
        q = self.request.GET.get('q')
        if q:
            qs = qs.filter(Q(full_name__icontains=q) |
                           Q(position__icontains=q) |
                           Q(department__icontains=q))
        dept = self.request.GET.get('department')
        if dept:
            qs = qs.filter(department=dept)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['departments'] = (Employee.objects
                              .exclude(department='')
                              .values_list('department', flat=True)
                              .distinct().order_by('department'))
        return ctx


class EmployeeDetailView(LoginRequiredMixin, DetailView):
    model = Employee
    template_name = 'staff/employee_detail.html'
    context_object_name = 'employee'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['tasks'] = (self.object.assigned_tasks
                        .select_related('parent')
                        .order_by('-created_at')[:20])
        return ctx


class EmployeeCreateView(LoginRequiredMixin, CreateView):
    model = Employee
    form_class = EmployeeForm
    template_name = 'staff/employee_form.html'

    def form_valid(self, form):
        from django.contrib import messages
        response = super().form_valid(form)
        messages.success(self.request, 'Сотрудник добавлен.')
        return response


class EmployeeUpdateView(LoginRequiredMixin, UpdateView):
    model = Employee
    form_class = EmployeeForm
    template_name = 'staff/employee_form.html'

    def form_valid(self, form):
        from django.contrib import messages
        response = super().form_valid(form)
        messages.success(self.request, 'Данные сотрудника обновлены.')
        return response


class EmployeeDeleteView(LoginRequiredMixin, DeleteView):
    model = Employee
    template_name = 'staff/employee_confirm_delete.html'
    success_url = reverse_lazy('employee_list')

@extend_schema(tags=['Сотрудники'])
class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer

    """
        API для работы с сотрудниками.
        Позволяет создавать, просматривать, редактировать и удалять профили сотрудников.
        """
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer

    @extend_schema(summary="Получить список сотрудников", description="Возвращает список всех сотрудников в системе")
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(summary="Создать нового сотрудника")
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(summary="Получить детали сотрудника")
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(summary="Обновить данные сотрудника")
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(summary="Удалить сотрудника")
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class BusyEmployeesView(APIView):
    """
    Специальный эндпоинт: список сотрудников, отсортированный
    по количеству активных задач.
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Занятые сотрудники",
        description="Возвращает список сотрудников, отсортированный по количеству активных задач"
    )

    def get(self, request):
        # Активные задачи — это те, которые еще не выполнены и не отменены
        active_statuses = [Task.STATUS_TODO, Task.STATUS_IN_PROGRESS]

        # Делаем сложный запрос к БД:
        # Берем сотрудников, считаем их задачи с нужным статусом
        # и сортируем по убыванию этого количества
        employees = Employee.objects.annotate(
            active_tasks_count=Count(
                'assigned_tasks',
                filter=Q(assigned_tasks__status__in=active_statuses)
            )
        ).order_by('-active_tasks_count')

        # Передаем в сериализатор
        serializer = BusyEmployeeSerializer(employees, many=True)
        return Response(serializer.data)