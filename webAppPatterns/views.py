from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.views.generic import CreateView, DetailView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.shortcuts import render, get_object_or_404, redirect

from .models import DesignProject, WorkflowTask, Client, Designer, Contract, Payment
from .workflow_service import WorkflowService
from .services import DesignStudioService, ProjectWorkflowService
from .decorators import NotifiableBehavior, VersionControlBehavior, LoggableBehavior
from .models import (
    Project, Task, Moodboard, Room, File, Message, Contract, Payment, Client
)
from django.db.models import Sum, Avg, Count
from django.utils import timezone
from datetime import timedelta
import json
from webAppPatterns.trend_analysis import PaymentTrendAnalyzer
from webAppPatterns.math_model_integration import MathModelIntegration
from webAppPatterns.singleton import Logger

class HomePageView(TemplateView):
    template_name = 'webAppPatterns/home.html'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.logger = Logger()
        self.math_integrator = None  # Будет инициализирован в get_context_data

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        self.logger.log("Начало анализа платежей для страницы /home")

        # Получаем все оплаченные платежи
        paid_payments = Payment.objects.filter(
            status='paid',
            paid_at__isnull=False
        )

        print(f"Найдено оплаченных платежей: {paid_payments.count()}")

        # Анализ тренда
        analyzer = PaymentTrendAnalyzer(paid_payments)
        trend_analysis = analyzer.analyze()

        # Подготовка данных для графиков
        if trend_analysis.get('has_data'):
            context['trend_analysis'] = trend_analysis
            context['chart_data'] = json.dumps(trend_analysis['chart_data'], default=str)
            context['statistics'] = trend_analysis['statistics']
            context['forecasts'] = trend_analysis['forecasts'][:7] if trend_analysis.get('forecasts') else []
        else:
            context['trend_analysis'] = {'has_data': False}
            context['chart_data'] = json.dumps({})

        # Общая статистика по платежам
        context['total_payments'] = paid_payments.count()
        context['total_amount'] = paid_payments.aggregate(total=Sum('amount'))['total'] or 0
        context['avg_payment'] = paid_payments.aggregate(avg=Avg('amount'))['avg'] or 0

        # Платежи за последние 30 дней
        last_month = timezone.now() - timedelta(days=30)
        recent_payments = paid_payments.filter(paid_at__gte=last_month)
        context['recent_payments_count'] = recent_payments.count()
        context['recent_payments_amount'] = recent_payments.aggregate(total=Sum('amount'))['total'] or 0

        # Общая статистика по проектам
        context['active_projects'] = Project.objects.filter(
            status__in=['in_progress', 'review']
        ).count()
        context['completed_projects'] = Project.objects.filter(status='completed').count()
        context['total_clients'] = Client.objects.count()
        context['draft_projects'] = Project.objects.filter(status='draft').count()
        context['cancelled_projects'] = Project.objects.filter(status='cancelled').count()

        # Статистика по платежам за последние месяцы
        current_date = timezone.now()
        months_data = []
        for i in range(6):
            month_start = current_date.replace(day=1) - timedelta(days=30 * i)
            month_end = (month_start + timedelta(days=32)).replace(day=1)

            month_payments = paid_payments.filter(
                paid_at__gte=month_start,
                paid_at__lt=month_end
            )

            months_data.append({
                'month': month_start.strftime('%B %Y'),
                'amount': month_payments.aggregate(total=Sum('amount'))['total'] or 0,
                'count': month_payments.count()
            })

        context['months_data'] = months_data

        # Топ проектов по платежам
        top_projects = Project.objects.filter(
            payments__status='paid'
        ).annotate(
            total_paid=Sum('payments__amount')
        ).order_by('-total_paid')[:5]

        context['top_projects'] = top_projects

        # Статистика по способам оплаты
        payment_methods = paid_payments.values('payment_method').annotate(
            total=Sum('amount'),
            count=Count('id')
        )
        context['payment_methods'] = payment_methods

        # ========== ИНТЕГРАЦИЯ С ПАТТЕРНАМИ ==========
        # Инициализируем интегратор
        self.math_integrator = MathModelIntegration(self)

        # Обрабатываем данные через фасад
        context = self.math_integrator.process_view_data(context)

        # Проверяем, нужно ли сохранить визуализацию
        if hasattr(self, 'request') and self.request.GET.get('save_visualization'):
            save_path = self.request.GET.get('save_path',
                                             f"saved_models/model_{timezone.now().strftime('%Y%m%d_%H%M%S')}.png")
            self.math_integrator.save_current_visualization(save_path)
            context['visualization_saved'] = True
            context['save_path'] = save_path

        # Добавляем кнопки для работы с паттернами в контекст
        context['show_pattern_controls'] = True

        self.logger.log(f"Анализ завершен. Найдено платежей: {paid_payments.count()}")

        return context

class ClientRegistrationView(CreateView):
    model = Client
    fields = ['full_name', 'email', 'phone']
    success_url = reverse_lazy('client_dashboard')

    def form_valid(self, form):
        service = DesignStudioService()
        client = service.register_client(form.cleaned_data)

        # Применяем дополнительные декораторы
        client = VersionControlBehavior(client)
        client.save_version()

        return super().form_valid(form)


class ProjectDetailView(LoginRequiredMixin, DetailView):
    model = Project

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        project = self.get_object()

        # Применяем декораторы для расширенного функционала
        project = NotifiableBehavior(project)
        project = LoggableBehavior(project)

        context['tasks'] = project.tasks.all()
        context['messages'] = project.messages.all()
        context['payments'] = project.payments.all()

        # Логируем просмотр проекта
        project.log_action(f"Проект просмотрен пользователем {self.request.user}")

        return context

    def post(self, request, *args, **kwargs):
        project = self.get_object()
        workflow_service = ProjectWorkflowService(project.id)

        if 'move_to_next_stage' in request.POST:
            workflow_service.move_to_next_stage()

        return self.get(request, *args, **kwargs)


@csrf_exempt
@require_http_methods(["POST"])
def business_view(request):
    """
    API представление для запуска бизнес-процесса через POST запрос
    """
    try:
        # Получаем данные из запроса
        data = json.loads(request.body)
        project_id = data.get('project_id')
        workflow_type = data.get('workflow_type', 'full')

        if not project_id:
            return JsonResponse({
                'success': False,
                'message': 'Не указан ID проекта'
            }, status=400)

        # Запускаем бизнес-процесс
        result = run_business_process(project_id, workflow_type)

        if result['success']:
            return JsonResponse(result)
        else:
            return JsonResponse(result, status=500)

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Неверный формат JSON'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Внутренняя ошибка сервера: {str(e)}'
        }, status=500)


# ============================================
# Представление для главной страницы
# ============================================

def index_view(request):
    """Главная страница"""
    # Используем правильную модель DesignProject
    total_projects = DesignProject.objects.count()
    active_projects = DesignProject.objects.exclude(status__in=['COMPLETED', 'CANCELLED']).count()
    completed_projects = DesignProject.objects.filter(status='COMPLETED').count()

    context = {
        'title': 'BPMN Workflow система',
        'total_projects': total_projects,
        'active_projects': active_projects,
        'completed_projects': completed_projects,
    }
    return render(request, 'webAppPatterns/index.html', context)




def select_project_view(request):
    """Представление для выбора проекта"""
    # Получаем только активные проекты (не завершенные и не отмененные)
    projects = DesignProject.objects.exclude(
        status__in=['COMPLETED', 'CANCELLED']
    ).select_related('client', 'designer')

    # Для отладки - выводим в консоль
    print(f"Найдено проектов: {projects.count()}")
    for p in projects:
        print(f"  - {p.id}: {p.title} (статус: {p.status})")

    context = {
        'projects': projects,
        'title': 'Выбор проекта для BPMN процесса'
    }
    return render(request, 'webAppPatterns/select_project.html', context)


def run_workflow_view(request, project_id):
    """Представление для запуска workflow для выбранного проекта"""

    if request.method == 'POST':
        workflow_type = request.POST.get('workflow_type', 'full')

        try:
            # Запускаем workflow
            result = WorkflowService.run_workflow_for_project(project_id, workflow_type)

            if result['success']:
                messages.success(request, f'Workflow для проекта "{result["project"].title}" успешно выполнен!')
            else:
                messages.warning(request, f'Workflow завершен с ошибками. Проверьте логи.')

            # Перенаправляем на страницу результатов
            return redirect('workflow_results', project_id=project_id)

        except Exception as e:
            messages.error(request, f'Ошибка при выполнении workflow: {str(e)}')
            return redirect('select_project')

    # GET запрос - показываем форму запуска
    project = get_object_or_404(DesignProject, id=project_id)

    context = {
        'project': project,
        'workflow_types': [
            ('full', 'Полный workflow'),
            ('express', 'Экспресс workflow')
        ],
        'title': f'Запуск BPMN процесса - {project.title}'
    }
    return render(request, 'webAppPatterns/run_workflow.html', context)


def workflow_results_view(request, project_id):
    """Представление для отображения результатов выполнения workflow"""
    project = get_object_or_404(DesignProject, id=project_id)
    tasks = WorkflowTask.objects.filter(project=project)
    status_info = WorkflowService.get_project_status(project_id)

    context = {
        'project': project,
        'tasks': tasks,
        'status_info': status_info,
        'title': f'Результаты workflow - {project.title}'
    }
    return render(request, 'webAppPatterns/workflow_results.html', context)


def project_tasks_view(request, project_id):
    """API представление для получения задач проекта (AJAX)"""
    project = get_object_or_404(DesignProject, id=project_id)
    tasks = WorkflowTask.objects.filter(project=project)

    tasks_data = [
        {
            'id': task.id,
            'name': task.name,
            'description': task.description,
            'status': task.status,
            'assigned_to': task.assigned_to,
            'completed_at': task.completed_at.strftime('%Y-%m-%d %H:%M:%S') if task.completed_at else None
        }
        for task in tasks
    ]

    return JsonResponse({
        'project_id': project.id,
        'project_title': project.title,
        'project_status': project.status,
        'tasks': tasks_data
    })


def run_business_process(project_id: int, workflow_type: str = 'full') -> dict:
    """
    Запуск бизнес-процесса для проекта
    """
    try:
        result = WorkflowService.run_workflow_for_project(project_id, workflow_type)
        return {
            'success': result['success'],
            'message': result['message'],
            'project_id': project_id,
            'data': result
        }
    except Exception as e:
        return {
            'success': False,
            'message': f'Ошибка при выполнении бизнес-процесса: {str(e)}',
            'project_id': project_id,
            'error': str(e)
        }


@csrf_exempt
@require_http_methods(["POST"])
def business_view(request):
    """API представление для запуска бизнес-процесса через POST запрос"""
    try:
        data = json.loads(request.body)
        project_id = data.get('project_id')
        workflow_type = data.get('workflow_type', 'full')

        if not project_id:
            return JsonResponse({
                'success': False,
                'message': 'Не указан ID проекта'
            }, status=400)

        result = run_business_process(project_id, workflow_type)

        if result['success']:
            return JsonResponse(result)
        else:
            return JsonResponse(result, status=500)

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Неверный формат JSON'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Внутренняя ошибка сервера: {str(e)}'
        }, status=500)


def process_business_request(request):
    """Универсальный обработчик для бизнес-процессов"""
    if request.method == 'POST':
        project_id = request.POST.get('project_id') or request.GET.get('project_id')
        workflow_type = request.POST.get('workflow_type', 'full')

        if not project_id:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Не указан ID проекта'}, status=400)
            messages.error(request, 'Не указан ID проекта')
            return redirect('select_project')

        result = run_business_process(int(project_id), workflow_type)

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse(result)

        if result['success']:
            messages.success(request, result['message'])
            return redirect('workflow_results', project_id=project_id)
        else:
            messages.error(request, result['message'])
            return redirect('select_project')

    project_id = request.GET.get('project_id')
    if project_id:
        return redirect('run_workflow', project_id=project_id)
    else:
        return redirect('select_project')