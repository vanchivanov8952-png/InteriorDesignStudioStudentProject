from django.utils import timezone
from .models import Payment, Project, Client

class SingletonMeta(type):
    """
    Метакласс для реализации паттерна Одиночка
    """
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            # Не создаем экземпляр сразу, а только при первом вызове
            instance = super().__call__(*args, **kwargs)
            cls._instances[cls] = instance
        return cls._instances[cls]


class Logger(metaclass=SingletonMeta):
    """Singleton для логирования"""

    def __init__(self):
        self._logs = []
        self._log_level = "INFO"

    def log(self, message, level="INFO"):
        """Логирование сообщения"""
        timestamp = timezone.now()
        log_entry = {
            'timestamp': timestamp,
            'level': level,
            'message': message
        }
        self._logs.append(log_entry)
        print(f"[{timestamp}] {level}: {message}")

    def get_logs(self, limit=100):
        """Получение последних логов"""
        return self._logs[-limit:]

    def clear_logs(self):
        """Очистка логов"""
        self._logs.clear()