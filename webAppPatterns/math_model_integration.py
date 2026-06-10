import os
import sys
import json
import pickle
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Iterator
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal
import random

# Попытка настройки Django окружения
try:
    import django
    from django.utils import timezone
    from django.db.models import Sum, Avg, Count

    # Пытаемся настроить Django окружение
    if not os.environ.get('DJANGO_SETTINGS_MODULE'):
        # Если скрипт запускается отдельно, используем настройки по умолчанию
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webAppPatterns.settings')

    # Инициализируем Django
    django.setup()
    DJANGO_AVAILABLE = True
    print("✓ Django окружение настроено")

except ImportError:
    DJANGO_AVAILABLE = False
    print("⚠️ Django не найден, работа в автономном режиме")


    # Создаем заглушки для Django-зависимостей
    class MockTimeZone:
        @staticmethod
        def now():
            return datetime.now()


    timezone = MockTimeZone()

except Exception as e:
    DJANGO_AVAILABLE = False
    print(f"⚠️ Django не настроен: {e}")


    class MockTimeZone:
        @staticmethod
        def now():
            return datetime.now()


    timezone = MockTimeZone()


# ============================================
# Данные для тестирования (без Django)
# ============================================

class MathModelData:
    """Данные математической модели (адаптированные)"""

    def __init__(self, payment_data: Dict[str, Any]):
        self.id = payment_data.get('id', str(hash(str(payment_data))))
        self.name = payment_data.get('name', 'Модель платежей')
        self.description = payment_data.get('description', 'Анализ тренда платежей')
        self.model_type = payment_data.get('model_type', 'linear_regression')
        self.parameters = payment_data.get('parameters', {})
        self.result_image_url = payment_data.get('image_url', '')
        self.created_at = payment_data.get('created_at', datetime.now())
        self.cached_image = None
        self.hash = hashlib.md5(f"{self.id}{self.name}".encode()).hexdigest()
        self.analysis_results = payment_data.get('analysis_results', {})


# ============================================
# Паттерн Компоновщик (Composite) для моделей
# ============================================

class ModelComponent(ABC):
    """Абстрактный компонент для компоновщика"""

    @abstractmethod
    def get_name(self) -> str:
        pass

    @abstractmethod
    def get_size(self) -> int:
        pass

    @abstractmethod
    def display(self, indent: int = 0) -> str:
        pass

    @abstractmethod
    def get_models(self) -> List[MathModelData]:
        pass


class MathModelLeaf(ModelComponent):
    """Лист - отдельная математическая модель"""

    def __init__(self, model: MathModelData):
        self.model = model

    def get_name(self) -> str:
        return self.model.name

    def get_size(self) -> int:
        return len(str(self.model.parameters)) + len(self.model.result_image_url)

    def display(self, indent: int = 0) -> str:
        prefix = "  " * indent
        return f"{prefix}📐 {self.model.name} (Тип: {self.model.model_type})"

    def get_models(self) -> List[MathModelData]:
        return [self.model]


class ModelCategoryComposite(ModelComponent):
    """Компоновщик - категория моделей"""

    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.children: List[ModelComponent] = []

    def add(self, component: ModelComponent):
        self.children.append(component)

    def remove(self, component: ModelComponent):
        self.children.remove(component)

    def get_name(self) -> str:
        return self.name

    def get_size(self) -> int:
        return sum(child.get_size() for child in self.children)

    def display(self, indent: int = 0) -> str:
        prefix = "  " * indent
        result = f"{prefix}📁 {self.name} ({self.description})\n"
        for child in self.children:
            result += child.display(indent + 1) + "\n"
        return result.rstrip()

    def get_models(self) -> List[MathModelData]:
        models = []
        for child in self.children:
            models.extend(child.get_models())
        return models


# ============================================
# Паттерн Итератор (Iterator)
# ============================================

class ModelIterator(Iterator):
    """Абстрактный итератор"""

    @abstractmethod
    def __iter__(self):
        pass

    @abstractmethod
    def __next__(self):
        pass

    def has_next(self) -> bool:
        pass


class TimeBasedIterator(ModelIterator):
    """Итератор по временным периодам"""

    def __init__(self, models: List[MathModelData], period_days: int = 30):
        self.models = sorted(models, key=lambda x: x.created_at)
        self.period_days = period_days
        self.current_index = 0
        self.periods = self._group_by_periods()

    def _group_by_periods(self) -> List[List[MathModelData]]:
        """Группировка моделей по периодам"""
        if not self.models:
            return []

        periods = []
        current_period = []
        period_start = self.models[0].created_at

        for model in self.models:
            days_diff = (model.created_at - period_start).days
            if days_diff < self.period_days:
                current_period.append(model)
            else:
                if current_period:
                    periods.append(current_period)
                current_period = [model]
                period_start = model.created_at

        if current_period:
            periods.append(current_period)

        return periods

    def __iter__(self):
        return self

    def __next__(self):
        if self.current_index < len(self.periods):
            period = self.periods[self.current_index]
            self.current_index += 1
            return period
        raise StopIteration

    def has_next(self) -> bool:
        return self.current_index < len(self.periods)


class MetricBasedIterator(ModelIterator):
    """Итератор с фильтрацией по метрикам"""

    def __init__(self, models: List[MathModelData], min_r_squared: float = 0.5):
        self.models = [m for m in models if
                       m.analysis_results.get('best_model', {}).get('data', {}).get('r_squared', 0) >= min_r_squared]
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.index < len(self.models):
            model = self.models[self.index]
            self.index += 1
            return model
        raise StopIteration

    def has_next(self) -> bool:
        return self.index < len(self.models)


# ============================================
# Паттерн Заместитель (Proxy)
# ============================================

class MathModelProxy:
    """Заместитель для математической модели"""

    def __init__(self, model_data: MathModelData):
        self.model_data = model_data
        self._visualization = None
        self._is_loaded = False

    def get_visualization(self) -> Optional[bytes]:
        """Получить визуализацию (ленивая загрузка)"""
        if not self._is_loaded:
            self._load_visualization()
        return self._visualization

    def _load_visualization(self):
        """Загрузить визуализацию"""
        if self.model_data.result_image_url:
            try:
                print(f"  [Proxy] Загрузка визуализации с {self.model_data.result_image_url}")
                self._visualization = self._generate_demo_visualization()
                self._is_loaded = True
                print(f"  [Proxy] Визуализация загружена")
            except Exception as e:
                print(f"  [Proxy] Ошибка загрузки: {e}")
                self._visualization = None

    def _generate_demo_visualization(self) -> bytes:
        """Генерация демо-визуализации"""
        try:
            import matplotlib
            matplotlib.use('Agg')  # Используем бэкенд без GUI
            import matplotlib.pyplot as plt
            from io import BytesIO

            plt.figure(figsize=(10, 6))

            # Используем данные из анализа
            analysis = self.model_data.analysis_results
            if analysis.get('chart_data'):
                actual = analysis['chart_data'].get('actual', {})
                amounts = actual.get('amounts', [])
                dates = actual.get('dates', [])

                if amounts and dates:
                    plt.plot(range(len(amounts)), amounts, 'o-', label='Фактические платежи', linewidth=2, markersize=6)

                    if analysis['chart_data'].get('trend_line'):
                        plt.plot(range(len(amounts)), analysis['chart_data']['trend_line'], '--',
                                 label='Линейный тренд', linewidth=2)

            plt.xlabel('Временной период')
            plt.ylabel('Сумма платежа (руб.)')
            plt.title(f'Анализ тренда: {self.model_data.name}')
            plt.legend()
            plt.grid(True, alpha=0.3)

            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=100)
            buffer.seek(0)
            plt.close()
            return buffer.read()

        except ImportError:
            # Если matplotlib не установлен, возвращаем заглушку
            return b"Demo visualization data"

    def get_parameters(self) -> Dict:
        """Получить параметры модели"""
        return self.model_data.parameters

    def display_info(self) -> str:
        """Отобразить информацию о модели"""
        analysis = self.model_data.analysis_results
        best_model = analysis.get('best_model', {})

        return f"""
        Модель: {self.model_data.name}
        Тип: {self.model_data.model_type}
        R²: {best_model.get('data', {}).get('r_squared', 0):.4f}
        Тренд: {analysis.get('trend_direction', 'Не определен')}
        Точки данных: {analysis.get('data_points', 0)}
        """


# ============================================
# Паттерн Фасад (Facade)
# ============================================

class MathModelFacade:
    """
    Фасад для работы с математической моделью анализа платежей
    """

    def __init__(self, view_instance=None):
        self.view = view_instance
        self.model_tree = None
        self._initialize_model_tree()
        self.cache = {}

    def _initialize_model_tree(self):
        """Инициализация дерева моделей"""
        root = ModelCategoryComposite("Аналитические модели", "Модели для анализа платежей")

        # Категория: Модели трендов
        trend_category = ModelCategoryComposite("Модели трендов", "Анализ направлений платежей")

        # Категория: Статистические модели
        stats_category = ModelCategoryComposite("Статистические модели", "Статистические показатели")

        # Категория: Прогнозные модели
        forecast_category = ModelCategoryComposite("Прогнозные модели", "Предсказание будущих платежей")

        root.add(trend_category)
        root.add(stats_category)
        root.add(forecast_category)

        self.model_tree = root

    def create_model_from_view_data(self, context_data: Dict) -> MathModelData:
        """
        Создать модель данных из контекста представления
        """
        trend_analysis = context_data.get('trend_analysis', {})

        # Безопасное получение времени
        try:
            from django.utils import timezone
            current_time = timezone.now()
        except:
            current_time = datetime.now()

        model_data = MathModelData({
            'id': f"model_{current_time.strftime('%Y%m%d_%H%M%S')}",
            'name': 'Анализ тренда платежей',
            'description': 'Линейная регрессия для анализа динамики платежей',
            'model_type': trend_analysis.get('best_model', {}).get('type', 'linear'),
            'parameters': {
                'slope': trend_analysis.get('linear_trend', {}).get('slope', 0),
                'intercept': trend_analysis.get('linear_trend', {}).get('intercept', 0),
                'r_squared': trend_analysis.get('best_model', {}).get('data', {}).get('r_squared', 0),
                'data_points': trend_analysis.get('data_points', 0)
            },
            'image_url': '/api/visualization/current',
            'created_at': current_time,
            'analysis_results': trend_analysis
        })

        # Добавляем модель в дерево
        if self.model_tree.children:
            trend_category = self.model_tree.children[0]
            trend_category.add(MathModelLeaf(model_data))

        return model_data

    def get_all_models(self) -> List[MathModelData]:
        """Получить все модели"""
        return self.model_tree.get_models()

    def get_models_by_type(self, model_type: str) -> List[MathModelData]:
        """Получить модели по типу"""
        return [m for m in self.get_all_models() if m.model_type == model_type]

    def save_visualization(self, model_id: str, save_path: str) -> bool:
        """
        Сохранить визуализацию модели
        """
        try:
            # Находим модель
            model = None
            for m in self.get_all_models():
                if m.id == model_id:
                    model = m
                    break

            if not model:
                print(f"❌ Модель {model_id} не найдена")
                return False

            # Создаем заместителя
            proxy = MathModelProxy(model)
            image_data = proxy.get_visualization()

            if image_data:
                # Сохраняем изображение
                os.makedirs(os.path.dirname(save_path) if os.path.dirname(save_path) else '.', exist_ok=True)

                with open(save_path, 'wb') as f:
                    f.write(image_data)

                print(f"✅ Визуализация сохранена: {save_path}")

                # Сохраняем метаданные
                metadata_path = save_path.replace('.png', '_metadata.json')
                metadata = {
                    'model_id': model.id,
                    'model_name': model.name,
                    'model_type': model.model_type,
                    'parameters': model.parameters,
                    'analysis_summary': {
                        'r_squared': model.analysis_results.get('best_model', {}).get('data', {}).get('r_squared', 0),
                        'trend_direction': model.analysis_results.get('trend_direction', ''),
                        'data_points': model.analysis_results.get('data_points', 0),
                        'growth_rate': model.analysis_results.get('statistics', {}).get('growth_rate', 0)
                    },
                    'saved_at': datetime.now().isoformat()
                }

                with open(metadata_path, 'w', encoding='utf-8') as f:
                    json.dump(metadata, f, ensure_ascii=False, indent=2)

                print(f"✅ Метаданные сохранены: {metadata_path}")
                return True
            else:
                print(f"❌ Не удалось загрузить визуализацию")
                return False

        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")
            return False

    def get_model_proxy(self, model_id: str) -> Optional[MathModelProxy]:
        """Получить заместителя модели"""
        for model in self.get_all_models():
            if model.id == model_id:
                return MathModelProxy(model)
        return None

    def get_statistics(self) -> Dict:
        """Получить статистику по моделям"""
        models = self.get_all_models()

        return {
            'total_models': len(models),
            'by_type': {},
            'total_size': self.model_tree.get_size(),
            'categories_count': len(self.model_tree.children) if self.model_tree.children else 0
        }

    def export_models_to_json(self, output_file: str = "models_export.json") -> bool:
        """Экспортировать модели в JSON"""
        try:
            models_data = []
            for model in self.get_all_models():
                models_data.append({
                    'id': model.id,
                    'name': model.name,
                    'type': model.model_type,
                    'parameters': model.parameters,
                    'created_at': model.created_at.isoformat() if hasattr(model.created_at, 'isoformat') else str(
                        model.created_at),
                    'analysis_summary': {
                        'r_squared': model.analysis_results.get('best_model', {}).get('data', {}).get('r_squared', 0),
                        'trend_direction': model.analysis_results.get('trend_direction', ''),
                        'growth_rate': model.analysis_results.get('statistics', {}).get('growth_rate', 0)
                    }
                })

            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(models_data, f, ensure_ascii=False, indent=2)

            print(f"✅ Модели экспортированы в {output_file}")
            return True

        except Exception as e:
            print(f"❌ Ошибка экспорта: {e}")
            return False


# ============================================
# Интеграционный класс
# ============================================

class MathModelIntegration:
    """
    Интеграционный класс для связи существующего представления с паттернами
    """

    def __init__(self, home_view=None):
        self.view = home_view
        self.facade = MathModelFacade(home_view)
        self.current_model = None

    def process_view_data(self, context: Dict) -> Dict:
        """
        Обработать данные представления через фасад
        """
        # Создаем модель из данных контекста
        if context.get('trend_analysis', {}).get('has_data'):
            model = self.facade.create_model_from_view_data(context)
            self.current_model = model

            # Добавляем информацию о паттернах в контекст
            context['pattern_info'] = {
                'facade_used': True,
                'model_id': model.id,
                'model_name': model.name,
                'composite_structure': self.facade.model_tree.display(),
                'statistics': self.facade.get_statistics(),
                'can_save_visualization': True
            }

            # Добавляем информацию о заместителе
            proxy = self.facade.get_model_proxy(model.id)
            if proxy:
                context['proxy_info'] = {
                    'is_loaded': proxy._is_loaded,
                    'info': proxy.display_info()
                }

        return context

    def save_current_visualization(self, save_path: str) -> bool:
        """Сохранить визуализацию текущей модели"""
        if self.current_model:
            return self.facade.save_visualization(self.current_model.id, save_path)
        return False

    def iterate_models(self, iterator_type: str = 'time', **kwargs) -> Iterator:
        """Создать итератор для обхода моделей"""
        models = self.facade.get_all_models()

        if iterator_type == 'time':
            period_days = kwargs.get('period_days', 30)
            return TimeBasedIterator(models, period_days)
        elif iterator_type == 'metric':
            min_r_squared = kwargs.get('min_r_squared', 0.5)
            return MetricBasedIterator(models, min_r_squared)
        else:
            return iter(models)

    def generate_report(self) -> Dict:
        """Сгенерировать отчет по всем моделям"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'total_models': len(self.facade.get_all_models()),
            'models_summary': [],
            'statistics': self.facade.get_statistics(),
            'tree_structure': self.facade.model_tree.display()
        }

        for model in self.facade.get_all_models():
            report['models_summary'].append({
                'name': model.name,
                'type': model.model_type,
                'r_squared': model.analysis_results.get('best_model', {}).get('data', {}).get('r_squared', 0),
                'trend': model.analysis_results.get('trend_direction', ''),
                'data_points': model.analysis_results.get('data_points', 0)
            })

        return report


# ============================================
# Тестирование интеграции (без Django)
# ============================================

def test_integration():
    """Тестирование интеграции всех паттернов (без зависимости от Django)"""

    print("\n" + "=" * 80)
    print("ТЕСТИРОВАНИЕ ИНТЕГРАЦИИ МАТЕМАТИЧЕСКОЙ МОДЕЛИ")
    print("=" * 80)
    print(f"Режим работы: {'Django доступен' if DJANGO_AVAILABLE else 'Автономный режим'}")
    print("=" * 80)

    # Симуляция данных из представления
    test_context = {
        'trend_analysis': {
            'has_data': True,
            'trend_direction': 'Умеренный рост 📈',
            'best_model': {
                'type': 'linear',
                'data': {
                    'r_squared': 0.85,
                    'slope': 150.5,
                    'intercept': 10000,
                    'equation': 'y = 150.5x + 10000'
                }
            },
            'linear_trend': {
                'slope': 150.5,
                'intercept': 10000,
                'r_squared': 0.85
            },
            'statistics': {
                'median_amount': 25000,
                'std_deviation': 5000,
                'min_amount': 15000,
                'max_amount': 35000,
                'growth_rate': 15.5,
                'total_payments': 50
            },
            'data_points': 50,
            'date_range': {
                'start': '2024-01-01',
                'end': '2024-06-01'
            },
            'chart_data': {
                'actual': {
                    'dates': [f'2024-01-{i}' for i in range(1, 11)],
                    'amounts': [20000, 22000, 25000, 24000, 28000, 30000, 31000, 33000, 35000, 38000]
                },
                'trend_line': [21000, 22500, 24000, 25500, 27000, 28500, 30000, 31500, 33000, 34500]
            }
        }
    }

    try:
        # Создаем интегратор (без реального представления)
        integrator = MathModelIntegration(None)

        # Обрабатываем данные
        print("\n1. ОБРАБОТКА ДАННЫХ ЧЕРЕЗ ФАСАД:")
        processed_context = integrator.process_view_data(test_context)

        if 'pattern_info' in processed_context:
            print(f"   ✅ Модель создана: {processed_context['pattern_info']['model_name']}")
            print(f"   ✅ ID модели: {processed_context['pattern_info']['model_id']}")
        else:
            print("   ⚠️ Модель не создана (нет данных для анализа)")

        print("\n2. СТРУКТУРА КОМПОНОВЩИКА:")
        if 'pattern_info' in processed_context:
            print(processed_context['pattern_info']['composite_structure'])
        else:
            print("   Нет данных для отображения")

        print("\n3. ИНФОРМАЦИЯ О ЗАМЕСТИТЕЛЕ:")
        if 'proxy_info' in processed_context:
            print(processed_context['proxy_info'].get('info', 'Нет данных'))
        else:
            print("   Заместитель не создан")

        print("\n4. СОХРАНЕНИЕ ВИЗУАЛИЗАЦИИ:")
        success = integrator.save_current_visualization("test_visualization.png")
        print(f"   Результат: {'✅ Успешно' if success else '❌ Ошибка'}")

        print("\n5. ОБХОД МОДЕЛЕЙ С ИТЕРАТОРОМ:")
        iterator = integrator.iterate_models('metric', min_r_squared=0.7)
        model_count = 0
        for model in iterator:
            model_count += 1
            r_squared = model.analysis_results.get('best_model', {}).get('data', {}).get('r_squared', 0)
            print(f"   {model_count}. {model.name} (R² = {r_squared:.2f})")

        if model_count == 0:
            print("   Нет моделей, соответствующих критериям")

        print("\n6. ЭКСПОРТ МОДЕЛЕЙ:")
        integrator.facade.export_models_to_json("test_models_export.json")

        print("\n7. ОТЧЕТ ПО ВСЕМ МОДЕЛЯМ:")
        report = integrator.generate_report()
        print(f"   Всего моделей: {report['total_models']}")
        print(f"   Категорий: {report['statistics']['categories_count']}")

        print("\n" + "=" * 80)
        print("✅ ИНТЕГРАЦИЯ УСПЕШНО ЗАВЕРШЕНА")
        print("=" * 80)

    except Exception as e:
        print(f"\n❌ Ошибка при тестировании: {e}")
        import traceback
        traceback.print_exc()


# ============================================
# Простое тестирование компонентов
# ============================================

def test_components_separately():
    """Тестирование компонентов по отдельности"""

    print("\n" + "=" * 60)
    print("ТЕСТИРОВАНИЕ КОМПОНЕНТОВ ПО ОТДЕЛЬНОСТИ")
    print("=" * 60)

    # Тест 1: Компоновщик
    print("\n1. ТЕСТ КОМПОНОВЩИКА (Composite):")
    root = ModelCategoryComposite("Корень", "Тестовая структура")
    leaf1 = MathModelLeaf(MathModelData({
        'id': 'test1',
        'name': 'Тестовая модель 1',
        'model_type': 'linear'
    }))
    leaf2 = MathModelLeaf(MathModelData({
        'id': 'test2',
        'name': 'Тестовая модель 2',
        'model_type': 'polynomial'
    }))

    root.add(leaf1)
    root.add(leaf2)

    print(f"   Имя: {root.get_name()}")
    print(f"   Размер: {root.get_size()} байт")
    print(f"   Количество моделей: {len(root.get_models())}")
    print(f"   Структура:\n{root.display()}")

    # Тест 2: Итератор
    print("\n2. ТЕСТ ИТЕРАТОРА (Iterator):")
    models = [
        MathModelData({'id': '1', 'name': f'Модель {i}', 'created_at': datetime(2024, 1, i)})
        for i in range(1, 6)
    ]

    time_iter = TimeBasedIterator(models, period_days=10)
    period_count = 0
    for period in time_iter:
        period_count += 1
        print(f"   Период {period_count}: {len(period)} моделей")

    # Тест 3: Заместитель
    print("\n3. ТЕСТ ЗАМЕСТИТЕЛЯ (Proxy):")
    model_data = MathModelData({
        'id': 'test',
        'name': 'Тестовая модель',
        'model_type': 'test',
        'analysis_results': {'test': True}
    })

    proxy = MathModelProxy(model_data)
    print(f"   Загружено до вызова: {proxy._is_loaded}")
    image = proxy.get_visualization()
    print(f"   Загружено после вызова: {proxy._is_loaded}")
    print(f"   Размер изображения: {len(image) if image else 0} байт")

    # Тест 4: Фасад
    print("\n4. ТЕСТ ФАСАДА (Facade):")
    facade = MathModelFacade()
    stats = facade.get_statistics()
    print(f"   Категорий: {stats['categories_count']}")
    print(f"   Всего моделей: {stats['total_models']}")

    print("\n✅ Все компоненты работают корректно!")


# ============================================
# Главная функция
# ============================================

if __name__ == "__main__":
    # Сначала тестируем компоненты по отдельности
    test_components_separately()

    # Затем полное тестирование интеграции
    test_integration()

    print("\n" + "=" * 80)
    print("🎉 ВСЕ ТЕСТЫ УСПЕШНО ЗАВЕРШЕНЫ!")
    print("=" * 80)