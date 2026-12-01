from django.urls import reverse
from django.test import TestCase, Client
from rest_framework.test import APIClient
from rest_framework import status
from staff.models import Employee
from .models import Task


class TaskModelAndAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()

        # Создаем начальника и работника
        self.head = Employee.objects.create_user(
            username="head", password="123", is_head=True, department="IT"
        )
        self.worker = Employee.objects.create_user(
            username="worker", password="123", is_head=False, department="IT"
        )

        # Авторизуемся как начальник
        self.client.force_authenticate(user=self.head)

    def test_create_task_api(self):
        # Тестируем создание задачи через API (POST запрос)
        data = {
            "title": "Написать тесты",
            "description": "Покрыть код тестами",
            "assignee": self.worker.id,  # Передаем ID работника
            "status": "todo",
        }
        response = self.client.post("/api/tasks/", data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)
        self.assertEqual(Task.objects.first().title, "Написать тесты")

    def test_task_validation_date(self):
        data = {
            "title": "Задача с плохой датой",
            "assignee": self.worker.id,
            "deadline": "2020-01-01",
        }
        response = self.client.post("/api/tasks/", data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_get_tasks_list(self):
        response = self.client.get("/api/tasks/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_task(self):
        task = Task.objects.create(title="Старая задача", assignee=self.worker)
        data = {"title": "Новая задача", "assignee": self.worker.id}
        response = self.client.put(f"/api/tasks/{task.id}/", data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        task.refresh_from_db()
        self.assertEqual(task.title, "Новая задача")

    def test_delete_task(self):
        task = Task.objects.create(title="Удаляемая задача", assignee=self.worker)
        response = self.client.delete(f"/api/tasks/{task.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Task.objects.count(), 0)


class TaskModelPropertiesTest(TestCase):
    def setUp(self):
        self.worker = Employee.objects.create_user(username="w1", password="123")

    def test_is_overdue_property(self):
        """Тест: правильно ли определяется просроченная задача"""
        import datetime
        from django.utils import timezone

        # Задача со сроком вчера
        yesterday = timezone.localdate() - datetime.timedelta(days=1)
        task_overdue = Task(deadline=yesterday, status="todo", assignee=self.worker)
        self.assertTrue(task_overdue.is_overdue)

        # Задача со сроком завтра
        tomorrow = timezone.localdate() + datetime.timedelta(days=1)
        task_future = Task(deadline=tomorrow, status="todo", assignee=self.worker)
        self.assertFalse(task_future.is_overdue)

        # Выполненная задача не может быть просроченной
        task_done = Task(deadline=yesterday, status="done", assignee=self.worker)
        self.assertFalse(task_done.is_overdue)


class TaskHTMLViewsTest(TestCase):
    def setUp(self):
        self.client = Client()  # Обычный клиент Django для HTML
        self.head = Employee.objects.create_user(
            username="head_html", password="123", is_head=True, department="IT"
        )
        self.client.login(username="head_html", password="123")

    def test_task_list_view(self):
        """Тест: открывается ли страница списка задач"""
        response = self.client.get(reverse("task_list"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "task/task_list.html")

    def test_task_create_view(self):
        """Тест: открывается ли страница создания задачи"""
        response = self.client.get(reverse("task_create"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "task/task_form.html")


class TaskHTMLViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = Employee.objects.create_user(username="testuser", password="123")
        self.task = Task.objects.create(title="Тестовая задача", assignee=self.user)
        self.client.login(username="testuser", password="123")

    def test_task_detail_view(self):
        """Тест: страница деталей задачи открывается"""
        response = self.client.get(reverse("task_detail", args=[self.task.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "task/task_detail.html")

    def test_task_update_view(self):
        """Тест: страница редактирования открывается"""
        # Для этого пользователь должен быть начальником или иметь права
        self.user.is_head = True
        self.user.save()
        response = self.client.get(reverse("task_update", args=[self.task.pk]))
        self.assertEqual(response.status_code, 200)


class TaskStatsAPITest(TestCase):
    """Тесты для новых эндпоинтов статистики"""

    def setUp(self):
        self.client = APIClient()
        self.head = Employee.objects.create_user(
            username="head", password="123", is_head=True, department="IT"
        )
        self.client.force_authenticate(user=self.head)

        # Создаем задачи для теста
        self.parent_task = Task.objects.create(
            title="Родитель", status="todo", assignee=self.head
        )
        self.child_task = Task.objects.create(
            title="Ребенок",
            status="in_progress",
            assignee=self.head,
            parent=self.parent_task,
        )

    def test_busy_employees_endpoint(self):
        response = self.client.get("/api/stats/busy-employees/")
        self.assertEqual(response.status_code, 200)

    def test_important_tasks_endpoint(self):
        response = self.client.get("/api/stats/important-tasks/")
        self.assertEqual(response.status_code, 200)
        # Родительская задача должна быть в списке, так как она todo, а ребенок in_progress
        self.assertEqual(len(response.data), 1)

    def test_important_report_endpoint(self):
        response = self.client.get("/api/stats/important-report/")
        self.assertEqual(response.status_code, 200)
