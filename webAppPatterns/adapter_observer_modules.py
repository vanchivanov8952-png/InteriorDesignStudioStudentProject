from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Iterator
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal
import random
import hashlib
import os

class ProjectStatus:
    DRAFT = "Черновик"
    BRIEFING = "Сбор требований"
    CONCEPT_READY = "Концепция готова"
    LAYOUT_READY = "Планировка готова"
    IN_PROGRESS = "В работе"
    READY_FOR_FURTHER = "Готов к дальнейшей работе"
    COMPLETED = "Завершен"
    CANCELLED = "Отменен"


class TaskStatus:
    PENDING = "Ожидает"
    IN_PROGRESS = "В процессе"
    COMPLETED = "Выполнена"
    APPROVED = "Согласована"
    REJECTED = "Отклонена"
    PAID = "Оплачена"
    CONFIRMED = "Подтверждена"


class PaymentStatus:
    NOT_PAID = "Не оплачен"
    AWAITING = "Ожидает оплаты"
    PAID = "Оплачен"
    CONFIRMED = "Подтвержден"
    OVERDUE = "Просрочен"


# ============================================
# Модели данных
# ============================================

@dataclass
class DesignProject:
    """Дизайн-проект"""
    id: int
    title: str
    client_name: str
    designer_name: str
    status: str = ProjectStatus.DRAFT
    budget: Decimal = Decimal('0')
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None

    brief_data: Dict[str, Any] = field(default_factory=dict)
    concept_data: Dict[str, Any] = field(default_factory=dict)
    layout_data: Dict[str, Any] = field(default_factory=dict)
    payment_amount: Decimal = Decimal('0')
    payment_status: str = PaymentStatus.NOT_PAID


@dataclass
class Task:
    """Задача по проекту"""
    id: int
    name: str
    description: str
    status: str = TaskStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    assigned_to: Optional[str] = None
    result_data: Dict[str, Any] = field(default_factory=dict)


# ============================================
# Паттерн Шаблонный метод (Template Method)
# ============================================

class ProjectWorkflow(ABC):
    """Абстрактный класс, определяющий шаблонный метод"""

    def __init__(self, project: DesignProject):
        self.project = project
        self.tasks: List[Task] = []
        self.current_step = 0

    def execute_workflow(self) -> bool:
        """Шаблонный метод - определяет скелет алгоритма"""
        print(f"\n{'=' * 60}")
        print(f"Запуск workflow для проекта: {self.project.title}")
        print(f"Клиент: {self.project.client_name}")
        print(f"Дизайнер: {self.project.designer_name}")
        print(f"{'=' * 60}\n")

        try:
            if not self.initialize_project():
                self.handle_error("Ошибка инициализации проекта")
                return False

            if not self.collect_requirements():
                self.handle_error("Ошибка сбора требований")
                return False

            if not self.create_concept():
                self.handle_error("Ошибка создания концепции")
                return False

            if not self.create_layout():
                self.handle_error("Ошибка разработки планировки")
                return False

            if not self.client_approval():
                self.handle_error("Ошибка согласования с клиентом")
                return False

            if not self.generate_invoice():
                self.handle_error("Ошибка выставления счета")
                return False

            if not self.wait_for_payment():
                self.handle_error("Ошибка оплаты")
                return False

            if not self.execute_work():
                self.handle_error("Ошибка выполнения работ")
                return False

            if not self.quality_control():
                self.handle_error("Ошибка контроля качества")
                return False

            if not self.finalize_project():
                self.handle_error("Ошибка завершения проекта")
                return False

            print(f"\n✅ Проект '{self.project.title}' успешно завершен!")
            return True

        except Exception as e:
            self.handle_error(str(e))
            return False

    @abstractmethod
    def initialize_project(self) -> bool:
        pass

    @abstractmethod
    def collect_requirements(self) -> bool:
        pass

    @abstractmethod
    def create_concept(self) -> bool:
        pass

    @abstractmethod
    def create_layout(self) -> bool:
        pass

    @abstractmethod
    def client_approval(self) -> bool:
        pass

    @abstractmethod
    def generate_invoice(self) -> bool:
        pass

    @abstractmethod
    def wait_for_payment(self) -> bool:
        pass

    @abstractmethod
    def execute_work(self) -> bool:
        pass

    @abstractmethod
    def quality_control(self) -> bool:
        pass

    @abstractmethod
    def finalize_project(self) -> bool:
        pass

    def handle_error(self, error_message: str):
        print(f"❌ Ошибка: {error_message}")
        self.project.status = ProjectStatus.CANCELLED

    def add_task(self, task_name: str, description: str, assigned_to: str = None) -> Task:
        task = Task(
            id=len(self.tasks) + 1,
            name=task_name,
            description=description,
            assigned_to=assigned_to or self.project.designer_name
        )
        self.tasks.append(task)
        return task

    def complete_task(self, task: Task, result_data: Dict[str, Any] = None):
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.now()
        if result_data:
            task.result_data = result_data
        print(f"  ✓ Задача '{task.name}' выполнена")


class InteriorDesignWorkflow(ProjectWorkflow):
    """Конкретная реализация для дизайн-проекта"""

    def initialize_project(self) -> bool:
        print("[ИНИЦИАЛИЗАЦИЯ] Формирование структуры проекта")

        task = self.add_task(
            "Сформировать проект",
            "Создать структуру проекта, назначить ответственных"
        )

        self.project.concept_data['moodboard'] = {
            'created': True,
            'styles': ['Современный', 'Минимализм'],
            'colors': ['Бежевый', 'Серый', 'Древесный']
        }

        self.complete_task(task)
        self.project.status = ProjectStatus.BRIEFING
        return True

    def collect_requirements(self) -> bool:
        print("[СБОР ТРЕБОВАНИЙ] Работа с брифами клиента")

        task = self.add_task(
            "Ознакомиться с концепцией",
            "Изучить требования клиента из брифа"
        )

        self.project.brief_data = {
            'area': 75,
            'room_type': 'Квартира',
            'styles': ['Скандинавский', 'Минимализм'],
            'colors': ['Белый', 'Серый', 'Дуб'],
            'functionality': 'Много мест хранения, рабочая зона',
            'budget': Decimal('1500000')
        }

        self.complete_task(task, self.project.brief_data)
        return True

    def create_concept(self) -> bool:
        print("[СОЗДАНИЕ КОНЦЕПЦИИ] Разработка дизайн-концепции")

        task = self.add_task(
            "Сформировать варианты планировки",
            "Разработать 2-3 варианта планировочных решений"
        )

        self.project.concept_data.update({
            'concept_name': 'Скандинавский уют',
            'main_idea': 'Светлое пространство с акцентами из натуральных материалов',
            'color_palette': ['Белый', 'Светло-серый', 'Песочный', 'Дуб'],
            'materials': ['Дуб', 'МДФ', 'Текстиль', 'Стекло']
        })

        self.complete_task(task, self.project.concept_data)
        self.project.status = ProjectStatus.CONCEPT_READY
        return True

    def create_layout(self) -> bool:
        print("[ПЛАНИРОВКА] Разработка планировочных решений")

        task = self.add_task(
            "Разработать планировку",
            "Создать детальные планировки помещений"
        )

        rooms = ['Гостиная', 'Кухня', 'Спальня', 'Детская', 'Ванная']
        self.project.layout_data['rooms'] = []

        for room in rooms:
            room_data = {
                'name': room,
                'area': random.randint(12, 30),
                'parameters': {
                    'width': round(random.uniform(3, 6), 1),
                    'length': round(random.uniform(4, 8), 1),
                    'height': 2.7
                }
            }
            self.project.layout_data['rooms'].append(room_data)

        self.project.layout_data['total_area'] = sum(r['area'] for r in self.project.layout_data['rooms'])
        self.complete_task(task, self.project.layout_data)
        self.project.status = ProjectStatus.LAYOUT_READY
        return True

    def client_approval(self) -> bool:
        print("[СОГЛАСОВАНИЕ] Согласование концепции и планировки с клиентом")

        task = self.add_task(
            "Концепция согласования",
            "Отправить концепцию клиенту на согласование"
        )

        print(f"  → Концепция отправлена клиенту: {self.project.client_name}")

        approved = random.random() > 0.1

        if approved:
            task.status = TaskStatus.APPROVED
            print(f"  ✅ Концепция согласована!")

            contact_task = self.add_task(
                "Отправить контакт клиенту",
                "Отправить контактные данные дизайнера и менеджера"
            )
            self.complete_task(contact_task)
            self.complete_task(task)
            return True
        else:
            task.status = TaskStatus.REJECTED
            print(f"  ❌ Концепция не согласована, требуется доработка")
            self.complete_task(task)
            return True

    def generate_invoice(self) -> bool:
        print("[ВЫСТАВЛЕНИЕ СЧЕТА] Формирование счета на оплату")

        task = self.add_task(
            "Выставить счет на оплату",
            "Сформировать счет на основании бюджета проекта"
        )

        self.project.payment_amount = self.project.brief_data.get('budget', Decimal('1500000'))
        print(f"  → Сформирован счет на сумму: {self.project.payment_amount:,.2f} руб.")

        self.complete_task(task)
        return True

    def wait_for_payment(self) -> bool:
        print("[ОЖИДАНИЕ ОПЛАТЫ] Ожидание оплаты счета")

        task = self.add_task(
            "Оплатить проект",
            "Ожидание поступления оплаты от клиента"
        )

        payment_received = random.random() > 0.2

        if payment_received:
            self.project.payment_status = PaymentStatus.PAID
            task.status = TaskStatus.PAID

            confirm_task = self.add_task(
                "Подтвердить оплату",
                "Подтверждение поступления средств"
            )
            self.complete_task(confirm_task)
            self.project.payment_status = PaymentStatus.CONFIRMED

            print(f"  ✅ Оплата получена и подтверждена!")
            self.complete_task(task)
            return True
        else:
            print(f"  ⚠️ Оплата не поступила в срок")

            reminder_task = self.add_task(
                "Отправить напоминание",
                "Отправить клиенту напоминание об оплате"
            )
            self.complete_task(reminder_task)

            print(f"  → Отправлено напоминание клиенту")
            print(f"  ✅ Оплата получена")
            self.project.payment_status = PaymentStatus.PAID
            self.complete_task(task)
            return True

    def execute_work(self) -> bool:
        print("[ВЫПОЛНЕНИЕ РАБОТ] Реализация дизайн-проекта")

        tasks_list = [
            ("Разработать рабочую документацию", "Создание чертежей и спецификаций"),
            ("Подобрать отделочные материалы", "Формирование ведомости материалов"),
            ("Создать 3D визуализацию", "Фотореалистичная визуализация интерьеров"),
        ]

        for task_name, description in tasks_list:
            task = self.add_task(task_name, description)
            print(f"  → {task_name}")
            self.complete_task(task)

        self.project.status = ProjectStatus.IN_PROGRESS
        return True

    def quality_control(self) -> bool:
        print("[КОНТРОЛЬ КАЧЕСТВА] Проверка всех материалов и документации")

        task = self.add_task(
            "Проконтролировать",
            "Проверка качества всех этапов работ"
        )

        check_items = [
            "Планировочные решения утверждены",
            "Рабочая документация полная",
            "Материалы подобраны корректно",
            "3D визуализация соответствует концепции"
        ]

        for item in check_items:
            print(f"    ✓ {item}")

        self.complete_task(task)
        return True

    def finalize_project(self) -> bool:
        print("[ЗАВЕРШЕНИЕ] Финальное завершение проекта")

        task = self.add_task(
            "ПРОЕКТ ГОТОВ К ДАЛЬНЕЙШЕЙ РАБОТЕ",
            "Передача всех материалов клиенту"
        )

        print(f"  → Все материалы переданы клиенту: {self.project.client_name}")

        final_task = self.add_task(
            "Окончить статус проекта",
            "Закрытие проекта в системе"
        )

        self.complete_task(final_task)
        self.complete_task(task)

        self.project.status = ProjectStatus.COMPLETED
        self.project.completed_at = datetime.now()

        print(f"\n📊 ИТОГИ ПРОЕКТА:")
        print(f"  • Название: {self.project.title}")
        print(f"  • Бюджет: {self.project.payment_amount:,.2f} руб.")
        print(f"  • Статус: {self.project.status}")
        print(f"  • Создано задач: {len(self.tasks)}")
        print(f"  • Выполнено задач: {len([t for t in self.tasks if t.status == TaskStatus.COMPLETED])}")

        return True


# ============================================
# Паттерн Адаптер (Adapter)
# ============================================

class ExternalCRM:
    """Сторонняя CRM система"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.customers = {}
        self.orders = {}

    def create_customer_record(self, customer_name: str, contact_info: Dict) -> int:
        customer_id = len(self.customers) + 1
        self.customers[customer_id] = {
            'name': customer_name,
            'contact': contact_info,
            'created_at': datetime.now()
        }
        print(f"  [CRM] Создан клиент: {customer_name} (ID: {customer_id})")
        return customer_id

    def create_project_order(self, customer_id: int, project_details: Dict) -> str:
        order_id = f"ORD-{datetime.now().strftime('%Y%m%d')}-{customer_id}"
        self.orders[order_id] = {
            'customer_id': customer_id,
            'details': project_details,
            'status': 'created'
        }
        print(f"  [CRM] Создан заказ: {order_id}")
        return order_id

    def update_order_status(self, order_id: str, status: str) -> bool:
        if order_id in self.orders:
            self.orders[order_id]['status'] = status
            print(f"  [CRM] Обновлен статус заказа {order_id}: {status}")
            return True
        return False


class NotificationSystem:
    """Система уведомлений"""

    def __init__(self):
        self.notification_history = []

    def send_telegram(self, chat_id: str, message: str) -> bool:
        self.notification_history.append({
            'type': 'telegram',
            'recipient': chat_id,
            'message': message[:50],
            'timestamp': datetime.now()
        })
        print(f"  [📱 Telegram] {chat_id}: {message[:50]}...")
        return True

    def send_email(self, email: str, subject: str, body: str) -> bool:
        self.notification_history.append({
            'type': 'email',
            'recipient': email,
            'subject': subject,
            'timestamp': datetime.now()
        })
        print(f"  [📧 Email] {email}: {subject}")
        return True


class FinancialSystem:
    """Финансовая система"""

    def __init__(self):
        self.transactions = []

    def register_payment(self, invoice_number: str, amount: float, customer_name: str) -> Dict:
        transaction = {
            'invoice_number': invoice_number,
            'amount': amount,
            'customer': customer_name,
            'date': datetime.now(),
            'status': 'registered'
        }
        self.transactions.append(transaction)

        vat = amount * 0.2
        print(f"  [💰 Финансы] Зарегистрирован платеж: {amount:.2f} руб.")
        print(f"    - НДС (20%): {vat:.2f} руб.")

        return {'transaction': transaction, 'vat': vat}


class CRMAdapter:
    """Адаптер для CRM системы"""

    def __init__(self, crm_system: ExternalCRM):
        self.crm = crm_system
        self.project_crm_mapping = {}

    def sync_project_data(self, project: DesignProject) -> Dict:
        customer_id = self.crm.create_customer_record(
            customer_name=project.client_name,
            contact_info={'email': f"{project.client_name.replace(' ', '.')}@example.com"}
        )

        order_id = self.crm.create_project_order(
            customer_id=customer_id,
            project_details={
                'title': project.title,
                'budget': float(project.budget),
                'status': project.status
            }
        )

        self.project_crm_mapping[project.id] = {
            'customer_id': customer_id,
            'order_id': order_id
        }

        print(f"  [Адаптер CRM] Синхронизирован проект {project.id}")
        return {'customer_id': customer_id, 'order_id': order_id}


class NotificationAdapter:
    """Адаптер для системы уведомлений"""

    def __init__(self, notification_system: NotificationSystem):
        self.notifier = notification_system

    def notify_project_event(self, project: DesignProject, event_type: str, details: Dict):
        if event_type == 'project_started':
            self.notifier.send_email(
                email=details.get('client_email', 'client@example.com'),
                subject=f'Проект {project.title} начат',
                body=f'Ваш проект "{project.title}" успешно запущен!'
            )
        elif event_type == 'payment_received':
            self.notifier.send_telegram(
                chat_id=details.get('telegram_chat_id', 'admin_chat'),
                message=f'💰 Получена оплата по проекту {project.title} на сумму {details.get("amount", 0)} руб.'
            )


class FinancialAdapter:
    """Адаптер для финансовой системы"""

    def __init__(self, financial_system: FinancialSystem):
        self.finance = financial_system
        self.project_finance = {}

    def register_project_payment(self, project: DesignProject, amount: float) -> Dict:
        invoice_number = f"INV-{project.id}-{datetime.now().strftime('%Y%m%d')}"
        result = self.finance.register_payment(invoice_number, amount, project.client_name)

        self.project_finance[project.id] = {
            'total_paid': amount,
            'last_payment_date': datetime.now(),
            'invoice_number': invoice_number,
            'financial_result': result
        }

        return result


# ============================================
# Паттерн Наблюдатель (Observer)
# ============================================

class Observer(ABC):
    @abstractmethod
    def update(self, event_type: str, data: Dict):
        pass


class Observable:
    def __init__(self):
        self._observers: List[Observer] = []

    def attach(self, observer: Observer):
        if observer not in self._observers:
            self._observers.append(observer)
            print(f"  👁️ Подписан наблюдатель: {observer.__class__.__name__}")

    def detach(self, observer: Observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event_type: str, data: Dict):
        for observer in self._observers:
            observer.update(event_type, data)


class LoggerObserver(Observer):
    """Наблюдатель для логирования"""

    def update(self, event_type: str, data: Dict):
        timestamp = datetime.now().strftime('%H:%M:%S')
        print(f"[ЛОГ] {timestamp} - {event_type}: {data.get('message', '')}")


class CRMIntegrationObserver(Observer):
    """Наблюдатель для синхронизации с CRM"""

    def __init__(self, crm_adapter: CRMAdapter):
        self.crm = crm_adapter

    def update(self, event_type: str, data: Dict):
        if 'project' in data and event_type in ['project_initialized', 'project_completed']:
            self.crm.sync_project_data(data['project'])


class NotificationObserver(Observer):
    """Наблюдатель для отправки уведомлений"""

    def __init__(self, notification_adapter: NotificationAdapter):
        self.notifier = notification_adapter

    def update(self, event_type: str, data: Dict):
        if 'project' in data:
            if event_type == 'project_initialized':
                self.notifier.notify_project_event(
                    data['project'],
                    'project_started',
                    {'client_email': 'client@example.com'}
                )
            elif event_type == 'payment_received':
                self.notifier.notify_project_event(
                    data['project'],
                    'payment_received',
                    {'amount': data.get('amount', 0), 'telegram_chat_id': 'admin_chat'}
                )


class FinancialObserver(Observer):
    """Наблюдатель для финансовых операций"""

    def __init__(self, financial_adapter: FinancialAdapter):
        self.finance = financial_adapter

    def update(self, event_type: str, data: Dict):
        if event_type == 'payment_received' and 'project' in data and 'amount' in data:
            self.finance.register_project_payment(data['project'], data['amount'])


# ============================================
# ObservableProjectWorkflow (с наблюдателями)
# ============================================

class ObservableProjectWorkflow(InteriorDesignWorkflow, Observable):
    """Расширенный workflow с поддержкой наблюдателей"""

    def __init__(self, project: DesignProject,
                 crm_adapter: Optional[CRMAdapter] = None,
                 notification_adapter: Optional[NotificationAdapter] = None,
                 financial_adapter: Optional[FinancialAdapter] = None):
        InteriorDesignWorkflow.__init__(self, project)
        Observable.__init__(self)

        self.crm_adapter = crm_adapter
        self.notification_adapter = notification_adapter
        self.financial_adapter = financial_adapter

        # Подписываем наблюдателей
        if self.crm_adapter:
            self.attach(CRMIntegrationObserver(self.crm_adapter))
        if self.notification_adapter:
            self.attach(NotificationObserver(self.notification_adapter))
        if self.financial_adapter:
            self.attach(FinancialObserver(self.financial_adapter))

        self.attach(LoggerObserver())

    def initialize_project(self) -> bool:
        result = super().initialize_project()
        if result:
            self.notify('project_initialized', {
                'project': self.project,
                'message': f'Проект "{self.project.title}" инициализирован'
            })
        return result

    def wait_for_payment(self) -> bool:
        payment_received = random.random() > 0.2

        if payment_received:
            self.notify('payment_received', {
                'project': self.project,
                'amount': float(self.project.payment_amount),
                'message': f'Получена оплата по проекту "{self.project.title}"'
            })

            if self.financial_adapter:
                self.financial_adapter.register_project_payment(
                    self.project,
                    float(self.project.payment_amount)
                )

        return super().wait_for_payment()

    def finalize_project(self) -> bool:
        result = super().finalize_project()
        if result:
            self.notify('project_completed', {
                'project': self.project,
                'message': f'Проект "{self.project.title}" успешно завершен'
            })
        return result


# ============================================
# Паттерн Фасад (Facade)
# ============================================

class ProjectManagementFacade:
    """Фасад для управления проектами"""

    def __init__(self):
        # Инициализация внешних систем
        self.crm = ExternalCRM("test_api_key")
        self.notifier = NotificationSystem()
        self.finance = FinancialSystem()

        # Инициализация адаптеров
        self.crm_adapter = CRMAdapter(self.crm)
        self.notification_adapter = NotificationAdapter(self.notifier)
        self.financial_adapter = FinancialAdapter(self.finance)

        self.active_projects = {}
        self.next_project_id = 1

    def create_project(self, project_data: Dict) -> ObservableProjectWorkflow:
        """Создание нового проекта"""
        project_id = project_data.get('id', self.next_project_id)
        self.next_project_id = max(self.next_project_id, project_id + 1)

        project = DesignProject(
            id=project_id,
            title=project_data['title'],
            client_name=project_data['client_name'],
            designer_name=project_data.get('designer_name', 'Назначен позже'),
            budget=Decimal(str(project_data.get('budget', 0)))
        )

        workflow = ObservableProjectWorkflow(
            project=project,
            crm_adapter=self.crm_adapter,
            notification_adapter=self.notification_adapter,
            financial_adapter=self.financial_adapter
        )

        self.active_projects[project.id] = workflow
        print(f"  ✅ Создан проект #{project.id}: {project.title}")
        return workflow

    def execute_project(self, project_id: int) -> bool:
        """Выполнение проекта"""
        if project_id in self.active_projects:
            workflow = self.active_projects[project_id]
            return workflow.execute_workflow()
        else:
            print(f"❌ Проект #{project_id} не найден")
            return False


# ============================================
# Демонстрация работы
# ============================================

def run_demo():
    """Полная демонстрация работы всех паттернов"""

    print("\n" + "=" * 80)
    print("ДЕМОНСТРАЦИЯ РАБОТЫ АДАПТЕРОВ И НАБЛЮДАТЕЛЕЙ")
    print("=" * 80)

    # Создаем фасад
    facade = ProjectManagementFacade()

    # Создаем проекты
    projects_data = [
        {
            'id': 1,
            'title': 'Дизайн-проект "Скандинавский стиль"',
            'client_name': 'Анна Иванова',
            'designer_name': 'Елена Соколова',
            'budget': 1500000
        },
        {
            'id': 2,
            'title': 'Дизайн-проект "Лофт в центре"',
            'client_name': 'Михаил Петров',
            'designer_name': 'Анна Смирнова',
            'budget': 2500000
        }
    ]

    workflows = []

    # Создаем проекты
    for project_data in projects_data:
        print(f"\n{'─' * 80}")
        print(f"СОЗДАНИЕ ПРОЕКТА #{project_data['id']}: {project_data['title']}")
        print(f"{'─' * 80}")

        workflow = facade.create_project(project_data)
        workflows.append(workflow)

    # Запускаем выполнение проектов
    for workflow in workflows:
        print(f"\n{'─' * 80}")
        print(f"ВЫПОЛНЕНИЕ ПРОЕКТА #{workflow.project.id}")
        print(f"{'─' * 80}")

        success = facade.execute_project(workflow.project.id)

        if success:
            print(f"\n✅ Проект #{workflow.project.id} успешно завершен!")
        else:
            print(f"\n❌ Проект #{workflow.project.id} не завершен")

    # Итоговая статистика
    print(f"\n{'=' * 80}")
    print("ИТОГОВАЯ СТАТИСТИКА")
    print(f"{'=' * 80}")

    for workflow in workflows:
        project = workflow.project
        completed_tasks = len([t for t in workflow.tasks if t.status == TaskStatus.COMPLETED])

        print(f"\n📊 Проект: {project.title}")
        print(f"  Статус: {project.status}")
        print(f"  Задачи: {completed_tasks}/{len(workflow.tasks)} выполнено")
        print(f"  Бюджет: {project.payment_amount:,.2f} руб.")


# ============================================
# Запуск
# ============================================

if __name__ == "__main__":
    # Устанавливаем seed для воспроизводимости результатов
    random.seed(42)

    # Запускаем демонстрацию
    run_demo()

    print("\n" + "=" * 80)
    print("🎉 ДЕМОНСТРАЦИЯ УСПЕШНО ЗАВЕРШЕНА!")
    print("=" * 80)