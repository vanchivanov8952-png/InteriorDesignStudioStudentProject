from django.core.management.base import BaseCommand
from webAppPatterns.workflow_service import WorkflowService


class Command(BaseCommand):
    help = 'Запуск BPMN workflow для указанного проекта'

    def add_arguments(self, parser):
        parser.add_argument('project_id', type=int, help='ID проекта')
        parser.add_argument('--type', type=str, default='full',
                            choices=['full', 'express'],
                            help='Тип workflow (full или express)')

    def handle(self, *args, **options):
        project_id = options['project_id']
        workflow_type = options['type']

        self.stdout.write(f'Запуск {workflow_type} workflow для проекта {project_id}...')

        result = WorkflowService.run_workflow_for_project(project_id, workflow_type)

        if result['success']:
            self.stdout.write(
                self.style.SUCCESS(f'Workflow успешно выполнен! Статус проекта: {result["project"].status}')
            )
        else:
            self.stdout.write(
                self.style.ERROR(f'Ошибка выполнения workflow: {result["message"]}')
            )

        # Выводим список задач
        self.stdout.write('\nВыполненные задачи:')
        for i, task in enumerate(result['tasks'], 1):
            self.stdout.write(f'{i}. {task.name} - {task.status}')