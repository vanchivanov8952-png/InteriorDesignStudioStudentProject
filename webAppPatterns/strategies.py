from abc import ABC, abstractmethod
from django.db import transaction
from django.utils import timezone


class ObjectStrategy(ABC):
    """Абстрактная стратегия для объектов"""

    @abstractmethod
    def execute(self, obj, **kwargs):
        pass


class ProjectStrategy(ABC):
    """Стратегии для проектов"""

    @abstractmethod
    def handle_project(self, project, **kwargs):
        pass


class ClientRegistrationStrategy(ObjectStrategy):
    """Стратегия регистрации клиента"""

    def execute(self, obj, **kwargs):
        from .models import Client
        client = obj if isinstance(obj, Client) else None

        if not client:
            client = Client.objects.create(**kwargs)

        # Применяем декораторы поведения
        from .decorators import NotifiableBehavior, LoggableBehavior

        client = NotifiableBehavior(client)
        client = LoggableBehavior(client)

        client.notify(f"Добро пожаловать в дизайн-студию, {client.full_name}!")
        client.log_action("Клиент зарегистрирован")

        return client


class ProjectCreationStrategy(ProjectStrategy):
    """Стратегия создания проекта из заявки"""

    def handle_project(self, project, **kwargs):
        from .factories import DesignStudioFactory
        from .decorators import NotifiableBehavior, LoggableBehavior, StatusChangeBehavior

        factory = DesignStudioFactory()

        if not project.application:
            raise ValueError("Проект должен быть связан с заявкой")

        # Создаем бриф из заявки если его нет
        if not project.brief:
            brief = factory.create_brief_from_application(project.application)
            project.brief = brief
            project.save()

        # Применяем декораторы поведения
        project = StatusChangeBehavior(project)
        project = LoggableBehavior(project)

        project.change_status('in_progress')
        project.log_action(f"Проект создан из заявки #{project.application.id}")

        return project


class TaskAssignmentStrategy(ObjectStrategy):
    """Стратегия назначения задач"""

    def execute(self, obj, **kwargs):
        from .models import Task

        task = obj if isinstance(obj, Task) else None

        if not task:
            task = Task.objects.create(**kwargs)

        from .decorators import NotifiableBehavior, LoggableBehavior

        task = NotifiableBehavior(task)
        task = LoggableBehavior(task)

        if task.assigned_to:
            task.notify(f"Вам назначена задача: {task.title}")

        task.log_action(f"Задача назначена дизайнеру {task.assigned_to}")

        return task


class PaymentProcessingStrategy(ObjectStrategy):
    """Стратегия обработки платежей"""

    def execute(self, obj, **kwargs):
        from .models import Payment

        payment = obj if isinstance(obj, Payment) else None

        if not payment:
            payment = Payment.objects.create(**kwargs)

        from .decorators import NotifiableBehavior, LoggableBehavior

        payment = NotifiableBehavior(payment)
        payment = LoggableBehavior(payment)

        # Логика обработки платежа
        if payment.amount > 0:
            payment.status = 'completed'
            payment.paid_at = timezone.now()
            payment.save()

            payment.notify(f"Платеж на сумму {payment.amount} руб. успешно обработан")
            payment.log_action("Платеж обработан")

        return payment


class ContractManagementStrategy(ObjectStrategy):
    """Стратегия управления договорами"""

    def execute(self, obj, **kwargs):
        from .models import Contract

        contract = obj if isinstance(obj, Contract) else None

        if not contract:
            contract = Contract.objects.create(**kwargs)

        from .decorators import NotifiableBehavior, LoggableBehavior, StatusChangeBehavior

        contract = StatusChangeBehavior(contract)
        contract = LoggableBehavior(contract)
        contract = NotifiableBehavior(contract)

        if contract.status == 'signed':
            contract.signed_at = timezone.now()
            contract.save()
            contract.notify(f"Договор {contract.contract_number} подписан")

        contract.log_action(f"Договор {contract.contract_number} обновлен")

        return contract


class AIGenerationStrategy(ObjectStrategy):
    """Стратегия AI-генерации контента"""

    def execute(self, obj, **kwargs):
        from .models import AIGeneration

        generation = obj if isinstance(obj, AIGeneration) else None

        if not generation:
            generation = AIGeneration.objects.create(**kwargs)

        # Симуляция AI-генерации
        if generation.generation_type == 'style_idea':
            generation.result = self._generate_style_idea(generation.input_data)
        elif generation.generation_type == 'layout':
            generation.result = self._generate_layout(generation.input_data)
        elif generation.generation_type == 'color_scheme':
            generation.result = self._generate_color_scheme(generation.input_data)

        generation.save()

        from .decorators import LoggableBehavior
        generation = LoggableBehavior(generation)
        generation.log_action(f"AI генерация типа {generation.generation_type} выполнена")

        return generation

    def _generate_style_idea(self, input_data):
        return f"Сгенерирована стилевая идея на основе: {input_data}"

    def _generate_layout(self, input_data):
        return f"Сгенерирована планировка на основе: {input_data}"

    def _generate_color_scheme(self, input_data):
        return f"Сгенерирована цветовая гамма на основе: {input_data}"


class MessageHandlingStrategy(ObjectStrategy):
    """Стратегия обработки сообщений"""

    def execute(self, obj, **kwargs):
        from .models import Message

        message = obj if isinstance(obj, Message) else None

        if not message:
            message = Message.objects.create(**kwargs)

        from .decorators import NotifiableBehavior

        # Отправка уведомления получателю
        if message.sender_type == 'client':
            # Уведомляем дизайнера
            if message.project.designer:
                notifier = NotifiableBehavior(message.project.designer)
                notifier.notify(f"Новое сообщение от клиента: {message.text[:100]}")

        return message