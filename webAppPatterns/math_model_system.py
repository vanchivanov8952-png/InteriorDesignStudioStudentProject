import os
import json
import pickle
import hashlib
from datetime import datetime
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Iterator
from dataclasses import dataclass, field
import requests
from io import BytesIO
from PIL import Image
import matplotlib.pyplot as plt
import numpy as np


# ============================================
# Модель данных для математической визуализации
# ============================================

@dataclass
class MathModelData:
    """Данные математической модели"""
    id: str
    name: str
    description: str
    model_type: str
    parameters: Dict[str, float]
    result_image_url: str
    created_at: datetime = field(default_factory=datetime.now)
    cached_image: Optional[bytes] = None
    hash: Optional[str] = None

    def __post_init__(self):
        if not self.hash:
            self.hash = hashlib.md5(f"{self.id}{self.name}".encode()).hexdigest()

# ============================================
#= Паттерн Компоновщик(Composite)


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

    @abstractmethod
    def accept(self, visitor) -> None:
        pass


class MathModelLeaf(ModelComponent):
    """Лист - отдельная математическая модель"""

    def __init__(self, model: MathModelData):
        self.model = model

    def get_name(self) -> str:
        return self.model.name

    def get_size(self) -> int:
        # Размер данных модели в байтах
        return len(self.model.result_image_url) + len(str(self.model.parameters))

    def display(self, indent: int = 0) -> str:
        prefix = "  " * indent
        return f"{prefix}📐 {self.model.name} (Тип: {self.model.type}, ID: {self.model.id})"

    def get_models(self) -> List[MathModelData]:
        return [self.model]

    def accept(self, visitor) -> None:
        visitor.visit_leaf(self)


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

    def get_child(self, index: int) -> ModelComponent:
        return self.children[index]

    def get_name(self) -> str:
        return self.name

    def get_size(self) -> int:
        total_size = 0
        for child in self.children:
            total_size += child.get_size()
        return total_size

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

    def accept(self, visitor) -> None:
        visitor.visit_composite(self)
        for child in self.children:
            child.accept(visitor)


# ============================================
# Паттерн Итератор (Iterator)
# ============================================

class ModelIterator(Iterator):
    """Абстрактный итератор для обхода моделей"""

    @abstractmethod
    def __iter__(self):
        pass

    @abstractmethod
    def __next__(self):
        pass

    @abstractmethod
    def has_next(self) -> bool:
        pass


class DepthFirstIterator(ModelIterator):
    """Итератор в глубину для обхода дерева моделей"""

    def __init__(self, root: ModelComponent):
        self.stack = [root]
        self.current = None

    def __iter__(self):
        return self

    def __next__(self):
        while self.stack:
            component = self.stack.pop()

            # Если это компоновщик, добавляем детей в стек
            if isinstance(component, ModelCategoryComposite):
                # Добавляем детей в обратном порядке для правильного порядка
                for child in reversed(component.children):
                    self.stack.append(child)

                # Пропускаем сам компоновщик, возвращаем только листья
                continue
            elif isinstance(component, MathModelLeaf):
                return component.model

        raise StopIteration

    def has_next(self) -> bool:
        return len(self.stack) > 0


class BreadthFirstIterator(ModelIterator):
    """Итератор в ширину для обхода дерева моделей"""

    def __init__(self, root: ModelComponent):
        from collections import deque
        self.queue = deque([root])

    def __iter__(self):
        return self

    def __next__(self):
        while self.queue:
            component = self.queue.popleft()

            if isinstance(component, ModelCategoryComposite):
                for child in component.children:
                    self.queue.append(child)
                continue
            elif isinstance(component, MathModelLeaf):
                return component.model

        raise StopIteration

    def has_next(self) -> bool:
        return len(self.queue) > 0


class FilteredIterator(ModelIterator):
    """Итератор с фильтрацией по типу модели"""

    def __init__(self, root: ModelComponent, model_type: str):
        self.models = [leaf.model for leaf in self._collect_leaves(root)
                       if leaf.model.type == model_type]
        self.index = 0

    def _collect_leaves(self, component: ModelComponent) -> List[MathModelLeaf]:
        leaves = []
        if isinstance(component, MathModelLeaf):
            leaves.append(component)
        elif isinstance(component, ModelCategoryComposite):
            for child in component.children:
                leaves.extend(self._collect_leaves(child))
        return leaves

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
# Паттерн Заместитель (Proxy) для клиентской версии
# ============================================

class ImageProxy:
    """Заместитель для изображения - загружает только при необходимости"""

    def __init__(self, url: str, cache_dir: str = "cache/images"):
        self.url = url
        self.cache_dir = cache_dir
        self._image = None
        self._is_loaded = False

    def get_image(self) -> Optional[bytes]:
        """Получить изображение (ленивая загрузка)"""
        if not self._is_loaded:
            self._load_image()
        return self._image

    def _load_image(self):
        """Загрузить изображение из кэша или по URL"""
        # Проверяем кэш
        cache_key = hashlib.md5(self.url.encode()).hexdigest()
        cache_path = os.path.join(self.cache_dir, f"{cache_key}.png")

        if os.path.exists(cache_path):
            with open(cache_path, 'rb') as f:
                self._image = f.read()
                self._is_loaded = True
            print(f"  [Proxy] Изображение загружено из кэша: {cache_path}")
            return

        # Загружаем по URL (симуляция)
        try:
            # Реальная загрузка (раскомментировать при наличии сервера)
            # response = requests.get(self.url)
            # self._image = response.content

            # Симуляция загрузки
            print(f"  [Proxy] Загрузка изображения с {self.url}...")
            self._image = self._create_demo_image()
            self._is_loaded = True

            # Сохраняем в кэш
            os.makedirs(self.cache_dir, exist_ok=True)
            with open(cache_path, 'wb') as f:
                f.write(self._image)
            print(f"  [Proxy] Изображение сохранено в кэш: {cache_path}")

        except Exception as e:
            print(f"  [Proxy] Ошибка загрузки изображения: {e}")
            self._image = None

    def _create_demo_image(self) -> bytes:
        """Создать демо-изображение для тестирования"""
        plt.figure(figsize=(10, 6))

        # Генерируем случайные данные в зависимости от URL
        if "sine" in self.url:
            x = np.linspace(0, 4 * np.pi, 100)
            y = np.sin(x)
            plt.plot(x, y, label='sin(x)', color='blue')
            plt.title('Синусоида')
        elif "cosine" in self.url:
            x = np.linspace(0, 4 * np.pi, 100)
            y = np.cos(x)
            plt.plot(x, y, label='cos(x)', color='red')
            plt.title('Косинусоида')
        elif "parabola" in self.url:
            x = np.linspace(-5, 5, 100)
            y = x ** 2
            plt.plot(x, y, label='x²', color='green')
            plt.title('Парабола')
        else:
            # Общий график
            x = np.linspace(0, 10, 100)
            y = np.exp(-x / 10) * np.sin(x)
            plt.plot(x, y, label='e^{-x/10} * sin(x)', color='purple')
            plt.title('Затухающие колебания')

        plt.xlabel('x')
        plt.ylabel('y')
        plt.legend()
        plt.grid(True, alpha=0.3)

        # Сохраняем в байты
        buffer = BytesIO()
        plt.savefig(buffer, format='png', dpi=100)
        buffer.seek(0)
        image_data = buffer.read()
        plt.close()

        return image_data

    def is_loaded(self) -> bool:
        return self._is_loaded


class ModelProxy:
    """Заместитель для модели - ленивая загрузка данных"""

    def __init__(self, model_data: MathModelData):
        self.model_data = model_data
        self._image_proxy = None
        self._parameters = None
        self._is_loaded = False

    def get_image_proxy(self) -> ImageProxy:
        """Получить заместителя изображения"""
        if not self._image_proxy:
            self._image_proxy = ImageProxy(self.model_data.result_image_url)
        return self._image_proxy

    def get_parameters(self) -> Dict[str, float]:
        """Получить параметры модели (ленивая загрузка)"""
        if not self._parameters:
            # Симуляция загрузки параметров
            print(f"  [Proxy] Загрузка параметров для {self.model_data.name}")
            self._parameters = self.model_data.parameters
        return self._parameters

    def display_info(self) -> str:
        """Отобразить информацию о модели (без загрузки изображения)"""
        return f"Модель: {self.model_data.name}\n" \
               f"  Тип: {self.model_data.type}\n" \
               f"  Параметры: {len(self.get_parameters())} параметров\n" \
               f"  Изображение: {'загружено' if self._image_proxy and self._image_proxy.is_loaded() else 'не загружено'}"

    def get_full_data(self) -> MathModelData:
        """Получить полные данные (с загрузкой изображения)"""
        if not self._is_loaded:
            image_proxy = self.get_image_proxy()
            image_data = image_proxy.get_image()
            if image_data:
                self.model_data.cached_image = image_data
            self._is_loaded = True
        return self.model_data


# ============================================
# Паттерн Фасад (Facade) для доступа к приложению
# ============================================

class MathModelFacade:
    """
    Фасад для работы с математическими моделями
    Упрощает доступ к сложной системе
    """

    def __init__(self, server_url: str = "http://127.0.0.1:8000"):
        self.server_url = server_url
        self.model_tree = None
        self.current_iterator = None
        self.cache = {}

        # Инициализация структуры моделей
        self._initialize_model_tree()

    def _initialize_model_tree(self):
        """Инициализация дерева моделей"""
        # Создаем корневую категорию
        root = ModelCategoryComposite("Все модели", "Коллекция математических моделей")

        # Категория: Тригонометрические функции
        trig_category = ModelCategoryComposite("Тригонометрические функции", "Модели синусов и косинусов")

        sine_model = MathModelData(
            id="sine_001",
            name="Синусоида",
            description="График функции y = sin(x)",
            type="trigonometric",
            parameters={"amplitude": 1.0, "frequency": 1.0, "phase": 0.0},
            result_image_url=f"{self.server_url}/home?model=sine"
        )

        cosine_model = MathModelData(
            id="cosine_001",
            name="Косинусоида",
            description="График функции y = cos(x)",
            type="trigonometric",
            parameters={"amplitude": 1.0, "frequency": 1.0, "phase": 0.0},
            result_image_url=f"{self.server_url}/home?model=cosine"
        )

        trig_category.add(MathModelLeaf(sine_model))
        trig_category.add(MathModelLeaf(cosine_model))

        # Категория: Алгебраические функции
        algebra_category = ModelCategoryComposite("Алгебраические функции", "Полиномы и рациональные функции")

        parabola_model = MathModelData(
            id="parabola_001",
            name="Парабола",
            description="График функции y = x²",
            type="algebraic",
            parameters={"a": 1.0, "b": 0.0, "c": 0.0},
            result_image_url=f"{self.server_url}/home?model=parabola"
        )

        cubic_model = MathModelData(
            id="cubic_001",
            name="Кубическая парабола",
            description="График функции y = x³",
            type="algebraic",
            parameters={"a": 1.0, "b": 0.0, "c": 0.0, "d": 0.0},
            result_image_url=f"{self.server_url}/home?model=cubic"
        )

        algebra_category.add(MathModelLeaf(parabola_model))
        algebra_category.add(MathModelLeaf(cubic_model))

        # Категория: Экспоненциальные функции
        exp_category = ModelCategoryComposite("Экспоненциальные функции", "Экспоненты и логарифмы")

        exp_model = MathModelData(
            id="exp_001",
            name="Экспонента",
            description="График функции y = e^x",
            type="exponential",
            parameters={"base": 2.71828, "coefficient": 1.0},
            result_image_url=f"{self.server_url}/home?model=exponential"
        )

        damping_model = MathModelData(
            id="damping_001",
            name="Затухающие колебания",
            description="График функции y = e^{-x/10} * sin(x)",
            type="exponential",
            parameters={"decay": 0.1, "frequency": 1.0},
            result_image_url=f"{self.server_url}/home?model=damping"
        )

        exp_category.add(MathModelLeaf(exp_model))
        exp_category.add(MathModelLeaf(damping_model))

        # Добавляем категории в корень
        root.add(trig_category)
        root.add(algebra_category)
        root.add(exp_category)

        self.model_tree = root

    # ========== Методы для работы с деревом ==========

    def get_model_tree_display(self) -> str:
        """Получить строковое представление дерева моделей"""
        return self.model_tree.display()

    def get_all_models(self) -> List[MathModelData]:
        """Получить все модели"""
        return self.model_tree.get_models()

    # ========== Методы для работы с итераторами ==========

    def create_depth_iterator(self) -> DepthFirstIterator:
        """Создать итератор в глубину"""
        self.current_iterator = DepthFirstIterator(self.model_tree)
        return self.current_iterator

    def create_breadth_iterator(self) -> BreadthFirstIterator:
        """Создать итератор в ширину"""
        self.current_iterator = BreadthFirstIterator(self.model_tree)
        return self.current_iterator

    def create_filtered_iterator(self, model_type: str) -> FilteredIterator:
        """Создать фильтрующий итератор"""
        self.current_iterator = FilteredIterator(self.model_tree, model_type)
        return self.current_iterator

    def iterate_models(self, iterator: ModelIterator) -> List[MathModelData]:
        """Перебрать модели с помощью итератора"""
        models = []
        for model in iterator:
            models.append(model)
        return models

    # ========== Методы для работы с заместителями ==========

    def get_model_proxy(self, model_id: str) -> Optional[ModelProxy]:
        """Получить заместителя модели по ID"""
        for model in self.get_all_models():
            if model.id == model_id:
                return ModelProxy(model)
        return None

    def load_model_image(self, model_id: str) -> Optional[bytes]:
        """Загрузить изображение модели (через заместителя)"""
        proxy = self.get_model_proxy(model_id)
        if proxy:
            image_proxy = proxy.get_image_proxy()
            return image_proxy.get_image()
        return None

    # ========== Методы для сохранения визуализации ==========

    def save_visualization(self, model_id: str, save_path: str) -> bool:
        """
        Сохранить визуализацию математической модели

        Args:
            model_id: ID модели
            save_path: Путь для сохранения

        Returns:
            bool: Успешно ли сохранение
        """
        try:
            # Получаем модель
            model = None
            for m in self.get_all_models():
                if m.id == model_id:
                    model = m
                    break

            if not model:
                print(f"❌ Модель {model_id} не найдена")
                return False

            # Создаем заместителя
            proxy = ModelProxy(model)
            full_data = proxy.get_full_data()

            if full_data.cached_image:
                # Сохраняем изображение
                os.makedirs(os.path.dirname(save_path) if os.path.dirname(save_path) else '.', exist_ok=True)

                with open(save_path, 'wb') as f:
                    f.write(full_data.cached_image)

                print(f"✅ Визуализация сохранена: {save_path}")

                # Сохраняем метаданные
                metadata_path = save_path.replace('.png', '_metadata.json')
                metadata = {
                    'model_id': model.id,
                    'model_name': model.name,
                    'model_type': model.type,
                    'parameters': model.parameters,
                    'saved_at': datetime.now().isoformat(),
                    'source_url': model.result_image_url
                }

                with open(metadata_path, 'w', encoding='utf-8') as f:
                    json.dump(metadata, f, ensure_ascii=False, indent=2)

                print(f"✅ Метаданные сохранены: {metadata_path}")
                return True
            else:
                print(f"❌ Не удалось загрузить изображение для модели {model_id}")
                return False

        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")
            return False

    def save_all_visualizations(self, output_dir: str = "saved_models") -> Dict[str, bool]:
        """Сохранить все визуализации"""
        results = {}
        os.makedirs(output_dir, exist_ok=True)

        for model in self.get_all_models():
            save_path = os.path.join(output_dir, f"{model.id}_{model.name}.png")
            success = self.save_visualization(model.id, save_path)
            results[model.id] = success

        return results

    # ========== Вспомогательные методы ==========

    def get_model_statistics(self) -> Dict[str, Any]:
        """Получить статистику по моделям"""
        models = self.get_all_models()

        stats = {
            'total_models': len(models),
            'by_type': {},
            'total_size_bytes': self.model_tree.get_size(),
            'categories_count': 0,
            'models_with_images': 0
        }

        # Собираем статистику по типам
        for model in models:
            stats['by_type'][model.type] = stats['by_type'].get(model.type, 0) + 1

        # Подсчет категорий
        def count_categories(component):
            if isinstance(component, ModelCategoryComposite):
                stats['categories_count'] += 1
                for child in component.children:
                    count_categories(child)

        count_categories(self.model_tree)

        return stats

    def export_model_data(self, output_file: str = "models_export.json") -> bool:
        """Экспортировать данные всех моделей в JSON"""
        try:
            models_data = []
            for model in self.get_all_models():
                models_data.append({
                    'id': model.id,
                    'name': model.name,
                    'description': model.description,
                    'type': model.type,
                    'parameters': model.parameters,
                    'created_at': model.created_at.isoformat(),
                    'url': model.result_image_url
                })

            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(models_data, f, ensure_ascii=False, indent=2)

            print(f"✅ Данные экспортированы в {output_file}")
            return True

        except Exception as e:
            print(f"❌ Ошибка экспорта: {e}")
            return False


# ============================================
# Клиентский код для демонстрации
# ============================================

class MathModelClient:
    """Клиент для работы с математическими моделями"""

    def __init__(self):
        self.facade = MathModelFacade("http://127.0.0.1:8000")

    def demo_tree_structure(self):
        """Демонстрация структуры дерева"""
        print("\n" + "=" * 60)
        print("СТРУКТУРА ДЕРЕВА МОДЕЛЕЙ (Компоновщик)")
        print("=" * 60)
        print(self.facade.get_model_tree_display())

    def demo_iterators(self):
        """Демонстрация работы итераторов"""
        print("\n" + "=" * 60)
        print("ОБХОД МОДЕЛЕЙ С ПОМОЩЬЮ ИТЕРАТОРОВ")
        print("=" * 60)

        # Итератор в глубину
        print("\n1. Обход в глубину (Depth-First):")
        depth_iterator = self.facade.create_depth_iterator()
        for i, model in enumerate(depth_iterator, 1):
            print(f"   {i}. {model.name} ({model.type})")

        # Итератор в ширину
        print("\n2. Обход в ширину (Breadth-First):")
        breadth_iterator = self.facade.create_breadth_iterator()
        for i, model in enumerate(breadth_iterator, 1):
            print(f"   {i}. {model.name} ({model.type})")

        # Фильтрующий итератор
        print("\n3. Фильтрация по типу 'trigonometric':")
        filtered_iterator = self.facade.create_filtered_iterator("trigonometric")
        for i, model in enumerate(filtered_iterator, 1):
            print(f"   {i}. {model.name} ({model.type})")

    def demo_proxy(self):
        """Демонстрация работы заместителя"""
        print("\n" + "=" * 60)
        print("РАБОТА ЗАМЕСТИТЕЛЯ (Proxy)")
        print("=" * 60)

        # Получаем заместителя для модели
        model_id = "sine_001"
        proxy = self.facade.get_model_proxy(model_id)

        if proxy:
            print(f"\n1. Информация о модели (без загрузки изображения):")
            print(proxy.display_info())

            print(f"\n2. Загрузка параметров (ленивая загрузка):")
            params = proxy.get_parameters()
            print(f"   Параметры: {params}")

            print(f"\n3. Загрузка изображения (ленивая загрузка):")
            image_data = self.facade.load_model_image(model_id)
            if image_data:
                print(f"   Изображение загружено, размер: {len(image_data)} байт")

    def demo_save_visualization(self):
        """Демонстрация сохранения визуализаций"""
        print("\n" + "=" * 60)
        print("СОХРАНЕНИЕ ВИЗУАЛИЗАЦИЙ")
        print("=" * 60)

        # Сохраняем одну модель
        print("\n1. Сохранение одной модели:")
        success = self.facade.save_visualization("parabola_001", "saved_visualizations/parabola.png")

        # Сохраняем все модели
        print("\n2. Сохранение всех моделей:")
        results = self.facade.save_all_visualizations("saved_visualizations/all_models")

        print(f"\n   Результаты сохранения:")
        for model_id, success in results.items():
            status = "✅" if success else "❌"
            print(f"   {status} {model_id}")

    def demo_statistics(self):
        """Демонстрация статистики"""
        print("\n" + "=" * 60)
        print("СТАТИСТИКА МОДЕЛЕЙ")
        print("=" * 60)

        stats = self.facade.get_model_statistics()
        print(f"\n📊 Общая статистика:")
        print(f"   Всего моделей: {stats['total_models']}")
        print(f"   Количество категорий: {stats['categories_count']}")
        print(f"   Общий размер данных: {stats['total_size_bytes']} байт")

        print(f"\n📈 Распределение по типам:")
        for model_type, count in stats['by_type'].items():
            print(f"   {model_type}: {count} моделей")

    def demo_export(self):
        """Демонстрация экспорта данных"""
        print("\n" + "=" * 60)
        print("ЭКСПОРТ ДАННЫХ")
        print("=" * 60)

        self.facade.export_model_data("exported_models.json")

    def run_full_demo(self):
        """Запуск полной демонстрации"""
        print("\n" + "=" * 80)
        print("ДЕМОНСТРАЦИЯ РАБОТЫ СИСТЕМЫ МАТЕМАТИЧЕСКИХ МОДЕЛЕЙ")
        print("=" * 80)

        self.demo_tree_structure()
        self.demo_iterators()
        self.demo_proxy()
        self.demo_save_visualization()
        self.demo_statistics()
        self.demo_export()

        print("\n" + "=" * 80)
        print("✅ ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА")
        print("=" * 80)


# ============================================
# Веб-сервер симуляция (для тестирования)
# ============================================

def run_simple_server():
    """Симуляция веб-сервера для тестирования"""
    print("\n" + "=" * 60)
    print("ЗАПУСК СИМУЛЯЦИИ ВЕБ-СЕРВЕРА")
    print("=" * 60)
    print("Сервер запущен по адресу: http://127.0.0.1:8000")
    print("Доступные эндпоинты:")
    print("  GET /home - Визуализация математической модели")
    print("  GET /home?model=sine - Синусоида")
    print("  GET /home?model=cosine - Косинусоида")
    print("  GET /home?model=parabola - Парабола")
    print("  GET /home?model=cubic - Кубическая парабола")
    print("  GET /home?model=exponential - Экспонента")
    print("  GET /home?model=damping - Затухающие колебания")

    # Симуляция работы сервера (в реальном проекте здесь был бы Django/Flask)
    import time
    print("\nСимуляция работы...")
    time.sleep(1)
    print("✅ Сервер готов к работе")


# ============================================
# Главная функция
# ============================================

if __name__ == "__main__":
    # Запуск симуляции сервера
    run_simple_server()

    # Создание клиента и запуск демонстрации
    client = MathModelClient()
    client.run_full_demo()

    # Дополнительный пример: работа с конкретной моделью
    print("\n" + "=" * 60)
    print("РАБОТА С КОНКРЕТНОЙ МОДЕЛЬЮ")
    print("=" * 60)

    facade = MathModelFacade()

    # Получаем модель через заместителя
    proxy = facade.get_model_proxy("damping_001")
    if proxy:
        print(f"\nМодель: {proxy.model_data.name}")
        print(f"Описание: {proxy.model_data.description}")

        # Загружаем и сохраняем визуализацию
        facade.save_visualization("damping_001", "damping_oscillation.png")

        print(f"\nПараметры модели:")
        for key, value in proxy.get_parameters().items():
            print(f"  {key} = {value}")