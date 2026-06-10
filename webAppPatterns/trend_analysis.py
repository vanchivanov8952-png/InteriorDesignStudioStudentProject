import numpy as np
from datetime import datetime, timedelta
from django.utils import timezone
from decimal import Decimal
import json
from django.db.models import Sum


class PaymentTrendAnalyzer:
    """Класс для анализа тренда платежей"""

    def __init__(self, payments_queryset):
        """
        Инициализация анализатора
        :param payments_queryset: QuerySet модели Payment
        """
        self.payments = payments_queryset
        self.dates = []
        self.amounts = []
        self._prepare_data()

    def _prepare_data(self):
        """Подготовка данных для анализа"""
        # Сортируем платежи по дате
        sorted_payments = self.payments.order_by('paid_at')

        for payment in sorted_payments:
            if payment.paid_at and payment.status == 'paid':  # Исправлено: 'paid' вместо 'completed'
                # Конвертируем дату в числовой формат (дни от минимальной даты)
                self.dates.append(payment.paid_at)
                self.amounts.append(float(payment.amount))

        print(f"Подготовлено данных для анализа: {len(self.dates)} платежей")  # Для отладки

    def _date_to_numeric(self, date):
        """Конвертация даты в числовой формат"""
        if not self.dates:
            return 0
        min_date = min(self.dates)
        return (date - min_date).days

    def _calculate_linear_regression(self):
        """Расчет линейной регрессии (метод наименьших квадратов)"""
        if len(self.dates) < 2:
            return None, None

        # Конвертируем даты в числовые значения
        x = np.array([self._date_to_numeric(date) for date in self.dates])
        y = np.array(self.amounts)

        # Расчет коэффициентов линейной регрессии
        n = len(x)

        # Метод наименьших квадратов
        x_mean = np.mean(x)
        y_mean = np.mean(y)

        numerator = np.sum((x - x_mean) * (y - y_mean))
        denominator = np.sum((x - x_mean) ** 2)

        if denominator == 0:
            slope = 0
        else:
            slope = numerator / denominator

        intercept = y_mean - slope * x_mean

        # Расчет коэффициента детерминации R²
        y_pred = slope * x + intercept
        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - y_mean) ** 2)

        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0

        return {
            'slope': slope,  # Наклон линии тренда
            'intercept': intercept,  # Свободный член
            'r_squared': r_squared,  # Коэффициент детерминации
            'equation': f"y = {slope:.2f}x + {intercept:.2f}"
        }

    def _calculate_polynomial_trend(self, degree=2):
        """Расчет полиномиального тренда"""
        if len(self.dates) < degree + 1:
            return None

        x = np.array([self._date_to_numeric(date) for date in self.dates])
        y = np.array(self.amounts)

        # Полиномиальная регрессия
        coefficients = np.polyfit(x, y, degree)
        polynomial = np.poly1d(coefficients)

        # Расчет R²
        y_pred = polynomial(x)
        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0

        return {
            'coefficients': coefficients.tolist(),
            'polynomial': polynomial,
            'r_squared': r_squared,
            'degree': degree,
            'equation': self._polynomial_to_string(coefficients)
        }

    def _polynomial_to_string(self, coefficients):
        """Преобразование полиномиальных коэффициентов в строку"""
        terms = []
        degree = len(coefficients) - 1
        for i, coef in enumerate(coefficients):
            power = degree - i
            if power > 1:
                terms.append(f"{coef:.2f}x^{power}")
            elif power == 1:
                terms.append(f"{coef:.2f}x")
            else:
                terms.append(f"{coef:.2f}")
        return "y = " + " + ".join(terms)

    def _calculate_moving_average(self, window=3):
        """Расчет скользящей средней"""
        if len(self.amounts) < window:
            return self.amounts

        moving_avg = []
        for i in range(len(self.amounts)):
            if i < window - 1:
                moving_avg.append(None)
            else:
                avg = sum(self.amounts[i - window + 1:i + 1]) / window
                moving_avg.append(avg)

        return moving_avg

    def _calculate_exponential_smoothing(self, alpha=0.3):
        """Экспоненциальное сглаживание"""
        if not self.amounts:
            return []

        smoothed = [self.amounts[0]]
        for i in range(1, len(self.amounts)):
            smoothed_value = alpha * self.amounts[i] + (1 - alpha) * smoothed[-1]
            smoothed.append(smoothed_value)

        return smoothed

    def _detect_trend_direction(self, slope):
        """Определение направления тренда"""
        if slope > 1000:
            return "Сильный рост 📈"
        elif slope > 100:
            return "Умеренный рост 📈"
        elif slope > 0:
            return "Слабый рост ↗️"
        elif slope == 0:
            return "Стабильность ➡️"
        elif slope > -100:
            return "Слабый спад ↘️"
        elif slope > -1000:
            return "Умеренный спад 📉"
        else:
            return "Сильный спад 📉"

    def _calculate_statistics(self):
        """Расчет статистических показателей"""
        if not self.amounts:
            return {
                'total_amount': 0,
                'average_amount': 0,
                'median_amount': 0,
                'std_deviation': 0,
                'min_amount': 0,
                'max_amount': 0,
                'total_payments': 0,
                'growth_rate': 0
            }

        amounts_array = np.array(self.amounts)

        return {
            'total_amount': sum(self.amounts),
            'average_amount': np.mean(amounts_array),
            'median_amount': np.median(amounts_array),
            'std_deviation': np.std(amounts_array),
            'min_amount': min(self.amounts),
            'max_amount': max(self.amounts),
            'total_payments': len(self.amounts),
            'growth_rate': self._calculate_growth_rate()
        }

    def _calculate_growth_rate(self):
        """Расчет темпа роста"""
        if len(self.amounts) < 2:
            return 0

        first_amount = self.amounts[0]
        last_amount = self.amounts[-1]

        if first_amount == 0:
            return 0

        growth_rate = ((last_amount - first_amount) / first_amount) * 100
        return growth_rate

    def _forecast_future(self, regression_result, days_ahead=30):
        """Прогнозирование будущих платежей"""
        if not regression_result or len(self.dates) < 2:
            return []

        last_date = max(self.dates)
        slope = regression_result['slope']
        intercept = regression_result['intercept']

        forecasts = []
        for i in range(1, days_ahead + 1):
            future_date = last_date + timedelta(days=i)
            future_x = self._date_to_numeric(future_date)
            future_amount = slope * future_x + intercept

            forecasts.append({
                'date': future_date.strftime('%Y-%m-%d'),
                'predicted_amount': max(0, future_amount),  # Не может быть отрицательным
                'day': i
            })

        return forecasts

    def analyze(self):
        """Основной метод анализа тренда"""
        if len(self.dates) < 2:
            return {
                'error': f'Недостаточно данных для анализа (найдено {len(self.dates)} платежей, минимум 2)',
                'has_data': False
            }

        # Расчет различных моделей тренда
        linear_trend = self._calculate_linear_regression()
        polynomial_trend = self._calculate_polynomial_trend(degree=2)

        # Выбор лучшей модели на основе R²
        best_model = None
        best_r_squared = -1

        if linear_trend and linear_trend['r_squared'] > best_r_squared:
            best_model = {'type': 'linear', 'data': linear_trend}
            best_r_squared = linear_trend['r_squared']

        if polynomial_trend and polynomial_trend['r_squared'] > best_r_squared:
            best_model = {'type': 'polynomial', 'data': polynomial_trend}
            best_r_squared = polynomial_trend['r_squared']

        # Прогнозирование
        forecasts = self._forecast_future(linear_trend, days_ahead=30) if linear_trend else []

        # Статистика
        statistics = self._calculate_statistics()

        # Подготовка данных для графика
        chart_data = self._prepare_chart_data(linear_trend, polynomial_trend)

        return {
            'has_data': True,
            'best_model': best_model,
            'linear_trend': linear_trend,
            'polynomial_trend': polynomial_trend,
            'moving_average': self._calculate_moving_average(),
            'exponential_smoothing': self._calculate_exponential_smoothing(),
            'trend_direction': self._detect_trend_direction(linear_trend['slope'] if linear_trend else 0),
            'statistics': statistics,
            'forecasts': forecasts,
            'chart_data': chart_data,
            'data_points': len(self.dates),
            'date_range': {
                'start': min(self.dates).strftime('%Y-%m-%d') if self.dates else None,
                'end': max(self.dates).strftime('%Y-%m-%d') if self.dates else None
            }
        }

    def _prepare_chart_data(self, linear_trend, polynomial_trend):
        """Подготовка данных для построения графика"""
        if not self.dates:
            return {}

        x_numeric = [self._date_to_numeric(date) for date in self.dates]

        # Фактические данные
        actual_data = {
            'dates': [date.strftime('%Y-%m-%d') for date in self.dates],
            'amounts': self.amounts,
            'x_numeric': x_numeric
        }

        # Линия тренда
        trend_line = []
        if linear_trend:
            for x in x_numeric:
                y = linear_trend['slope'] * x + linear_trend['intercept']
                trend_line.append(max(0, y))

        # Полиномиальный тренд
        polynomial_line = []
        if polynomial_trend:
            polynomial = polynomial_trend['polynomial']
            for x in x_numeric:
                y = polynomial(x)
                polynomial_line.append(max(0, y))

        return {
            'actual': actual_data,
            'trend_line': trend_line,
            'polynomial_line': polynomial_line
        }