from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random
from decimal import Decimal
from faker import Faker

from webAppPatterns.models import (
    Client, Designer, Application, Brief, Project, Room, Moodboard,
    AIGeneration, File, Task, Message, Contract, Payment, DesignProject, WorkflowTask
)

fake = Faker('ru_RU')

# Константы для выбора значений
CLIENT_STATUSES = ['active', 'inactive', 'lead']
DESIGNER_ROLES = ['designer', 'senior_designer', 'art_director', 'manager']
DESIGNER_STATUSES = ['active', 'inactive', 'on_leave']
PROPERTY_TYPES = ['apartment', 'house', 'office', 'commercial']
APPLICATION_STATUSES = ['new', 'in_review', 'approved', 'rejected']
ROOM_TYPES = ['living', 'bedroom', 'kitchen', 'bathroom', 'office', 'whole']
PROJECT_STATUSES = ['draft', 'in_progress', 'review', 'completed', 'cancelled']
DESIGN_PROJECT_STATUSES = ['DRAFT', 'BRIEFING', 'CONCEPT_READY', 'LAYOUT_READY', 'IN_PROGRESS', 'READY_FOR_FURTHER',
                           'COMPLETED', 'CANCELLED']
DESIGN_PAYMENT_STATUSES = ['NOT_PAID', 'AWAITING', 'PAID', 'CONFIRMED', 'OVERDUE']
FILE_TYPES = ['image', 'document', 'contract', 'drawing', 'presentation', 'invoice']
TASK_STATUSES = ['pending', 'in_progress', 'completed', 'overdue']
SENDER_TYPES = ['client', 'designer', 'system']
CONTRACT_STATUSES = ['draft', 'sent', 'signed', 'cancelled']
PAYMENT_METHODS = ['cash', 'card', 'bank_transfer', 'online']
PAYMENT_STATUSES = ['pending', 'paid', 'failed', 'refunded']

# Стили и цвета для брифов
STYLES_LIST = [
    'Минимализм', 'Скандинавский', 'Лофт', 'Классический', 'Модерн',
    'Прованс', 'Хай-тек', 'Эклектика', 'Бохо', 'Ар-деко'
]

COLORS_LIST = [
    'Белый', 'Бежевый', 'Серый', 'Черный', 'Синий', 'Зеленый',
    'Желтый', 'Терракотовый', 'Бирюзовый', 'Лавандовый'
]


def generate_clients(n=50):
    """Генерация клиентов"""
    clients = []
    end_date = timezone.now()
    start_date = end_date - timedelta(days=730)  # 2 года назад

    for i in range(n):
        client = Client(
            full_name=fake.name(),
            email=fake.email(),
            phone=fake.phone_number(),
            registration_date=fake.date_time_between(start_date=start_date, end_date=end_date),
            status=random.choice(CLIENT_STATUSES)
        )
        client.save()
        clients.append(client)
    return clients


def generate_designers(n=20):
    """Генерация дизайнеров"""
    designers = []
    for i in range(n):
        designer = Designer(
            full_name=fake.name(),
            email=fake.email(),
            phone=fake.phone_number(),
            role=random.choice(DESIGNER_ROLES),
            status=random.choice(DESIGNER_STATUSES)
        )
        designer.save()
        designers.append(designer)
    return designers


def generate_design_projects(clients, designers, n=30):
    """Генерация DesignProject для BPMN"""
    design_projects = []
    end_date = timezone.now()
    start_date = end_date - timedelta(days=365)

    for i in range(n):
        client = random.choice(clients)
        designer = random.choice(designers) if random.random() > 0.2 else None

        status = random.choice(DESIGN_PROJECT_STATUSES)
        payment_status = random.choice(DESIGN_PAYMENT_STATUSES)

        created_at = fake.date_time_between(start_date=start_date, end_date=end_date)
        completed_at = None

        if status == 'COMPLETED':
            completed_at = created_at + timedelta(days=random.randint(30, 180))

        # Генерируем данные для этапов
        brief_data = {
            'area': random.randint(30, 300),
            'room_type': random.choice(ROOM_TYPES),
            'styles': ', '.join(random.sample(STYLES_LIST, k=random.randint(2, 4))),
            'colors': ', '.join(random.sample(COLORS_LIST, k=random.randint(2, 4))),
            'functionality': fake.text(max_nb_chars=300),
            'budget': random.randint(500, 5000) * 1000
        }

        concept_data = {
            'concept_name': fake.sentence(nb_words=3),
            'main_idea': fake.sentence(nb_words=10),
            'color_palette': random.sample(COLORS_LIST, k=random.randint(3, 5)),
            'materials': ['Дуб', 'МДФ', 'Текстиль', 'Стекло', 'Металл'][:random.randint(2, 4)]
        }

        layout_data = {
            'rooms': [],
            'total_area': 0
        }

        # Добавляем комнаты
        num_rooms = random.randint(2, 6)
        total_area = 0
        for r in range(num_rooms):
            room_area = random.randint(10, 50)
            total_area += room_area
            layout_data['rooms'].append({
                'name': random.choice(['Гостиная', 'Спальня', 'Кухня', 'Ванная', 'Кабинет', 'Детская', 'Прихожая']),
                'area': room_area,
                'parameters': f"Ширина: {random.randint(3, 8)}м, Длина: {random.randint(4, 10)}м"
            })
        layout_data['total_area'] = total_area

        budget = Decimal(random.randint(1000000, 10000000))
        payment_amount = budget * Decimal(random.uniform(0.3, 1.0))

        project = DesignProject(
            title=fake.catch_phrase(),
            client=client,
            designer=designer,
            status=status,
            budget=budget,
            created_at=created_at,
            completed_at=completed_at,
            brief_data=brief_data,
            concept_data=concept_data,
            layout_data=layout_data,
            payment_amount=payment_amount,
            payment_status=payment_status
        )
        project.save()
        design_projects.append(project)

    return design_projects


def generate_applications(clients, n=100):
    """Генерация заявок"""
    applications = []
    end_date = timezone.now()
    start_date = end_date - timedelta(days=547)  # 1.5 года назад

    for i in range(n):
        client = random.choice(clients)
        application = Application(
            client=client,
            type_of_property=random.choice(PROPERTY_TYPES),
            area=random.randint(30, 300),
            budget=f"{random.randint(500, 5000)} тыс. руб." if random.random() > 0.3 else None,
            description=fake.text(max_nb_chars=200),
            status=random.choice(APPLICATION_STATUSES),
            created_at=fake.date_time_between(start_date=start_date, end_date=end_date)
        )
        application.save()
        applications.append(application)
    return applications


def generate_briefs(applications, clients):
    """Генерация брифов (1 к 1 с заявками, но не для всех)"""
    briefs = []
    # Создаем брифы только для 70% заявок
    selected_applications = random.sample(applications, k=int(len(applications) * 0.7))

    for application in selected_applications:
        # Дата создания брифа - от даты заявки до текущего момента
        start_date = application.created_at
        end_date = timezone.now()

        brief = Brief(
            application=application,
            client=application.client,
            area=random.randint(30, 300),
            room_type=random.choice(ROOM_TYPES),
            styles=', '.join(random.sample(STYLES_LIST, k=random.randint(2, 4))),
            colors=', '.join(random.sample(COLORS_LIST, k=random.randint(2, 4))),
            functionality=fake.text(max_nb_chars=300),
            budget=f"{random.randint(500, 5000)} тыс. руб.",
            created_at=fake.date_time_between(start_date=start_date, end_date=end_date)
        )
        brief.save()
        briefs.append(brief)
    return briefs


def generate_projects(clients, designers, applications, briefs, n=80):
    """Генерация проектов"""
    projects = []
    existing_apps = set()
    existing_briefs = set()
    end_date = timezone.now()
    start_date = end_date - timedelta(days=365)  # 1 год назад

    for i in range(n):
        client = random.choice(clients)
        designer = random.choice(designers) if random.random() > 0.2 else None

        # Связь с заявкой (1:1, не повторяем)
        application = None
        available_apps = [app for app in applications if app.id not in existing_apps]
        if available_apps and random.random() > 0.3:
            application = random.choice(available_apps)
            existing_apps.add(application.id)

        # Связь с брифом (1:1)
        brief = None
        available_briefs = [br for br in briefs if br.id not in existing_briefs]
        if available_briefs and random.random() > 0.3:
            brief = random.choice(available_briefs)
            existing_briefs.add(brief.id)

        created_at = fake.date_time_between(start_date=start_date, end_date=end_date)
        completed_at = None
        status = random.choice(PROJECT_STATUSES)

        if status == 'completed':
            completed_at = created_at + timedelta(days=random.randint(30, 180))

        project = Project(
            client=client,
            designer=designer,
            application=application,
            brief=brief,
            title=fake.catch_phrase(),
            status=status,
            created_at=created_at,
            completed_at=completed_at,
            budget=f"{random.randint(1000, 10000)} тыс. руб." if random.random() > 0.3 else None
        )
        project.save()
        projects.append(project)

    return projects


def generate_rooms(projects):
    """Генерация помещений (2-5 помещений на проект)"""
    rooms = []
    for project in projects:
        num_rooms = random.randint(2, 5)
        for i in range(num_rooms):
            room = Room(
                project=project,
                name=f"{random.choice(['Гостиная', 'Спальня', 'Кухня', 'Ванная', 'Кабинет', 'Детская'])} {i + 1}",
                area=random.randint(10, 50),
                parameters=f"Ширина: {random.randint(3, 8)}м, Длина: {random.randint(4, 10)}м, Высота: {random.uniform(2.5, 3.5):.1f}м"
            )
            room.save()
            rooms.append(room)
    return rooms


def generate_moodboards(projects):
    """Генерация мудбордов (1-3 на проект)"""
    moodboards = []
    for project in projects:
        num_moodboards = random.randint(1, 3)
        end_date = timezone.now()

        for i in range(num_moodboards):
            moodboard = Moodboard(
                project=project,
                title=fake.sentence(nb_words=3),
                description=fake.text(max_nb_chars=200),
                image_url=fake.image_url(),
                created_at=fake.date_time_between(start_date=project.created_at, end_date=end_date)
            )
            moodboard.save()
            moodboards.append(moodboard)
    return moodboards


def generate_ai_generations(projects):
    """Генерация AI-результатов (0-2 на проект)"""
    ai_generations = []
    generation_types = ['concept', 'layout', 'color', 'furniture']
    end_date = timezone.now()

    for project in projects:
        num_generations = random.randint(0, 2)
        for i in range(num_generations):
            ai_gen = AIGeneration(
                project=project,
                generation_type=random.choice(generation_types),
                input_data=fake.text(max_nb_chars=150),
                result=fake.text(max_nb_chars=500),
                created_at=fake.date_time_between(start_date=project.created_at, end_date=end_date)
            )
            ai_gen.save()
            ai_generations.append(ai_gen)
    return ai_generations


def generate_files(projects, designers):
    """Генерация файлов (3-10 на проект)"""
    files = []
    end_date = timezone.now()

    for project in projects:
        num_files = random.randint(3, 10)
        for i in range(num_files):
            file = File(
                project=project,
                uploaded_by=random.choice(designers) if designers and random.random() > 0.3 else None,
                file_name=fake.file_name(extension=random.choice(['pdf', 'jpg', 'png', 'docx', 'dwg'])),
                file_type=random.choice(FILE_TYPES),
                url=fake.url(),
                created_at=fake.date_time_between(start_date=project.created_at, end_date=end_date)
            )
            file.save()
            files.append(file)
    return files


def generate_tasks(projects, designers):
    """Генерация задач (2-8 на проект)"""
    tasks = []
    for project in projects:
        num_tasks = random.randint(2, 8)
        for i in range(num_tasks):
            created_at = fake.date_time_between(start_date=project.created_at, end_date=timezone.now())
            deadline = created_at + timedelta(days=random.randint(7, 60))

            task = Task(
                project=project,
                assigned_to=random.choice(designers) if designers and random.random() > 0.2 else None,
                title=fake.sentence(nb_words=4),
                description=fake.text(max_nb_chars=200),
                status=random.choice(TASK_STATUSES),
                deadline=deadline,
                created_at=created_at
            )
            task.save()
            tasks.append(task)
    return tasks


def generate_messages(projects, clients, designers):
    """Генерация сообщений (5-20 на проект)"""
    messages = []
    for project in projects:
        num_messages = random.randint(5, 20)
        end_date = timezone.now()

        for i in range(num_messages):
            sender_type = random.choice(SENDER_TYPES)
            if sender_type == 'client':
                sender_id = project.client.id
            elif sender_type == 'designer' and project.designer:
                sender_id = project.designer.id
            else:
                sender_id = random.choice(designers).id if designers else 1
                sender_type = 'designer'

            message = Message(
                project=project,
                sender_id=sender_id,
                sender_type=sender_type,
                text=fake.text(max_nb_chars=300),
                attachment_url=fake.url() if random.random() > 0.7 else None,
                sent_at=fake.date_time_between(start_date=project.created_at, end_date=end_date)
            )
            message.save()
            messages.append(message)
    return messages


def generate_contracts(projects):
    """Генерация договоров (только для проектов в работе или уже завершенных)"""
    contracts = []
    eligible_projects = [p for p in projects if p.status in ['in_progress', 'review', 'completed']]

    for project in eligible_projects:
        if random.random() > 0.3:
            created_at = fake.date_time_between(start_date=project.created_at, end_date=timezone.now())
            signed_at = None
            status = random.choice(CONTRACT_STATUSES)

            if status == 'signed':
                signed_at = created_at + timedelta(days=random.randint(1, 14))

            contract = Contract(
                project=project,
                contract_number=fake.bothify(text='CONT-####-???'),
                status=status,
                file_url=fake.url(),
                created_at=created_at,
                signed_at=signed_at
            )
            contract.save()
            contracts.append(contract)
    return contracts


def generate_payments(projects, contracts):
    """Генерация оплат (1-5 на проект с договором)"""
    payments = []
    for contract in contracts:
        if contract.status == 'signed' and contract.signed_at:
            num_payments = random.randint(1, 5)
            total_amount = Decimal(random.randint(100000, 1000000))
            remaining = total_amount

            for i in range(num_payments):
                if i == num_payments - 1:
                    amount = remaining
                else:
                    amount = total_amount * Decimal(random.uniform(0.1, 0.5))
                    remaining -= amount

                paid_at = contract.signed_at + timedelta(days=random.randint(1, 90))

                payment = Payment(
                    project=contract.project,
                    contract=contract,
                    amount=amount.quantize(Decimal('0.01')),
                    payment_method=random.choice(PAYMENT_METHODS),
                    status='paid',
                    paid_at=paid_at,
                    created_at=contract.created_at + timedelta(days=random.randint(1, 100))
                )
                payment.save()
                payments.append(payment)
    return payments


class Command(BaseCommand):
    help = 'Заполняет базу данных тестовыми данными'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clients',
            type=int,
            default=50,
            help='Количество клиентов для создания'
        )
        parser.add_argument(
            '--projects',
            type=int,
            default=80,
            help='Количество проектов для создания'
        )
        parser.add_argument(
            '--design-projects',
            type=int,
            default=30,
            help='Количество DesignProject для BPMN'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Очистить базу данных перед заполнением'
        )

    def handle(self, *args, **options):
        clients_count = options['clients']
        projects_count = options['projects']
        design_projects_count = options['design_projects']
        clear = options['clear']

        if clear:
            self.clear_database()

        self.stdout.write(self.style.SUCCESS('Начинаем заполнение базы данных...'))

        # Генерация данных
        clients = generate_clients(clients_count)
        self.stdout.write(f"✓ Создано {len(clients)} клиентов")

        designers = generate_designers(20)
        self.stdout.write(f"✓ Создано {len(designers)} дизайнеров")

        # Генерируем DesignProject для BPMN (ВАЖНО!)
        design_projects = generate_design_projects(clients, designers, design_projects_count)
        self.stdout.write(f"✓ Создано {len(design_projects)} DesignProject для BPMN")

        applications = generate_applications(clients, 100)
        self.stdout.write(f"✓ Создано {len(applications)} заявок")

        briefs = generate_briefs(applications, clients)
        self.stdout.write(f"✓ Создано {len(briefs)} брифов")

        projects = generate_projects(clients, designers, applications, briefs, projects_count)
        self.stdout.write(f"✓ Создано {len(projects)} проектов")

        rooms = generate_rooms(projects)
        self.stdout.write(f"✓ Создано {len(rooms)} помещений")

        moodboards = generate_moodboards(projects)
        self.stdout.write(f"✓ Создано {len(moodboards)} мудбордов")

        ai_generations = generate_ai_generations(projects)
        self.stdout.write(f"✓ Создано {len(ai_generations)} AI-генераций")

        files = generate_files(projects, designers)
        self.stdout.write(f"✓ Создано {len(files)} файлов")

        tasks = generate_tasks(projects, designers)
        self.stdout.write(f"✓ Создано {len(tasks)} задач")

        messages = generate_messages(projects, clients, designers)
        self.stdout.write(f"✓ Создано {len(messages)} сообщений")

        contracts = generate_contracts(projects)
        self.stdout.write(f"✓ Создано {len(contracts)} договоров")

        payments = generate_payments(projects, contracts)
        self.stdout.write(f"✓ Создано {len(payments)} платежей")

        # Вывод финальной статистики
        self.stdout.write(self.style.SUCCESS('\n✅ База данных успешно заполнена!'))
        self.print_statistics()

    def clear_database(self):
        """Очистка базы данных"""
        self.stdout.write("Очистка базы данных...")
        WorkflowTask.objects.all().delete()
        DesignProject.objects.all().delete()
        Payment.objects.all().delete()
        Contract.objects.all().delete()
        Message.objects.all().delete()
        Task.objects.all().delete()
        File.objects.all().delete()
        AIGeneration.objects.all().delete()
        Moodboard.objects.all().delete()
        Room.objects.all().delete()
        Project.objects.all().delete()
        Brief.objects.all().delete()
        Application.objects.all().delete()
        Designer.objects.all().delete()
        Client.objects.all().delete()
        self.stdout.write(self.style.WARNING("База данных очищена"))

    def print_statistics(self):
        """Вывод статистики"""
        self.stdout.write("\n📊 Статистика созданных записей:")
        self.stdout.write(f"  • Клиенты: {Client.objects.count()}")
        self.stdout.write(f"  • Дизайнеры: {Designer.objects.count()}")
        self.stdout.write(f"  • DesignProject (BPMN): {DesignProject.objects.count()}")
        self.stdout.write(f"  • Заявки: {Application.objects.count()}")
        self.stdout.write(f"  • Брифы: {Brief.objects.count()}")
        self.stdout.write(f"  • Проекты: {Project.objects.count()}")
        self.stdout.write(f"  • Помещения: {Room.objects.count()}")
        self.stdout.write(f"  • Мудборды: {Moodboard.objects.count()}")
        self.stdout.write(f"  • AI-генерации: {AIGeneration.objects.count()}")
        self.stdout.write(f"  • Файлы: {File.objects.count()}")
        self.stdout.write(f"  • Задачи: {Task.objects.count()}")
        self.stdout.write(f"  • Сообщения: {Message.objects.count()}")
        self.stdout.write(f"  • Договоры: {Contract.objects.count()}")
        self.stdout.write(f"  • Платежи: {Payment.objects.count()}")