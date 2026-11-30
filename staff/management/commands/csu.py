from django.core.management import BaseCommand
from staff.models import Employee

class Command(BaseCommand):
    help = 'Создание суперпользователя'

    def handle(self, *args, **kwargs):
        if Employee.objects.filter(username='admin').exists():
            self.stdout.write(self.style.WARNING('Пользователь admin уже существует'))
            return
        

        Employee.objects.create_superuser(
            username='admin',
            email='meteor@mail.ru',
            password='12345',
            full_name='Петр Вацко',
            position='Администратор',
            department='IT',
            is_head=True
        )
        self.stdout.write(self.style.SUCCESS('Суперпользователь создан!'))