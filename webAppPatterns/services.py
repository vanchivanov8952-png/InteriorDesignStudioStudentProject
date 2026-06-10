from django.db import transaction
from .factories import DesignStudioFactory, ProjectFactory
from .strategies import (
    ClientRegistrationStrategy, ProjectCreationStrategy, TaskAssignmentStrategy,
    PaymentProcessingStrategy, ContractManagementStrategy, AIGenerationStrategy,
    MessageHandlingStrategy
)
from .decorators import NotifiableBehavior, LoggableBehavior, WorkflowBehavior


class DesignStudioService:
    """Сервис для управления бизнес-логикой студии"""

    def __init__(self):
        self.factory = DesignStudioFactory()

    @transaction.atomic
    def register_client(self, client_data):
        """Регистрация нового клиента"""
        strategy = ClientRegistrationStrategy()
        client = strategy.execute(None, **client_data)
        return client

    @transaction.atomic
    def create_project_from_application(self, application_id, project_data):
        """Создание проекта из заявки"""
        from .models import Application, Project

        application = Application.objects.get(id=application_id)


        project_data['application'] = application
        project_data['client'] = application.client
        project_data['budget'] = application.budget

        project = self.factory.create_project(**project_data)

        strategy = ProjectCreationStrategy()
        project = strategy.handle_project(project)

        return project

    @transaction.atomic
    def assign_task_to_designer(self, task_data):
        """Назначение задачи дизайнеру"""
        strategy = TaskAssignmentStrategy()
        task = strategy.execute(None, **task_data)
        return task

    @transaction.atomic
    def process_project_payment(self, project_id, payment_data):
        """Обработка платежа по проекту"""
        from .models import Project

        project = Project.objects.get(id=project_id)
        payment_data['project'] = project

        strategy = PaymentProcessingStrategy()
        payment = strategy.execute(None, **payment_data)

        # Применяем декоратор к проекту для логирования
        project = LoggableBehavior(project)
        project.log_action(f"Платеж на сумму {payment.amount} руб. обработан")

        return payment

    @transaction.atomic
    def manage_contract(self, contract_data):
        """Управление договором"""
        strategy = ContractManagementStrategy()
        contract = strategy.execute(None, **contract_data)

        # Применяем workflow для договора
        contract = WorkflowBehavior(contract)
        stages = ['draft', 'sent', 'signed']
        contract.process_through_stages(stages)

        return contract

    @transaction.atomic
    def generate_ai_content(self, project_id, generation_data):
        """Генерация AI-контента для проекта"""
        from .models import Project

        project = Project.objects.get(id=project_id)
        generation_data['project'] = project

        strategy = AIGenerationStrategy()
        generation = strategy.execute(None, **generation_data)

        # Применяем декоратор к проекту для уведомления
        project = NotifiableBehavior(project)
        project.notify(f"Сгенерирован новый AI-контент для проекта {project.title}")

        return generation

    def send_project_message(self, message_data):
        """Отправка сообщения по проекту"""
        strategy = MessageHandlingStrategy()
        message = strategy.execute(None, **message_data)
        return message


class ProjectWorkflowService:
    """Сервис для управления workflow проекта"""

    def __init__(self, project_id):
        from .models import Project
        self.project = Project.objects.get(id=project_id)
        self.factory = ProjectFactory(self.project)

    def move_to_next_stage(self):
        """Перевод проекта на следующий этап"""
        stages = ['draft', 'in_progress', 'review', 'completed']

        current_index = stages.index(self.project.status)

        if current_index < len(stages) - 1:
            next_stage = stages[current_index + 1]

            # Применяем декораторы
            self.project = NotifiableBehavior(self.project)
            self.project = LoggableBehavior(self.project)

            self.project.change_status(next_stage)

            if next_stage == 'completed':
                from django.utils import timezone
                self.project.completed_at = timezone.now()
                self.project.save()
                self.project.notify(f"Проект {self.project.title} успешно завершен!")

            return True
        return False

    def create_project_tasks(self, tasks_data):
        """Создание задач для проекта"""
        tasks = []
        for task_data in tasks_data:
            task = self.factory.create_task(**task_data)
            tasks.append(task)
        return tasks