from django.core.management.base import BaseCommand
from django.utils import timezone
from decimal import Decimal
from webAppPatterns.models import Client, Designer, DesignProject, Project


class Command(BaseCommand):
    help = 'Создает тестовые данные для проектов'

    def handle(self, *args, **options):
        self.stdout.write('Создание тестовых данных...')

        # Создаем клиентов
        clients = [
            Client.objects.create(
                full_name='Иван Петров',
                email='ivan@example.com',
                phone='+7 (999) 123-45-67',
                status='active'
            ),
            Client.objects.create(
                full_name='Елена Сидорова',
                email='elena@example.com',
                phone='+7 (999) 234-56-78',
                status='active'
            ),
            Client.objects.create(
                full_name='Михаил Иванов',
                email='mikhail@example.com',
                phone='+7 (999) 345-67-89',
                status='lead'
            ),
        ]
        self.stdout.write(f'Создано клиентов: {len(clients)}')

        # Создаем дизайнеров
        designers = [
            Designer.objects.create(
                full_name='Анна Смирнова',
                email='anna@example.com',
                phone='+7 (999) 456-78-90',
                role='senior_designer',
                status='active'
            ),
            Designer.objects.create(
                full_name='Дмитрий Козлов',
                email='dmitry@example.com',
                phone='+7 (999) 567-89-01',
                role='designer',
                status='active'
            ),
        ]
        self.stdout.write(f'Создано дизайнеров: {len(designers)}')

        # Создаем DesignProject (для BPMN)
        design_projects = [
            DesignProject.objects.create(
                title='Дизайн-проект квартиры на Ленинском',
                client=clients[0],
                designer=designers[0],
                status='BRIEFING',
                budget=Decimal('2500000'),
                brief_data={
                    'area': 75,
                    'styles': ['Современный', 'Минимализм'],
                    'colors': ['Бежевый', 'Серый']
                }
            ),
            DesignProject.objects.create(
                title='Дизайн-проект загородного дома',
                client=clients[1],
                designer=designers[0],
                status='IN_PROGRESS',
                budget=Decimal('5000000'),
                brief_data={
                    'area': 200,
                    'styles': ['Скандинавский', 'Эко'],
                    'colors': ['Белый', 'Дерево']
                }
            ),
            DesignProject.objects.create(
                title='Дизайн-проект офиса',
                client=clients[2],
                designer=designers[1],
                status='DRAFT',
                budget=Decimal('1500000'),
                brief_data={
                    'area': 120,
                    'styles': ['Лофт', 'Индустриальный'],
                    'colors': ['Серый', 'Черный', 'Красный']
                }
            ),
            DesignProject.objects.create(
                title='Дизайн-проект ресторана',
                client=clients[0],
                designer=designers[1],
                status='COMPLETED',
                budget=Decimal('8000000'),
                completed_at=timezone.now(),
                brief_data={
                    'area': 350,
                    'styles': ['Классический', 'Ар-деко'],
                    'colors': ['Золотой', 'Бордовый', 'Бежевый']
                }
            ),
        ]
        self.stdout.write(f'Создано DesignProject: {len(design_projects)}')

        # Создаем обычные Project (для обратной совместимости)
        projects = [
            Project.objects.create(
                title='Ремонт квартиры',
                client=clients[0],
                designer=designers[0],
                status='in_progress',
                budget='2000000'
            ),
            Project.objects.create(
                title='Отделка дома',
                client=clients[1],
                designer=designers[1],
                status='completed',
                budget='3500000'
            ),
        ]
        self.stdout.write(f'Создано Project: {len(projects)}')

        # Статистика
        self.stdout.write(self.style.SUCCESS(
            f'\nТестовые данные успешно созданы!\n'
            f'Всего DesignProject: {DesignProject.objects.count()}\n'
            f'Всего Project: {Project.objects.count()}\n'
            f'Всего клиентов: {Client.objects.count()}\n'
            f'Всего дизайнеров: {Designer.objects.count()}'
        ))