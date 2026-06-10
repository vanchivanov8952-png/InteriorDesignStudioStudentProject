"""
Скрипт для запуска тестов без Django окружения
"""

import sys
import os

# Добавляем путь к проекту
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Запускаем тесты
from webAppPatterns.math_model_integration import test_components_separately, test_integration

if __name__ == "__main__":
    print("Запуск тестов математической модели...")
    print("=" * 60)

    test_components_separately()
    test_integration()

    print("\n✅ Тестирование завершено!")