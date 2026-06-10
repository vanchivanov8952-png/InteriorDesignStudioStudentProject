from django.shortcuts import get_object_or_404
from django.db import transaction
from datetime import datetime
from typing import Dict, Any, Optional

from .models import DesignProject, WorkflowTask
from .bpmn_template import (
    InteriorDesignWorkflow,
    ExpressDesignWorkflow,
    BPMNProject,  # Импортируем переименованный класс
    ProjectStatus,
    PaymentStatus
)


class WorkflowService:
    """Сервис для управления BPMN процессами"""

    @staticmethod
    def get_available_projects():
        """Получить список доступных проектов для выполнения workflow"""
        return DesignProject.objects.exclude(
            status__in=['COMPLETED', 'CANCELLED']
        ).select_related('client', 'designer')

    @staticmethod
    def get_project_by_id(project_id: int):
        """Получить проект по ID"""
        return get_object_or_404(DesignProject, id=project_id)

    @staticmethod
    @transaction.atomic
    def run_workflow_for_project(project_id: int, workflow_type: str = 'full') -> Dict[str, Any]:
        """
        Запустить workflow для конкретного проекта

        Args:
            project_id: ID проекта
            workflow_type: 'full' или 'express'

        Returns:
            Dict с результатами выполнения
        """
        # Получаем проект из БД
        db_project = WorkflowService.get_project_by_id(project_id)

        # Очищаем старые задачи перед новым запуском
        WorkflowTask.objects.filter(project=db_project).delete()

        # Создаем BPMN проект (НЕ Django модель!)
        bpmn_project = BPMNProject(
            id=db_project.id,
            contract=db_project.contract,
            title=db_project.title,
            client_name=db_project.client.name if db_project.client else "Не указан",
            designer_name=db_project.designer.name if db_project.designer else "Не назначен",
            status=ProjectStatus[
                db_project.status] if db_project.status in ProjectStatus.__members__ else ProjectStatus.DRAFT,
            budget=db_project.budget,
            created_at=db_project.created_at,
            completed_at=db_project.completed_at,
            brief_data=db_project.brief_data or {},
            concept_data=db_project.concept_data or {},
            layout_data=db_project.layout_data or {},
            payment_amount=db_project.payment_amount,
            payment_status=PaymentStatus[
                db_project.payment_status] if db_project.payment_status in PaymentStatus.__members__ else PaymentStatus.NOT_PAID
        )

        # Добавляем ссылки на реальные объекты Django
        bpmn_project.client = db_project.client
        bpmn_project.designer = db_project.designer

        # Выбираем тип workflow
        if workflow_type == 'express':
            workflow = ExpressDesignWorkflow(bpmn_project)
        else:
            workflow = InteriorDesignWorkflow(bpmn_project)

        # Запускаем workflow
        success = workflow.execute_workflow()

        # Сохраняем задачи в БД
        for i, task in enumerate(workflow.tasks):
            WorkflowTask.objects.create(
                project=db_project,
                name=task.name,
                description=task.description,
                status=task.status.name if hasattr(task.status, 'name') else str(task.status),
                assigned_to=task.assigned_to,
                created_at=task.created_at,
                completed_at=task.completed_at,
                result_data=task.result_data,
                step_order=i
            )

        # Обновляем статус проекта в БД
        db_project.status = bpmn_project.status.name
        db_project.brief_data = bpmn_project.brief_data
        db_project.concept_data = bpmn_project.concept_data
        db_project.layout_data = bpmn_project.layout_data
        db_project.payment_amount = bpmn_project.payment_amount
        db_project.payment_status = bpmn_project.payment_status.name

        if success:
            db_project.completed_at = bpmn_project.completed_at or datetime.now()

        db_project.save()

        return {
            'success': success,
            'project': db_project,
            'tasks': workflow.tasks,
            'message': 'Проект успешно выполнен' if success else 'Проект не завершен из-за ошибок'
        }

    @staticmethod
    def get_project_tasks(project_id: int):
        """Получить все задачи для проекта"""
        return WorkflowTask.objects.filter(project_id=project_id)

    @staticmethod
    def get_project_status(project_id: int):
        """Получить текущий статус проекта"""
        project = get_object_or_404(DesignProject, id=project_id)
        tasks = WorkflowTask.objects.filter(project=project)

        completed_tasks = tasks.filter(status='COMPLETED').count()
        total_tasks = tasks.count()

        return {
            'project_status': project.status,
            'tasks_completed': completed_tasks,
            'tasks_total': total_tasks,
            'progress': (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        }