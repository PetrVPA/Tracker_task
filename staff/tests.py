from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

from .forms import EmployeeForm
from .models import Employee

class EmployeeModelTest(TestCase):
    """Тесты бизнес-логики модели"""

    def test_employee_str(self):
        """Тест: проверка строкового представления (__str__)"""
        emp = Employee(full_name='Тестов Тест', position='Тестировщик')
        self.assertEqual(str(emp), 'Тестов Тест - Тестировщик')

    def test_short_name_property(self):
        """Тест: свойство short_name (возвращает 'Фамилия И.')"""
        emp = Employee(full_name='Иванов Иван Иванович')
        self.assertEqual(emp.short_name, 'Иванов И.')

        # Если имя не из двух слов, возвращается как есть
        emp2 = Employee(full_name='Иван')
        self.assertEqual(emp2.short_name, 'Иван')

    def test_is_department_head(self):
        """Тест: проверка, является ли сотрудник начальником"""
        head = Employee(is_head=True, is_active=True)
        self.assertTrue(head.is_department_head)

        not_head = Employee(is_head=False, is_active=True)
        self.assertFalse(not_head.is_department_head)


class EmployeeAPITest(TestCase):
    def setUp(self):
        """Выполняется перед каждым тестом. Создаем админа для авторизации."""
        self.client = APIClient()
        # Создаем начальника, который будет дергать API
        self.admin = Employee.objects.create_superuser(
            username='admin_test',
            password='password123',
            full_name='Админ Админов',
            position='Директор'
        )
        # Авторизуемся в API
        self.client.force_authenticate(user=self.admin)

    def test_get_employees_list(self):
        """Тест: получение списка сотрудников"""
        response = self.client.get('/api/employees/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)  # Только созданный нами админ

    def test_create_employee_api(self):
        """Тест: создание сотрудника через API"""
        data = {
            'username': 'worker1',
            'password': 'somepassword123',
            'full_name': 'Иванов Иван',
            'position': 'Менеджер',
            'department': 'Продажи',
            'is_head': False
        }
        response = self.client.post('/api/employees/', data)

        # Проверяем, что вернулся статус 201 Created
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        # Проверяем, что в базе стало 2 сотрудника
        self.assertEqual(Employee.objects.count(), 2)

        # Проверяем данные созданного сотрудника
        new_worker = Employee.objects.get(username='worker1')
        self.assertEqual(new_worker.full_name, 'Иванов Иван')
        self.assertEqual(new_worker.department, 'Продажи')

    def test_retrieve_employee_detail(self):
        """Тест: получение деталей конкретного сотрудника"""
        # Создаем обычного работника
        worker = Employee.objects.create_user(
            username='worker2', password='123', full_name='Петров Петр'
        )
        # Делаем GET запрос к его карточке
        response = self.client.get(f'/api/employees/{worker.id}/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['full_name'], 'Петров Петр')

    def test_update_employee_api(self):
        """Тест: обновление данных сотрудника (PUT/PATCH)"""
        worker = Employee.objects.create_user(
            username='worker3', password='123', position='Стажер'
        )

        # Меняем должность
        data = {
            'username': 'worker3',
            'full_name': 'Сидоров Сидор',
            'position': 'Ведущий специалист',
            'department': 'Разработка'
        }
        response = self.client.put(f'/api/employees/{worker.id}/', data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Обновляем данные из базы и проверяем
        worker.refresh_from_db()
        self.assertEqual(worker.position, 'Ведущий специалист')
        self.assertEqual(worker.full_name, 'Сидоров Сидор')

    def test_delete_employee_api(self):
        """Тест: удаление сотрудника"""
        worker = Employee.objects.create_user(username='worker4', password='123')

        response = self.client.delete(f'/api/employees/{worker.id}/')

        # При успешном удалении DRF возвращает 204 No Content
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Employee.objects.count(), 1)  # Остался только админ

class StaffFormsTest(TestCase):
    def test_employee_form_valid(self):
        """Тест: форма валидна, если все поля заполнены правильно"""
        form_data = {
            'username': 'new_user',
            'full_name': 'Новый Сотрудник',
            'position': 'Менеджер',
            'department': 'IT',
            'password': 'securepassword123',
            'password_confirm': 'securepassword123',
        }
        form = EmployeeForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_employee_form_passwords_mismatch(self):
        """Тест: форма невалидна, если пароли не совпадают"""
        form_data = {
            'username': 'new_user',
            'full_name': 'Новый Сотрудник',
            'position': 'Менеджер',
            'password': 'password123',
            'password_confirm': 'different_password',
        }
        form = EmployeeForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password_confirm', form.errors)

    def test_employee_form_head_without_department(self):
        """Тест: начальник обязан иметь отдел"""
        form_data = {
            'username': 'new_head',
            'full_name': 'Новый Начальник',
            'position': 'Директор',
            'is_head': True,
            'password': 'password123',
            'password_confirm': 'password123',
        }
        form = EmployeeForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('department', form.errors) # Ошибка должна быть в поле department


