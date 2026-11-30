from django.core.management import BaseCommand
from django.contrib.auth.models import User
from staff.models import Employee


class Command(BaseCommand):
    help = 'Создание суперпользователя с профилем сотрудника'

    def handle(self, *args, **kwargs):
        # 1. Данные для входа (логин, пароль) и ФИО
        username = 'admin'  # Логин для входа
        password = '12345'  # Пароль
        email = 'meteor@mail.ru'  # Email

        # 2. Проверяем, нет ли уже такого пользователя
        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.WARNING(f'Пользователь {username} уже существует!'))
            return

        # 3. Создаем аккаунт User (в нем хранится пароль и права)
        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password
        )

        # 4. Создаем профиль Employee и привязываем к только что созданному User
        Employee.objects.create(
            user=user,  # <-- Привязка к аккаунту
            full_name='Петр',  # Ваше поле ФИО
            position='Администратор',  # Должность (обязательное поле)
            email=email,  # Email в модели сотрудника
            is_head=True,  # Сделать его начальником отдела
            department='IT'  # Отдел
        )

        self.stdout.write(self.style.SUCCESS(f'Суперпользователь {username} и его профиль сотрудника успешно созданы!'))