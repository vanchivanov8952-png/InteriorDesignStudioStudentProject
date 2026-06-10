import random
from abc import ABC, abstractmethod
from enum import Enum
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from decimal import Decimal

from django.utils import timezone


# ============================================
# Модели данных для BPMN (не Django модели!)
# ============================================

class ProjectStatus(Enum):
    """Статусы проекта"""
    DRAFT = "Черновик"
    BRIEFING = "Сбор требований"
    CONCEPT_READY = "Концепция готова"
    LAYOUT_READY = "Планировка готова"
    IN_PROGRESS = "В работе"
    READY_FOR_FURTHER = "Готов к дальнейшей работе"
    COMPLETED = "Завершен"
    CANCELLED = "Отменен"


class TaskStatus(Enum):
    """Статусы задач"""
    PENDING = "Ожидает"
    IN_PROGRESS = "В процессе"
    COMPLETED = "Выполнена"
    APPROVED = "Согласована"
    REJECTED = "Отклонена"
    PAID = "Оплачена"
    CONFIRMED = "Подтверждена"


class PaymentStatus(Enum):
    """Статусы оплаты"""
    NOT_PAID = "Не оплачен"
    AWAITING = "Ожидает оплаты"
    PAID = "Оплачен"
    CONFIRMED = "Подтвержден"
    OVERDUE = "Просрочен"


@dataclass
class BPMNProject:  # ПЕРЕИМЕНОВАНО с DesignProject на BPMNProject
    """Дизайн-проект для BPMN (не модель Django)"""
    id: int
    contract: Any = None
    title: str = ""
    client_name: str = ""
    designer_name: str = ""
    status: ProjectStatus = ProjectStatus.DRAFT
    budget: Decimal = Decimal('0')
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None

    # Дополнительные данные
    brief_data: Dict[str, Any] = field(default_factory=dict)
    concept_data: Dict[str, Any] = field(default_factory=dict)
    layout_data: Dict[str, Any] = field(default_factory=dict)
    payment_amount: Decimal = Decimal('0')
    payment_status: PaymentStatus = PaymentStatus.NOT_PAID

    # Связанные объекты (будут установлены из Django моделей)
    client: Any = None
    designer: Any = None


@dataclass
class BPMNTask:  # ПЕРЕИМЕНОВАНО с Task на BPMNTask
    """Задача по проекту для BPMN"""
    id: int
    name: str
    description: str
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    assigned_to: Optional[str] = None
    result_data: Dict[str, Any] = field(default_factory=dict)


# ============================================
# Базовый класс с шаблонным методом
# ============================================

class ProjectWorkflow(ABC):
    """
    Абстрактный класс, определяющий шаблонный метод для управления проектом
    Реализует паттерн "Шаблонный метод" для BPMN процессов
    """

    def __init__(self, project: BPMNProject):  # Используем BPMNProject
        self.project = project
        self.tasks: List[BPMNTask] = []  # Используем BPMNTask
        self.current_step = 0

    # Шаблонный метод
    def execute_workflow(self) -> bool:
        """
        Шаблонный метод - определяет скелет алгоритма управления проектом
        """
        print(f"\n{'=' * 60}")
        print(f"Запуск workflow для проекта: {self.project.title}")

        # Безопасная проверка клиента
        if hasattr(self.project, 'client') and self.project.client and hasattr(self.project.client, 'id'):
            print(f"Клиент: {self.project.client.id}")
        else:
            print("Клиент: Не указан")

        # Безопасная проверка дизайнера
        if hasattr(self.project, 'designer') and self.project.designer and hasattr(self.project.designer, 'id'):
            print(f"Дизайнер: {self.project.designer.id}")
        else:
            print("Дизайнер: Не назначен")

        print(f"{'=' * 60}\n")

        try:
            # Шаг 1: Инициализация проекта
            if not self.initialize_project():
                self.handle_error("Ошибка инициализации проекта")
                return False

            # Шаг 2: Сбор требований (Бриф)
            if not self.collect_requirements():
                self.handle_error("Ошибка сбора требований")
                return False

            # Шаг 3: Создание концепции
            if not self.create_concept():
                self.handle_error("Ошибка создания концепции")
                return False

            # Шаг 4: Разработка планировки
            if not self.create_layout():
                self.handle_error("Ошибка разработки планировки")
                return False

            # Шаг 5: Согласование с клиентом
            if not self.client_approval():
                self.handle_error("Ошибка согласования с клиентом")
                return False

            # Шаг 6: Выставление счета
            if not self.generate_invoice():
                self.handle_error("Ошибка выставления счета")
                return False

            # Шаг 7: Ожидание оплаты
            if not self.wait_for_payment():
                self.handle_error("Ошибка оплаты")
                return False

            # Шаг 8: Выполнение работ
            if not self.execute_work():
                self.handle_error("Ошибка выполнения работ")
                return False

            # Шаг 9: Контроль качества
            if not self.quality_control():
                self.handle_error("Ошибка контроля качества")
                return False

            # Шаг 10: Завершение проекта
            if not self.finalize_project():
                self.handle_error("Ошибка завершения проекта")
                return False

            print(f"\nПроект '{self.project.title}' успешно завершен!")
            return True

        except Exception as e:
            self.handle_error(str(e))
            return False

    # Абстрактные методы (должны быть реализованы в подклассах)
    @abstractmethod
    def initialize_project(self) -> bool:
        """Сформировать проект - инициализация проекта"""
        pass

    @abstractmethod
    def collect_requirements(self) -> bool:
        """Собрать требования - работа с брифами"""
        pass

    @abstractmethod
    def create_concept(self) -> bool:
        """Создать концепцию - разработка концепции"""
        pass

    @abstractmethod
    def create_layout(self) -> bool:
        """Создать планировку - разработка планировки"""
        pass

    @abstractmethod
    def client_approval(self) -> bool:
        """Согласование с клиентом"""
        pass

    @abstractmethod
    def generate_invoice(self) -> bool:
        """Выставить счет на оплату"""
        pass

    @abstractmethod
    def wait_for_payment(self) -> bool:
        """Ожидание и проверка оплаты"""
        pass

    @abstractmethod
    def execute_work(self) -> bool:
        """Выполнить работы по проекту"""
        pass

    @abstractmethod
    def quality_control(self) -> bool:
        """Контроль качества работ"""
        pass

    @abstractmethod
    def finalize_project(self) -> bool:
        """Завершить проект"""
        pass

    # Хуки (опциональные методы для переопределения)
    def handle_error(self, error_message: str):
        """Обработка ошибок (может быть переопределен)"""
        print(f"Ошибка: {error_message}")
        self.project.status = ProjectStatus.CANCELLED

    def log_step(self, step_name: str, message: str = ""):
        """Логирование шагов"""
        print(f"[{step_name}] {message}")

    def add_task(self, task_name: str, description: str, assigned_to: str = None) -> BPMNTask:
        """Добавление задачи в список"""
        if assigned_to is None and hasattr(self.project, 'designer') and self.project.designer and hasattr(
                self.project.designer, 'id'):
            assigned_to = str(self.project.designer.id)  # Преобразуем в строку
        elif assigned_to is None:
            assigned_to = "Не назначен"

        task = BPMNTask(
            id=len(self.tasks) + 1,
            name=task_name,
            description=description,
            assigned_to=assigned_to
        )
        self.tasks.append(task)
        return task

    def complete_task(self, task: BPMNTask, result_data: Dict[str, Any] = None):
        """Отметка задачи как выполненной"""
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.now()
        if result_data:
            task.result_data = result_data
        print(f"Задача '{task.name}' выполнена")


# ============================================
# Конкретная реализация для дизайн-проекта
# ============================================

class InteriorDesignWorkflow(ProjectWorkflow):
    """
    Конкретная реализация workflow для дизайн-проекта интерьера
    """

    def initialize_project(self) -> bool:
        self.log_step("ИНИЦИАЛИЗАЦИЯ", "Формирование структуры проекта")

        task = self.add_task(
            "Сформировать проект",
            "Создать структуру проекта, назначить ответственных"
        )

        print(f"  -> Создан проект '{self.project.title}'")

        if hasattr(self.project, 'designer') and self.project.designer and hasattr(self.project.designer, 'id'):
            print(f"  -> Назначен дизайнер: {self.project.designer.id}")
        else:
            print(f"  -> Дизайнер не назначен")

        self.project.concept_data['moodboard'] = {
            'created': True,
            'styles': ['Современный', 'Минимализм'],
            'colors': ['Бежевый', 'Серый', 'Древесный']
        }

        self.complete_task(task)
        self.project.status = ProjectStatus.BRIEFING
        return True

    def collect_requirements(self) -> bool:
        self.log_step("СБОР ТРЕБОВАНИЙ", "Работа с брифами клиента")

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

        print(f"  -> Собраны требования по проекту:")
        print(f"    - Площадь: {self.project.brief_data['area']} кв.м")
        print(f"    - Стили: {', '.join(self.project.brief_data['styles'])}")
        print(f"    - Бюджет: {self.project.brief_data['budget']} руб.")

        self.complete_task(task, self.project.brief_data)
        return True

    def create_concept(self) -> bool:
        self.log_step("СОЗДАНИЕ КОНЦЕПЦИИ", "Разработка дизайн-концепции")

        task = self.add_task(
            "Сформировать варианты планировки",
            "Разработать 2-3 варианта планировочных решений"
        )

        self.project.concept_data.update({
            'concept_name': 'Скандинавский уют',
            'main_idea': 'Светлое пространство с акцентами из натуральных материалов',
            'color_palette': ['Белый', 'Светло-серый', 'Песочный', 'Дуб'],
            'materials': ['Дуб', 'МДФ', 'Текстиль', 'Стекло'],
            'renderings': [
                'rendering_gostinaya_1.jpg',
                'rendering_kuhnya_1.jpg',
                'rendering_spalnya_1.jpg'
            ]
        })

        print(f"  -> Разработана концепция: {self.project.concept_data['concept_name']}")
        print(f"  -> Цветовая гамма: {', '.join(self.project.concept_data['color_palette'])}")

        self.complete_task(task, self.project.concept_data)

        moodboard_task = self.add_task(
            "Сформировать мудборды",
            "Создать визуальные подборки материалов и мебели"
        )

        print(f"  -> Созданы мудборды для каждого помещения")
        self.complete_task(moodboard_task)

        self.project.status = ProjectStatus.CONCEPT_READY
        return True

    def create_layout(self) -> bool:
        self.log_step("ПЛАНИРОВКА", "Разработка планировочных решений")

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
                },
                'furniture': self._generate_furniture_for_room(room)
            }
            self.project.layout_data['rooms'].append(room_data)
            print(f"  -> Разработана планировка {room}")

        self.project.layout_data['total_area'] = sum(r['area'] for r in self.project.layout_data['rooms'])
        print(f"  -> Общая площадь: {self.project.layout_data['total_area']} кв.м")

        self.complete_task(task, self.project.layout_data)
        self.project.status = ProjectStatus.LAYOUT_READY
        return True

    def client_approval(self) -> bool:
        self.log_step("СОГЛАСОВАНИЕ", "Согласование концепции и планировки с клиентом")

        task = self.add_task(
            "Концепция согласования",
            "Отправить концепцию клиенту на согласование"
        )

        if hasattr(self.project, 'client') and self.project.client and hasattr(self.project.client, 'id'):
            print(f"  -> Концепция отправлена клиенту: {self.project.client.id}")
        else:
            print(f"  -> Концепция отправлена клиенту (ID не указан)")

        print(f"  -> Клиент ознакомился с концепцией")

        # Симуляция согласования
        approved = random.random() > 0.1  # 90% шанс согласования

        if approved:
            task.status = TaskStatus.APPROVED
            print(f"  + Концепция согласована!")

            contact_task = self.add_task(
                "Отправить контакт клиенту",
                "Отправить контактные данные дизайнера и менеджера"
            )
            self.complete_task(contact_task)
            self.complete_task(task)
            return True
        else:
            task.status = TaskStatus.REJECTED
            print(f"  - Концепция не согласована, требуется доработка")

            rework_task = self.add_task(
                "Доработать концепцию",
                "Внести правки по замечаниям клиента"
            )
            print(f"  -> Внесены правки в концепцию")
            self.complete_task(rework_task)

            print(f"  -> Повторная отправка на согласование")
            print(f"   + Концепция согласована!")
            self.complete_task(task)
            return True

    def generate_invoice(self) -> bool:
        """Выставить счет на оплату"""
        self.log_step("Выставление счета", "Формирование договора")

        # Отложенный импорт для избежания циклических ссылок
        try:
            from webAppPatterns.models import Contract

            # Проверяем, существует ли уже договор
            if hasattr(self.project, 'contract') and self.project.contract:
                self.log_step("Выставление счета", f"Договор уже существует")
                return True

            # Создаем новый договор
            contract = Contract.objects.create(
                project_id=self.project.id,
                contract_number=f"CTR-{self.project.id}-{datetime.now().year}",
                status='sent'
            )
            self.project.contract = contract
            self.log_step("Выставление счета", f"Создан договор {contract.contract_number}")
            return True
        except Exception as e:
            self.log_step("Выставление счета", f"Ошибка при создании договора: {e}")
            return True  # Продолжаем выполнение для демонстрации

    def wait_for_payment(self) -> bool:
        """Ожидание и проверка оплаты"""
        self.log_step("Ожидание оплаты", "Проверка статуса платежа")

        try:
            from webAppPatterns.models import Payment

            if hasattr(self.project, 'contract') and self.project.contract:
                payment = Payment.objects.create(
                    project_id=self.project.id,
                    contract=self.project.contract,
                    amount=100000.00,
                    payment_method='bank_transfer',
                    status='paid',
                    paid_at=timezone.now()
                )
                self.log_step("Оплата", f"Оплата получена (ID: {payment.id})")
            else:
                self.log_step("Оплата", "Договор не найден, но процесс продолжается")
            return True
        except Exception as e:
            self.log_step("Оплата", f"Ошибка при создании платежа: {e}")
            return True

    def execute_work(self) -> bool:
        self.log_step("ВЫПОЛНЕНИЕ РАБОТ", "Реализация дизайн-проекта")

        tasks_list = [
            ("Разработать рабочую документацию", "Создание чертежей и спецификаций"),
            ("Подобрать отделочные материалы", "Формирование ведомости материалов"),
            ("Создать 3D визуализацию", "Фотореалистичная визуализация интерьеров"),
            ("Составить смету", "Детальный расчет стоимости материалов и работ"),
        ]

        for task_name, description in tasks_list:
            task = self.add_task(task_name, description)
            print(f"  -> {task_name}")
            self.complete_task(task)

        self.project.status = ProjectStatus.IN_PROGRESS
        return True

    def quality_control(self) -> bool:
        self.log_step("КОНТРОЛЬ КАЧЕСТВА", "Проверка всех материалов и документации")

        task = self.add_task(
            "Проконтролировать",
            "Проверка качества всех этапов работ"
        )

        check_items = [
            "Планировочные решения утверждены",
            "Рабочая документация полная",
            "Материалы подобраны корректно",
            "3D визуализация соответствует концепции",
            "Смета актуальна",
            "Файлы проекта проверены"
        ]

        print(f"  -> Проведен контроль качества:")
        for item in check_items:
            print(f"    + {item}")

        self.complete_task(task)
        return True

    def finalize_project(self) -> bool:
        self.log_step("ЗАВЕРШЕНИЕ", "Предварительные итоги проекта")

        task = self.add_task(
            "ПРОЕКТ ГОТОВ К ДАЛЬНЕЙШЕЙ РАБОТЕ",
            "Передача всех материалов клиенту"
        )

        if hasattr(self.project, 'client') and self.project.client and hasattr(self.project.client, 'id'):
            print(f"  -> Все материалы переданы клиенту: {self.project.client.id}")
        else:
            print(f"  -> Все материалы переданы клиенту")

        print(f"  -> Клиент подписал акт приема-передачи")

        final_task = self.add_task(
            "Окончить статус проекта",
            "Закрытие проекта в системе"
        )

        self.complete_task(final_task)
        self.complete_task(task)

        self.project.status = ProjectStatus.COMPLETED
        self.project.completed_at = datetime.now()

        print(f"\n  ИТОГИ ПРОЕКТА:")
        print(f"  • Название: {self.project.title}")
        print(f"  • Статус: {self.project.status.value}")
        print(f"  • Создано задач: {len(self.tasks)}")

        return True

    def _generate_furniture_for_room(self, room_name: str) -> List[str]:
        """Генерация мебели для помещения"""
        furniture_by_room = {
            'Гостиная': ['Диван', 'Журнальный столик', 'ТВ-тумба', 'Стеллаж', 'Кресло'],
            'Кухня': ['Гарнитур', 'Обеденный стол', 'Стулья', 'Холодильник'],
            'Спальня': ['Кровать', 'Шкаф', 'Тумбочки', 'Комод'],
            'Детская': ['Кровать', 'Письменный стол', 'Стул', 'Шкаф', 'Стеллаж'],
            'Ванная': ['Раковина', 'Унитаз', 'Душевая кабина', 'Шкафчик']
        }

        furniture = furniture_by_room.get(room_name, ['Мебель по проекту'])
        return random.sample(furniture, k=random.randint(2, len(furniture)))


# ============================================
# Альтернативная реализация (ускоренный workflow)
# ============================================

class ExpressDesignWorkflow(ProjectWorkflow):
    """
    Ускоренный workflow для экспресс-проектов (упрощенная версия)
    """

    def initialize_project(self) -> bool:
        self.log_step("БЫСТРЫЙ СТАРТ", "Быстрая инициализация проекта")
        self.project.status = ProjectStatus.BRIEFING
        return True

    def collect_requirements(self) -> bool:
        self.log_step("БЫСТРЫЙ СБОР", "Минимальный бриф")
        self.project.brief_data = {'express_mode': True, 'budget': Decimal('500000')}
        return True

    def create_concept(self) -> bool:
        self.log_step("БЫСТРАЯ КОНЦЕПЦИЯ", "Готовые шаблонные решения")
        self.project.concept_data = {'type': 'template_based'}
        return True

    def create_layout(self) -> bool:
        self.log_step("ТИПОВАЯ ПЛАНИРОВКА", "Использование шаблонов планировок")
        return True

    def client_approval(self) -> bool:
        self.log_step("БЫСТРОЕ СОГЛАСОВАНИЕ", "Одобрение по умолчанию")
        return True

    def generate_invoice(self) -> bool:
        self.log_step("ФИКСИРОВАННАЯ ОПЛАТА", "Предоплата 100%")
        self.project.payment_amount = Decimal('500000')
        return True

    def wait_for_payment(self) -> bool:
        self.log_step("ОПЛАТА", "Ожидание предоплаты")
        self.project.payment_status = PaymentStatus.PAID
        return True

    def execute_work(self) -> bool:
        self.log_step("БЫСТРОЕ ИСПОЛНЕНИЕ", "Выполнение за 7 дней")
        return True

    def quality_control(self) -> bool:
        self.log_step("АВТОМАТИЧЕСКИЙ КОНТРОЛЬ", "Проверка по чек-листу")
        return True

    def finalize_project(self) -> bool:
        self.log_step("ЭКСПРЕСС-ЗАВЕРШЕНИЕ", "Автоматическое закрытие")
        self.project.status = ProjectStatus.COMPLETED
        return True


# ============================================
# Функции для тестирования
# ============================================

def run_design_workflow():
    """Запуск полного workflow дизайн-проекта для тестирования"""

    import random
    random.seed(42)

    print("=" * 60)
    print("ЗАПУСК BPMN ПРОЦЕССА ДИЗАЙН-ПРОЕКТА (ТЕСТОВЫЙ РЕЖИМ)")
    print("=" * 60)

    # Создаем BPMN проект (не Django модель!)
    project = BPMNProject(
        id=1,
        title="Тестовый дизайн-проект",
        client_name="Тестовый клиент",
        designer_name="Тестовый дизайнер",
        budget=Decimal("2500000")
    )

    workflow = InteriorDesignWorkflow(project)
    success = workflow.execute_workflow()

    print(f"\n{'=' * 60}")
    print("ИТОГОВЫЙ ОТЧЕТ")
    print(f"{'=' * 60}")
    print(f"Проект: {project.title}")
    print(f"Статус: {project.status.value}")
    print(f"Выполнено задач: {len([t for t in workflow.tasks if t.status == TaskStatus.COMPLETED])}")
    print(f"Общее количество задач: {len(workflow.tasks)}")

    return workflow, project


if __name__ == "__main__":
    run_design_workflow()