from django.http import JsonResponse
from django.views.generic import View
from .models import Payment
from .trend_analysis import PaymentTrendAnalyzer

from django.http import JsonResponse
from webAppPatterns.math_model_integration import MathModelIntegration


def iterate_models_api(request):
    """API для демонстрации работы итератора"""
    iterator_type = request.GET.get('type', 'time')

    integrator = MathModelIntegration(None)
    iterator = integrator.iterate_models(iterator_type)

    models_list = []
    for model in iterator:
        models_list.append(
            f"{model.name} (R²={model.analysis_results.get('best_model', {}).get('data', {}).get('r_squared', 0):.2f})")

    return JsonResponse({
        'count': len(models_list),
        'models': models_list[:10]  # Показываем первые 10
    })

class PaymentTrendAPIView(View):
    """API для получения данных о тренде платежей в JSON формате"""

    def get(self, request):
        payments = Payment.objects.filter(status='completed', paid_at__isnull=False)
        analyzer = PaymentTrendAnalyzer(payments)
        analysis = analyzer.analyze()

        return JsonResponse(analysis)